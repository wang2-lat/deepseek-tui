from __future__ import annotations

import argparse
import curses
import os
import textwrap
from typing import Callable

from .client import DeepSeekClient, DeepSeekConfig, DeepSeekError
from .history import append_history


HELP_TEXT = (
    "Commands: /help, /model <name>, /clear, /quit. "
    "Enter sends the message. Ctrl+C exits."
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DeepSeek terminal chat UI")
    parser.add_argument("--api-key", default=None, help="DeepSeek API key")
    parser.add_argument("--base-url", default=None, help="DeepSeek API base URL")
    parser.add_argument("--model", default=None, help="DeepSeek model name")
    parser.add_argument("--timeout", type=float, default=120.0, help="Request timeout")
    parser.add_argument("--plain", action="store_true", help="Use plain REPL mode")
    parser.add_argument("--no-save", action="store_true", help="Do not write history")
    return parser


def resolve_config(args: argparse.Namespace) -> DeepSeekConfig:
    config = DeepSeekConfig.from_env()
    if args.api_key is not None:
        config.api_key = args.api_key
    if args.base_url is not None:
        config.base_url = args.base_url
    if args.model is not None:
        config.model = args.model
    config.timeout = args.timeout
    return config


class ChatState:
    def __init__(self, config: DeepSeekConfig, save_history: bool):
        self.config = config
        self.client = DeepSeekClient(config)
        self.save_history = save_history
        self.messages: list[dict[str, str]] = []
        self.lines: list[tuple[str, str]] = [("system", HELP_TEXT)]

    def add_line(self, role: str, content: str) -> None:
        self.lines.append((role, content))

    def handle_command(self, command: str) -> bool:
        if command in {"/quit", "/exit"}:
            return False
        if command == "/help":
            self.add_line("system", HELP_TEXT)
            return True
        if command == "/clear":
            self.messages.clear()
            self.lines = [("system", "Conversation cleared.")]
            return True
        if command.startswith("/model "):
            model = command.split(maxsplit=1)[1].strip()
            if model:
                self.config.model = model
                self.add_line("system", f"Model set to {model}.")
            return True
        self.add_line("system", f"Unknown command: {command}")
        return True

    def submit(self, prompt: str, on_token: Callable[[str], None] | None = None) -> str:
        self.messages.append({"role": "user", "content": prompt})
        self.add_line("user", prompt)
        if self.save_history:
            append_history("user", prompt)

        assistant = ""
        self.add_line("assistant", "")
        try:
            for token in self.client.stream_chat(self.messages, model=self.config.model):
                assistant += token
                self.lines[-1] = ("assistant", assistant)
                if on_token:
                    on_token(token)
        except DeepSeekError as exc:
            self.lines[-1] = ("system", str(exc))
            self.messages.pop()
            return ""

        self.messages.append({"role": "assistant", "content": assistant})
        if self.save_history:
            append_history("assistant", assistant)
        return assistant


def _wrapped_lines(lines: list[tuple[str, str]], width: int) -> list[str]:
    rendered: list[str] = []
    body_width = max(20, width - 12)
    for role, content in lines:
        prefix = f"{role[:9]:>9}: "
        chunks = textwrap.wrap(content or " ", width=body_width) or [""]
        rendered.append(prefix + chunks[0])
        for chunk in chunks[1:]:
            rendered.append(" " * len(prefix) + chunk)
    return rendered


def run_curses(stdscr: curses.window, state: ChatState) -> int:
    curses.curs_set(1)
    stdscr.keypad(True)
    buffer = ""

    def render(status: str = "") -> None:
        stdscr.erase()
        height, width = stdscr.getmaxyx()
        title = f" DeepSeek TUI | model={state.config.model} | /help "
        stdscr.addnstr(0, 0, title.ljust(width), width, curses.A_REVERSE)
        chat_height = max(1, height - 3)
        rendered = _wrapped_lines(state.lines, width)
        visible = rendered[-chat_height:]
        for index, line in enumerate(visible, start=1):
            stdscr.addnstr(index, 0, line, width - 1)
        prompt = status or "> " + buffer
        stdscr.addnstr(height - 1, 0, prompt.ljust(width), width - 1, curses.A_REVERSE)
        stdscr.move(height - 1, min(width - 1, 2 + len(buffer)))
        stdscr.refresh()

    render()
    while True:
        key = stdscr.get_wch()
        if key in ("\n", "\r"):
            prompt = buffer.strip()
            buffer = ""
            if not prompt:
                render()
                continue
            if prompt.startswith("/"):
                if not state.handle_command(prompt):
                    return 0
                render()
                continue

            def on_token(_: str) -> None:
                render("Streaming...")

            render("Streaming...")
            state.submit(prompt, on_token=on_token)
            render()
            continue

        if key in ("\x03", "\x04"):
            return 0
        if key in ("\b", "\x7f") or key == curses.KEY_BACKSPACE:
            buffer = buffer[:-1]
            render()
            continue
        if isinstance(key, str) and key.isprintable():
            buffer += key
            render()


def run_plain(state: ChatState) -> int:
    print(f"DeepSeek TUI plain mode. model={state.config.model}")
    print(HELP_TEXT)
    while True:
        try:
            prompt = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not prompt:
            continue
        if prompt.startswith("/"):
            if not state.handle_command(prompt):
                return 0
            print(state.lines[-1][1])
            continue
        print("assistant: ", end="", flush=True)

        def on_token(token: str) -> None:
            print(token, end="", flush=True)

        state.submit(prompt, on_token=on_token)
        print()


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = resolve_config(args)
    state = ChatState(config, save_history=not args.no_save)
    if args.plain or os.environ.get("TERM") in {None, "", "dumb"}:
        return run_plain(state)
    return curses.wrapper(run_curses, state)
