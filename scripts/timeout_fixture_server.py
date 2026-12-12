"""Isolated local fault injection: no real key and no remote LLM requests.

Run in a disposable lab container, then point voice_benchmark at its published port.
"""

from __future__ import annotations

import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class SlowProvider(BaseHTTPRequestHandler):
    def do_POST(self):
        time.sleep(10)
        self.send_response(503)
        self.end_headers()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    os.environ.update({
        "LLM_API_KEY": "local-timeout-test", "OPENAI_API_KEY": "local-timeout-test",
        "LLM_BASE_URL": "http://127.0.0.1:9876/v1", "LLM_TIMEOUT_SECS": "1",
        "LLM_KB_FALLBACK": "true", "STT_PROVIDER": "faster-whisper", "STT_MODEL": "small",
        "TTS_PROVIDER": "espeak-ng", "TTS_VOICE": "vi",
        "HF_HUB_CACHE": "/app/logs/model-cache",
    })
    provider = ThreadingHTTPServer(("127.0.0.1", 9876), SlowProvider)
    threading.Thread(target=provider.serve_forever, daemon=True).start()
    from voice_agent.web import serve

    serve("0.0.0.0", 7860)
