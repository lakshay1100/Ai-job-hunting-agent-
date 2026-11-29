"""
Provider layer: Groq and Gemini both offer an OpenAI-compatible endpoint,
so one small client works for both. Switch with PROVIDER in .env.
"""
import json
import os
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent

PROVIDERS = {
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY", "GROQ_MODEL"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai",
               "GEMINI_API_KEY", "GEMINI_MODEL"),
}


def _load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_env()


class LLM:
    def __init__(self, provider=None):
        self.provider = (provider or os.getenv("PROVIDER", "groq")).lower()
        if self.provider not in PROVIDERS:
            raise SystemExit(f"Unknown PROVIDER '{self.provider}'. Use groq or gemini.")
        base, key_env, model_env = PROVIDERS[self.provider]
        self.url = f"{base}/chat/completions"
        self.key = os.getenv(key_env, "")
        self.model = os.getenv(model_env, "")
        if not self.key:
            raise SystemExit(f"Missing {key_env} in .env file.")
        if not self.model:
            raise SystemExit(f"Missing {model_env} in .env file.")

    def ask(self, system, user, retries=4):
        payload = {"model": self.model, "temperature": 0,
                   "messages": [{"role": "system", "content": system},
                                {"role": "user", "content": user}]}
        headers = {"Authorization": f"Bearer {self.key}"}
        for attempt in range(retries):
            r = requests.post(self.url, json=payload, headers=headers, timeout=90)
            if r.status_code == 429:
                wait = 15 * (attempt + 1)
                print(f"    [rate limit] waiting {wait}s...")
                time.sleep(wait)
                continue
            if r.status_code >= 400:
                raise RuntimeError(f"{self.provider} error {r.status_code}: {r.text[:300]}")
            return r.json()["choices"][0]["message"]["content"]
        raise RuntimeError("Rate limit retries exhausted. Try again later.")

    def ask_json(self, system, user):
        text = self.ask(system, user)
        match = re.search(r"\{.*\}", text, re.S)   # tolerate ```json fences
        if not match:
            raise ValueError(f"No JSON in reply: {text[:200]}")
        return json.loads(match.group(0))
