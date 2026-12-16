#!/usr/bin/env bash
set -Eeuo pipefail
REPO_RAW="https://raw.githubusercontent.com/longnguyen2026/check-os-pro/main"
DEST="${HOME}/.local/share/long-pro-hardware-diagnostic"
BIN_DIR="${HOME}/.local/bin"
mkdir -p "$DEST" "$BIN_DIR"
fetch() {
  if command -v curl >/dev/null 2>&1; then
    curl -fL --retry 2 --connect-timeout 15 "${REPO_RAW}/$1" -o "${DEST}/$1"
  elif command -v wget >/dev/null 2>&1; then
    wget -O "${DEST}/$1" "${REPO_RAW}/$1"
  else
    echo "Cần cài curl hoặc wget trước." >&2; exit 1
  fi
}
fetch "hardware-diagnostic.sh"
fetch "report-generator.py"
chmod 755 "${DEST}/hardware-diagnostic.sh" "${DEST}/report-generator.py"
cat > "${BIN_DIR}/longpro-diagnostic" <<EOF
#!/usr/bin/env bash
exec "${DEST}/hardware-diagnostic.sh" "\$@"
EOF
chmod 755 "${BIN_DIR}/longpro-diagnostic"
echo "Đã cài LONG PRO HARDWARE DIAGNOSTIC v1.4."
echo "Chạy: ${BIN_DIR}/longpro-diagnostic"
"$HOME/.local/bin/longpro-diagnostic"
