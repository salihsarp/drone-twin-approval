# Copied from DarkFactory dfagent/llm.py (Ollama + Claude HTTP clients, budget ledger); config import switched to dt1h.
"""Model clients: Ollama (local small models), Claude (HTTP), and scripted fakes for tests.

All clients take a system prompt + a list of {"role", "content"} messages and return
(text, usage) where usage = {"in": int, "out": int, "usd": float, "secs": float}.
The Claude client keeps its own ledger (runs/ledger.jsonl) and refuses calls once the
budget would be exceeded.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Callable

import requests

from dt1h import config as C


class BudgetExceeded(RuntimeError):
    pass


class FatalClientError(RuntimeError):
    """Not worth retrying and not specific to one episode (bad API key, unknown model, Ollama not running).
    The runner stops the whole run instead of recording the same failure for every episode."""


def _api_error(r) -> str:
    try:
        e = r.json().get("error", {})
        return f"HTTP {r.status_code} {e.get('type', '')}: {e.get('message', '')}".strip()
    except Exception:
        return f"HTTP {r.status_code}: {r.text[:200]}"


class Ledger:
    def __init__(self, path: Path, budget_usd: float) -> None:
        self.path, self.budget = Path(path), float(budget_usd)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def spent(self) -> float:
        if not self.path.exists():
            return 0.0
        return sum(json.loads(l)["usd"] for l in self.path.read_text().splitlines() if l.strip())

    def check(self, reserve: float) -> None:
        s = self.spent()
        if s + reserve > self.budget:
            raise BudgetExceeded(f"budget ${self.budget:.2f} would be exceeded (spent ${s:.2f})")

    def add(self, model: str, tin: int, tout: int, usd: float) -> None:
        with open(self.path, "a") as f:
            f.write(json.dumps({"t": time.time(), "model": model, "in": tin, "out": tout, "usd": usd}) + "\n")


def load_env(path: Path) -> dict[str, str]:
    env = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


class ClaudeClient:
    URL = "https://api.anthropic.com/v1/messages"

    def __init__(self, model: str, ledger: Ledger, api_key: str | None = None, workspace_id: str | None = None,
                 max_tokens: int = 2000, timeout: float = 120.0) -> None:
        env_file = Path(os.environ.get("DFAGENT_ENV", Path.home() / ".config" / "dfagent" / ".env"))
        env = {**load_env(env_file), **os.environ}
        self.model = model
        self.key = api_key or env.get("ANTHROPIC_API_KEY")
        self.workspace = workspace_id or env.get("ANTHROPIC_WORKSPACE_ID")
        if not self.key:
            raise RuntimeError(f"ANTHROPIC_API_KEY not set (put it in {env_file})")
        self.ledger, self.max_tokens, self.timeout = ledger, max_tokens, timeout
        self.price = C.PRICES_PER_MTOK.get(model, (5.0, 25.0))

    def chat(self, system: str, messages: list[dict[str, str]]) -> tuple[str, dict[str, Any]]:
        approx_in = sum(len(m["content"]) for m in messages) / 3.5 + len(system) / 3.5
        self.ledger.check(approx_in * self.price[0] / 1e6 + self.max_tokens * self.price[1] / 1e6)
        headers = {"x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
        if self.workspace:
            headers["anthropic-workspace-id"] = self.workspace
        body = {"model": self.model, "max_tokens": self.max_tokens, "system": system, "messages": messages}
        t0 = time.time()
        last_err = None
        for attempt in range(4):
            try:
                r = requests.post(self.URL, headers=headers, json=body, timeout=self.timeout)
                if r.status_code in (400, 401, 403, 404):        # bad key / model / request: retrying cannot help
                    raise FatalClientError(f"Claude API ({self.model}): {_api_error(r)}")
                if r.status_code in (429, 500, 502, 503, 529):
                    last_err = f"HTTP {r.status_code}: {r.text[:200]}"
                    time.sleep(5 * (attempt + 1))
                    continue
                r.raise_for_status()
                d = r.json()
                break
            except requests.RequestException as e:
                last_err = repr(e)
                time.sleep(5 * (attempt + 1))
        else:
            raise RuntimeError(f"Claude API failed: {last_err}")
        text = "".join(b.get("text", "") for b in d.get("content", []) if b.get("type") == "text")
        u = d.get("usage", {})
        tin = int(u.get("input_tokens", 0)) + int(u.get("cache_read_input_tokens", 0) or 0) + int(u.get("cache_creation_input_tokens", 0) or 0)
        tout = int(u.get("output_tokens", 0))
        usd = tin * self.price[0] / 1e6 + tout * self.price[1] / 1e6
        self.ledger.add(self.model, tin, tout, usd)
        return text, {"in": tin, "out": tout, "usd": usd, "secs": time.time() - t0, "stop": d.get("stop_reason")}


AGENT_SCHEMA = {
    "type": "object",
    "properties": {
        "tool": {"type": "string"},
        "args": {"type": "object"},
        "final": {"type": "object"},
    },
}


class OllamaClient:
    def __init__(self, model: str, host: str | None = None, num_ctx: int = 16384, think: bool | None = None,
                 timeout: float = 600.0, seed: int | None = None, use_format: bool = True) -> None:
        self.model = model
        self.host = (host or os.environ.get("OLLAMA_HOST") or "http://localhost:11434").rstrip("/")
        if not self.host.startswith("http"):
            self.host = "http://" + self.host
        self.num_ctx, self.think, self.timeout, self.seed, self.use_format = num_ctx, think, timeout, seed, use_format

    def chat(self, system: str, messages: list[dict[str, str]]) -> tuple[str, dict[str, Any]]:
        body: dict[str, Any] = {"model": self.model, "stream": False,
                                "messages": [{"role": "system", "content": system}] + messages,
                                "options": {"num_ctx": self.num_ctx}}
        if self.seed is not None:
            body["options"]["seed"] = int(self.seed)
        if self.use_format:
            body["format"] = AGENT_SCHEMA
        if self.think is not None:
            body["think"] = bool(self.think)
        t0 = time.time()
        retries = 0
        for attempt in range(3):          # amendment A7: retry server errors (harmony tool-call parser) with a new seed
            if attempt and self.seed is not None:
                body["options"]["seed"] = int(self.seed) + 1000 * attempt
            try:
                r = requests.post(f"{self.host}/api/chat", json=body, timeout=self.timeout)
            except requests.ConnectionError as e:
                raise FatalClientError(f"Ollama not reachable at {self.host} (is the Ollama app running?): {e!r}") from e
            if r.status_code == 404:
                raise FatalClientError(f"Ollama model {self.model!r} not found ({r.text[:200]}); pull it: ollama pull {self.model}")
            if r.status_code < 500:
                break
            retries += 1
        if r.status_code >= 400:
            raise requests.HTTPError(f"{r.status_code} from Ollama after {retries} retries: {r.text[:300]}")
        d = r.json()
        msg = d.get("message", {}) or {}
        text, native = msg.get("content", "") or "", 0
        calls = msg.get("tool_calls") or []
        if not text.strip() and calls:      # amendment A6: native tool-call channel (gpt-oss)
            f = (calls[0] or {}).get("function", {}) or {}
            name = str(f.get("name", "")).split(".")[-1]
            args = f.get("arguments") or {}
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except ValueError:
                    args = {}
            text = json.dumps({"final": args} if name == "final" else {"tool": name, "args": args})
            native = 1
        return text, {"in": int(d.get("prompt_eval_count", 0) or 0), "out": int(d.get("eval_count", 0) or 0),
                      "usd": 0.0, "secs": time.time() - t0, "native_calls": native, "retries": retries}


class ScriptedClient:
    """Test double: `policy(system, messages) -> str` decides each reply."""

    def __init__(self, policy: Callable[[str, list[dict[str, str]]], str], model: str = "scripted") -> None:
        self.policy, self.model = policy, model

    def chat(self, system: str, messages: list[dict[str, str]]) -> tuple[str, dict[str, Any]]:
        return self.policy(system, messages), {"in": 0, "out": 0, "usd": 0.0, "secs": 0.0}


def make_client(spec: str, ledger: Ledger | None = None, seed: int | None = None):
    """'claude:claude-haiku-5-5' | 'ollama:qwen3:8b' | 'ollama:qwen3:8b@think' """
    kind, _, name = spec.partition(":")
    if kind == "claude":
        if ledger is None:
            raise ValueError("Claude needs a ledger")
        return ClaudeClient(name, ledger)
    if kind == "ollama":
        think, use_format = None, True
        while "@" in name:
            name, _, opt = name.rpartition("@")
            if opt == "think":
                think = True
            elif opt == "nothink":
                think = False
            elif opt == "noformat":
                use_format = False
            else:
                raise ValueError(f"unknown option @{opt} in {spec}")
        return OllamaClient(name, think=think, seed=seed, use_format=use_format)
    raise ValueError(spec)


# ----------------------------------------------------------------------------- pre-flight check
def check(specs: list[str]) -> bool:
    """`python -m dt1h.llm check claude:claude-haiku-5-5 ollama:qwen3:4b`
    Confirms each model answers before a long run. Never prints the API key itself."""
    ok_all = True
    for spec in specs:
        kind, _, name = spec.partition(":")
        if kind == "claude":
            env_file = Path(os.environ.get("DFAGENT_ENV", Path.home() / ".config" / "dfagent" / ".env"))
            env = load_env(env_file)
            key = os.environ.get("ANTHROPIC_API_KEY") or env.get("ANTHROPIC_API_KEY", "")
            src = "environment variable" if os.environ.get("ANTHROPIC_API_KEY") else str(env_file)
            print(f"[check] {spec}: key file {env_file} {'exists' if env_file.exists() else 'MISSING'}; "
                  f"names in it: {sorted(env) or '-'}; key from {src}")
            if key:
                odd = [w for w, bad in (("spaces", any(c.isspace() for c in key)), ("'#' (a comment?)", "#" in key),
                                        ("quotes", any(c in key for c in "\"'"))) if bad]
                print(f"[check]   key: {len(key)} characters, starts with {key[:7]!r}"
                      + (f", contains {', '.join(odd)}" if odd else "")
                      + ("" if key.startswith("sk-ant-") else "  <- an Anthropic API key starts with 'sk-ant-'"))
            try:
                c = ClaudeClient(name, Ledger(C.RUNS / "ledger.jsonl", C.DEFAULT_BUDGET_USD), max_tokens=16)
                text, u = c.chat("Reply with the single word OK.", [{"role": "user", "content": "Ping."}])
                print(f"[check]   OK: {name} replied {text.strip()[:20]!r} ({u['in']} in / {u['out']} out tokens)")
            except Exception as e:
                ok_all = False
                print(f"[check]   FAILED: {e}")
                if "401" in str(e) or "authentication" in str(e).lower():
                    print("[check]   -> the API rejected the key. Create a new key in the Claude Console (API keys) and put "
                          f"one line in {env_file}:  ANTHROPIC_API_KEY=sk-ant-...")
        elif kind == "ollama":
            model = name.split("@")[0]
            host = (os.environ.get("OLLAMA_HOST") or "http://localhost:11434").rstrip("/")
            host = host if host.startswith("http") else "http://" + host
            try:
                tags = requests.get(f"{host}/api/tags", timeout=10).json().get("models", [])
                names = {m.get("name") for m in tags} | {m.get("model") for m in tags}
                if model in names or f"{model}:latest" in names:
                    print(f"[check] {spec}: OK (model present in Ollama)")
                else:
                    ok_all = False
                    print(f"[check] {spec}: FAILED, not in Ollama. Pull it: ollama pull {model}")
            except requests.RequestException as e:
                ok_all = False
                print(f"[check] {spec}: FAILED, Ollama not reachable at {host} ({e!r}). Start the Ollama app.")
        else:
            print(f"[check] {spec}: unknown model kind")
            ok_all = False
    return ok_all


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3 and sys.argv[1] == "check":
        sys.exit(0 if check(sys.argv[2:]) else 1)
    print("usage: python -m dt1h.llm check claude:claude-haiku-5-5 ollama:qwen3:4b")
    sys.exit(2)
