"""Talks to a local Ollama server. Standard library only."""
import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass


class LLMError(RuntimeError):
    """The model server failed. The run is stopped and not scored."""


@dataclass
class Reply:
    text: str
    prompt_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0


class OllamaClient:
    name = "ollama"

    def __init__(self, settings):
        self.s = settings
        self.info = {}

    def _call(self, path, payload=None, timeout=15):
        req = urllib.request.Request(self.s.ollama_url.rstrip("/") + path,
                                     data=None if payload is None else json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())

    def ready(self):
        try:
            models = self._call("/api/tags")["models"]
            version = self._call("/api/version")["version"]
        except (urllib.error.URLError, OSError, KeyError, ValueError) as e:
            return False, f"Ollama does not answer at {self.s.ollama_url} ({e}). Install it and start it."
        for m in models:
            if m["name"] == self.s.model:
                self.info = {"model": m["name"], "digest": m.get("digest"), "ollama_version": version}
                return True, f"{m['name']} digest {str(m.get('digest'))[:12]}"
        return False, f"The model is missing. Run: ollama pull {self.s.model}"

    def chat(self, system, user, seed, schema=None, meta=None):
        payload = {
            "model": self.s.model, "stream": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "options": {"seed": seed, "temperature": self.s.temperature,
                        "num_ctx": self.s.num_ctx, "num_predict": self.s.num_predict},
        }
        payload["keep_alive"] = "3h"          # all three models stay in GPU memory
        if self.s.model.startswith(("gemma4", "qwen3")):
            payload["think"] = False          # these models can write hidden reasoning first; nobody gets that here
        if schema:
            payload["format"] = schema
        last = None
        for wait in (0, 3, 10):
            time.sleep(wait)
            try:
                t = time.time()
                d = self._call("/api/chat", payload, self.s.request_timeout)
                return Reply(d["message"]["content"], d.get("prompt_eval_count", 0),
                             d.get("eval_count", 0), round(time.time() - t, 2))
            except (urllib.error.URLError, OSError, KeyError, ValueError) as e:
                last = e
        raise LLMError(f"Ollama failed three times: {last}")
