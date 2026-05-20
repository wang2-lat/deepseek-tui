import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from deepseek_tui.client import iter_deepseek_tokens, iter_sse_payloads, load_dotenv


class ClientParsingTests(unittest.TestCase):
    def test_iter_sse_payloads_skips_comments_and_empty_lines(self):
        lines = [
            b": keepalive\n",
            b"\n",
            b'data: {"ok": true}\n',
            b"data: [DONE]\n",
        ]

        self.assertEqual(list(iter_sse_payloads(lines)), ['{"ok": true}', "[DONE]"])

    def test_iter_deepseek_tokens_extracts_delta_content(self):
        lines = [
            b'data: {"choices":[{"delta":{"content":"hel"}}]}\n',
            b'data: {"choices":[{"delta":{"content":"lo"}}]}\n',
            b"data: [DONE]\n",
        ]

        self.assertEqual("".join(iter_deepseek_tokens(lines)), "hello")

    def test_load_dotenv_does_not_override_existing_environment(self):
        with TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                "DEEPSEEK_API_KEY=from-file\nDEEPSEEK_MODEL=deepseek-chat\n",
                encoding="utf-8",
            )
            with patch.dict("os.environ", {"DEEPSEEK_API_KEY": "existing"}, clear=True):
                load_dotenv(env_path)
                self.assertEqual(os.environ["DEEPSEEK_API_KEY"], "existing")
                self.assertEqual(os.environ["DEEPSEEK_MODEL"], "deepseek-chat")


if __name__ == "__main__":
    unittest.main()
