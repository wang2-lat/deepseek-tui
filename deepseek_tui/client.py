from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import Iterable, Iterator
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class DeepSeekError(RuntimeError):
    """Raised when the DeepSeek API request fails."""


def load_dotenv(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


@dataclass
class DeepSeekConfig:
    api_key: str
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-chat"
    timeout: float = 120.0

    @classmethod
    def from_env(cls) -> "DeepSeekConfig":
        load_dotenv()
        return cls(
            api_key=os.environ.get("DEEPSEEK_API_KEY", ""),
            base_url=os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            model=os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
        )

    def requires_api_key(self) -> bool:
        normalized = self.base_url.rstrip("/")
        return normalized == "https://api.deepseek.com" or normalized.endswith(".deepseek.com")


def _decode_line(line: bytes | str) -> str:
    if isinstance(line, bytes):
        return line.decode("utf-8", errors="replace")
    return line


def iter_sse_payloads(lines: Iterable[bytes | str]) -> Iterator[str]:
    for raw_line in lines:
        line = _decode_line(raw_line).strip()
        if not line or line.startswith(":"):
            continue
        if line.startswith("data:"):
            payload = line[len("data:") :].strip()
            if payload:
                yield payload


def iter_deepseek_tokens(lines: Iterable[bytes | str]) -> Iterator[str]:
    for payload in iter_sse_payloads(lines):
        if payload == "[DONE]":
            return
        try:
            event = json.loads(payload)
        except json.JSONDecodeError:
            continue
        for choice in event.get("choices", []):
            delta = choice.get("delta") or {}
            content = delta.get("content")
            if content:
                yield content


class DeepSeekClient:
    def __init__(self, config: DeepSeekConfig):
        self.config = config

    def stream_chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.7,
    ) -> Iterator[str]:
        if not self.config.api_key and self.config.requires_api_key():
            raise DeepSeekError("Missing DEEPSEEK_API_KEY.")

        endpoint = self.config.base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": model or self.config.model,
            "messages": messages,
            "temperature": temperature,
            "stream": True,
        }
        headers = {
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        }
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"

        request = Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.config.timeout) as response:
                yield from iter_deepseek_tokens(response)
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise DeepSeekError(f"DeepSeek HTTP {exc.code}: {detail}") from exc
        except URLError as exc:
            raise DeepSeekError(f"DeepSeek request failed: {exc.reason}") from exc
