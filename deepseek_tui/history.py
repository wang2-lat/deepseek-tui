from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path


DEFAULT_HISTORY_PATH = Path.home() / ".deepseek-tui" / "history.jsonl"


def append_history(role: str, content: str, *, path: Path = DEFAULT_HISTORY_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "role": role,
        "content": content,
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")

