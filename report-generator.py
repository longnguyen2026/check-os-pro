#!/usr/bin/env python3
"""Create a consolidated XML and single-page HTML report from diagnostic TXT files."""
from __future__ import annotations

import datetime as dt
import html
import os
import socket
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return f"Không thể đọc tệp: {exc}"

def classify(name: str, content: str) -> tuple[str, str]:
    text = (name + "\n" + content).lower()
    critical_terms = (
        "smart overall-health.*failed", "critical warning", "media and data integrity errors",
        "current_pending_sector", "offline_uncorrectable", "i/o error", "kernel panic",
        "hard lockup", "thermal shutdown",
    )
    warning_terms = (
        "oom-killer", "out of memory", "gpu hang", "gpu reset", "soft lockup",
        "machine check", "mce:", "nvme", "ata error", "ext4-fs error", "btrfs",
        "warning", "cảnh báo", "nguy hiểm", "bất thường",
    )
    import re
    if any(re.search(term, text) for term in critical_terms):
        return "nguy-hiem", "Có từ khóa cần ưu tiên kiểm tra"
    if any(re.search(term, text) for term in warning_terms):
        return "canh-bao", "Có dấu hiệu cần xem xét"
    return "thong-tin", "Dữ liệu tham khảo"

def main() -> int:
    if len(sys.argv) != 2:
        print("Cách dùng: report-generator.py THU_MUC_BAO_CAO", file=sys.stderr)
        return 2

    report_dir = Path(sys.argv[1]).expanduser().resolve()
    if not report_dir.is_dir():
        print(f"Không tìm thấy thư mục báo cáo: {report_dir}", file=sys.stderr)
        return 2

    files = sorted(
        p for p in report_dir.glob("*.txt")
        if p.is_file() and p.name != "nhat-ky-chay.txt"
    )
    generated_at = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    hostname = socket.gethostname()

    root = ET.Element("longProHardwareDiagnostic", {
        "version": "1.4",
        "language": "vi",
        "generatedAt": generated_at,
        "hostname": hostname,
    })
    meta = ET.SubElement(root, "thongTinBaoCao")
    ET.SubElement(meta, "thoiGian").text = generated_at
    ET.SubElement(meta, "tenMay").text = hostname
    ET.SubElement(meta, "thuMucBaoCao").text = str(report_dir)
    ET.SubElement(meta, "ngonNguDienGiai").text = "Tiếng Việt"
    reports_node = ET.SubElement(root, "cacBaoCao")

    report_items = []
    for path in files:
        content = read_text(path)
        status, meaning = classify(path.name, content)
        node = ET.SubElement(reports_node, "baoCao", {
            "tep": path.name,
            "mucDoTuDong": status,
            "dienGiai": meaning,
        })
        ET.SubElement(node, "noiDung").text = content
        report_items.append((path.name, content, status, meaning))

    ET.indent(root, space="  ")
    xml_path = report_dir / "FULL-REPORT.xml"
    ET.ElementTree(root).write(xml_path, encoding="utf-8", xml_declaration=True)

    status_labels = {
        "nguy-hiem": "Cần ưu tiên kiểm tra",
        "canh-bao": "Có dấu hiệu cần xem xét",
        "thong-tin": "Thông tin tham khảo",
    }
    cards = []
    for name, content, status, meaning in report_items:
        safe_name = html.escape(name)
        safe_content = html.escape(content)
        cards.append(f"""
        <section class="report-card {status}">
          <div class="card-head">
            <h2>{safe_name}</h2>
            <span class="status">{html.escape(status_labels[status])}</span>
          </div>
          <pre>{safe_content}</pre>
        </section>""")

    page = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LONG PRO – Báo cáo chẩn đoán phần cứng</title>
<style>
:root {{ color-scheme: light; --bg:#f3f5f8; --panel:#fff; --text:#172033; --muted:#64748b; --line:#dbe2ea; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--text); font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; }}
header {{ background:#10243b; color:#fff; padding:28px max(20px,calc((100% - 1100px)/2)); }}
header h1 {{ margin:0 0 6px; font-size:25px; }}
header p {{ margin:4px 0; color:#d5e2ef; }}
main {{ max-width:1100px; margin:22px auto; padding:0 16px 40px; }}
.toolbar {{ display:flex; gap:10px; flex-wrap:wrap; margin-bottom:16px; }}
button {{ border:0; border-radius:8px; padding:10px 15px; background:#1769aa; color:white; font-weight:600; cursor:pointer; }}
.summary {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 18px; margin-bottom:16px; }}
.report-card {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; margin:14px 0; overflow:hidden; }}
.card-head {{ display:flex; align-items:center; justify-content:space-between; gap:12px; padding:12px 16px; border-bottom:1px solid var(--line); }}
h2 {{ margin:0; font-size:17px; overflow-wrap:anywhere; }}
.status {{ border-radius:20px; padding:4px 10px; background:#e8eef5; color:#334155; font-size:12px; white-space:nowrap; }}
.nguy-hiem .status {{ background:#fee2e2; color:#991b1b; }}
.canh-bao .status {{ background:#fef3c7; color:#92400e; }}
pre {{ white-space:pre-wrap; overflow-wrap:anywhere; padding:16px; margin:0; font:13px/1.55 ui-monospace,SFMono-Regular,Consolas,monospace; }}
.note {{ color:var(--muted); font-size:13px; }}
@media print {{ body {{ background:#fff; }} header {{ background:#fff; color:#111; padding:12px 0; border-bottom:2px solid #222; }} header p {{ color:#333; }} main {{ max-width:none; margin:0; padding:10px 0; }} .toolbar {{ display:none; }} .report-card {{ break-inside:avoid; }} }}
</style>
</head>
<body>
<header>
  <h1>LONG PRO – BÁO CÁO CHẨN ĐOÁN PHẦN CỨNG</h1>
  <p>Thời gian tạo: {html.escape(generated_at)}</p>
  <p>Tên máy: {html.escape(hostname)}</p>
  <p>Thư mục dữ liệu: {html.escape(str(report_dir))}</p>
</header>
<main>
  <div class="toolbar">
    <button onclick="window.print()">In báo cáo / Lưu PDF</button>
    <button onclick="window.location.href='FULL-REPORT.xml'">Mở dữ liệu XML</button>
  </div>
  <div class="summary">
    <strong>Hướng dẫn đọc báo cáo</strong>
    <p>Toàn bộ các báo cáo TXT đã thu thập được ghép vào trang này. Phần giải thích tiếng Việt được đặt ở đầu từng tệp; các dòng log kỹ thuật gốc được giữ nguyên để đối chiếu.</p>
    <p class="note">Nhãn mức độ được gán tự động theo từ khóa để hỗ trợ tìm kiếm, không phải kết luận chắc chắn phần cứng hỏng. Cần xem nội dung và thời điểm lỗi trước khi xử lý.</p>
  </div>
  {''.join(cards)}
  <p class="note">LONG PRO HARDWARE DIAGNOSTIC v1.4 – Báo cáo được tạo cục bộ trên máy.</p>
</main>
</body>
</html>
"""
    html_path = report_dir / "FULL-REPORT.html"
    html_path.write_text(page, encoding="utf-8")

    print(f"Đã tạo XML: {xml_path}")
    print(f"Đã tạo HTML: {html_path}")
    print(f"Số báo cáo TXT đã đưa vào: {len(report_items)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
