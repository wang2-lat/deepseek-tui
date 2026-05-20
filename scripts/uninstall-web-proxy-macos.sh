#!/usr/bin/env bash
set -euo pipefail

LABEL="${DEEPSEEK_WEB_PROXY_LABEL:-com.wangzhaoye.deepseek-web-proxy}"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"

launchctl bootout "gui/$(id -u)" "$PLIST" >/dev/null 2>&1 || true
rm -f "$PLIST"

echo "DeepSeek web proxy LaunchAgent removed."
