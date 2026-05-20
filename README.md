# DeepSeek TUI

A small terminal chat UI for DeepSeek's OpenAI-compatible API surface.

It can use either:

- DeepSeek's official API at `https://api.deepseek.com`
- A local DeepSeek web reverse proxy that exposes `/v1/chat/completions`

## Features

- Full-screen terminal UI with chat history and input bar
- Streaming responses
- Plain REPL fallback for simple terminals
- No third-party runtime dependencies
- Configurable API key, base URL, and model
- Local web-proxy mode without an API key
- JSONL conversation log under `~/.deepseek-tui/history.jsonl`

## Install

```bash
git clone https://github.com/wang2-lat/deepseek-tui.git
cd deepseek-tui
python3 -m pip install -e .
```

## Configure

Official API mode:

```bash
cp .env.example .env
export DEEPSEEK_API_KEY="sk-your-deepseek-api-key"
```

Web proxy mode:

```bash
scripts/install-web-proxy-macos.sh
open http://localhost:8000/admin
```

After logging into DeepSeek through the proxy admin page, point the TUI at the
local proxy:

```bash
cat > .env <<'EOF'
DEEPSEEK_API_KEY=
DEEPSEEK_BASE_URL=http://localhost:8000/v1
DEEPSEEK_MODEL=deepseek-default
EOF
```

The app reads:

- `DEEPSEEK_BASE_URL` default: `https://api.deepseek.com`
- `DEEPSEEK_MODEL` default: `deepseek-chat`
- `DEEPSEEK_API_KEY`; required only for official DeepSeek API mode

## Run

```bash
deepseek-tui
```

Or without installing:

```bash
DEEPSEEK_API_KEY="sk-your-key" python3 -m deepseek_tui
```

Plain terminal mode:

```bash
deepseek-tui --plain
```

## Commands

Inside the TUI or plain REPL:

- `/help` shows commands
- `/model <name>` switches model for the current session
- `/clear` clears the current conversation
- `/quit` exits

## Development

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 -m compileall deepseek_tui tests
```

## Web Proxy Notes

The macOS installer script uses
[Fly143/deepseek-free-api](https://github.com/Fly143/deepseek-free-api) as the
upstream reverse proxy implementation and runs it as a LaunchAgent on port
`8000`.

Useful commands:

```bash
curl http://localhost:8000/health
launchctl print gui/$(id -u)/com.wangzhaoye.deepseek-web-proxy
scripts/uninstall-web-proxy-macos.sh
```
