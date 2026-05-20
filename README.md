# DeepSeek TUI

A small terminal chat UI for DeepSeek's official OpenAI-compatible API.

This project intentionally uses the public API instead of reverse proxying or
scraping DeepSeek's web app session. That keeps authentication explicit,
portable, and suitable for publishing on GitHub.

## Features

- Full-screen terminal UI with chat history and input bar
- Streaming responses
- Plain REPL fallback for simple terminals
- No third-party runtime dependencies
- Configurable API key, base URL, and model
- JSONL conversation log under `~/.deepseek-tui/history.jsonl`

## Install

```bash
git clone https://github.com/wang2-lat/deepseek-tui.git
cd deepseek-tui
python3 -m pip install -e .
```

## Configure

```bash
cp .env.example .env
export DEEPSEEK_API_KEY="sk-your-deepseek-api-key"
```

The app also reads:

- `DEEPSEEK_BASE_URL` default: `https://api.deepseek.com`
- `DEEPSEEK_MODEL` default: `deepseek-chat`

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
python3 -m unittest
python3 -m compileall deepseek_tui tests
```

