#!/usr/bin/env bash
set -euo pipefail

PROXY_DIR="${DEEPSEEK_WEB_PROXY_DIR:-$HOME/deepseek-web-proxy}"
PROXY_REPO="${DEEPSEEK_WEB_PROXY_REPO:-https://github.com/Fly143/deepseek-free-api.git}"
PROXY_PORT="${DEEPSEEK_WEB_PROXY_PORT:-8000}"
LABEL="${DEEPSEEK_WEB_PROXY_LABEL:-com.wangzhaoye.deepseek-web-proxy}"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
OUT_LOG="$HOME/Library/Logs/deepseek-web-proxy.out.log"
ERR_LOG="$HOME/Library/Logs/deepseek-web-proxy.err.log"

if ! command -v git >/dev/null 2>&1; then
  echo "git is required" >&2
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required" >&2
  exit 1
fi

if ! command -v node >/dev/null 2>&1; then
  echo "node is required for the upstream proxy PoW solver" >&2
  exit 1
fi

if [ -d "$PROXY_DIR/.git" ]; then
  git -C "$PROXY_DIR" pull --ff-only
else
  git clone "$PROXY_REPO" "$PROXY_DIR"
fi

python3 -m venv "$PROXY_DIR/.venv"
"$PROXY_DIR/.venv/bin/pip" install -r "$PROXY_DIR/requirements.txt"

mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"

cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>$PROXY_DIR/.venv/bin/python</string>
    <string>$PROXY_DIR/proxy.py</string>
  </array>
  <key>WorkingDirectory</key>
  <string>$PROXY_DIR</string>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PROXY_PORT</key>
    <string>$PROXY_PORT</string>
  </dict>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>StandardOutPath</key>
  <string>$OUT_LOG</string>
  <key>StandardErrorPath</key>
  <string>$ERR_LOG</string>
</dict>
</plist>
PLIST

plutil -lint "$PLIST"
launchctl bootout "gui/$(id -u)" "$PLIST" >/dev/null 2>&1 || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
launchctl kickstart -k "gui/$(id -u)/$LABEL"

echo "DeepSeek web proxy installed."
echo "Admin: http://localhost:$PROXY_PORT/admin"
echo "API:   http://localhost:$PROXY_PORT/v1"
echo "Logs:  $OUT_LOG / $ERR_LOG"

