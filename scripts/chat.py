"""動いている LLM サーバーと、ターミナルで話す。サーバーの起動や停止はしない。

    python scripts/chat.py --root /path/to/workspace
    python scripts/chat.py --backend alt --think

/reset で会話を忘れる、/exit か Ctrl+C で終わる。
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from localdots.cli import find_root  # noqa: E402
from localdots.config import load_app  # noqa: E402
from localdots.llm import ChatClient, LLMError  # noqa: E402


def stream_chat(cfg, model: str, messages: list[dict], *, think: bool, max_tokens: int) -> str:
    body = {
        "model": model,
        "messages": messages,
        "temperature": cfg.temperature,
        "max_tokens": max_tokens,
        "stream": True,
        "chat_template_kwargs": {"enable_thinking": think},
    }
    headers = {"Content-Type": "application/json"}
    if cfg.api_key:
        headers["Authorization"] = f"Bearer {cfg.api_key}"
    req = urllib.request.Request(cfg.base_url.rstrip("/") + "/chat/completions",
                                 json.dumps(body).encode("utf-8"), headers)
    parts: list[str] = []
    in_reasoning = False
    started = time.monotonic()
    with urllib.request.urlopen(req, timeout=cfg.request_timeout_s) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                delta = json.loads(data)["choices"][0].get("delta", {})
            except (ValueError, KeyError, IndexError):
                continue
            # 思考モードの中身は薄く表示して、会話の履歴には入れない
            reasoning = delta.get("reasoning_content")
            if reasoning:
                if not in_reasoning:
                    print("\033[2m", end="")
                    in_reasoning = True
                print(reasoning, end="", flush=True)
            text = delta.get("content")
            if text:
                if in_reasoning:
                    print("\033[0m\n", end="")
                    in_reasoning = False
                parts.append(text)
                print(text, end="", flush=True)
    if in_reasoning:
        print("\033[0m", end="")
    print(f"\n\033[2m({time.monotonic() - started:.1f} 秒)\033[0m")
    return "".join(parts)


def main() -> int:
    for s in (sys.stdin, sys.stdout):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, help="localdots.toml のあるフォルダー(省略時は LOCALDOTS_ROOT またはカレントから探す)")
    ap.add_argument("--backend", help="localdots.toml の [backends.<名前>] を使う")
    ap.add_argument("--think", action="store_true", help="思考モードを使う")
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--system", default="", help="システムプロンプト")
    args = ap.parse_args()

    cfg = load_app(args.root or find_root(Path.cwd()), args.backend).backend
    try:
        models = ChatClient(cfg).list_models()
    except LLMError as e:
        print(f"{cfg.base_url} が応答しません。先に strata を起動してください。\n{e}")
        return 1
    model = cfg.model or models[0]
    print(f"{model} ({cfg.base_url}) と話します。/reset で会話を忘れる、/exit で終わる。\n")

    base = [{"role": "system", "content": args.system}] if args.system else []
    messages = list(base)
    while True:
        try:
            user = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not user:
            continue
        if user in ("/exit", "/quit"):
            return 0
        if user == "/reset":
            messages = list(base)
            print("(会話を忘れました)\n")
            continue
        messages.append({"role": "user", "content": user})
        try:
            reply = stream_chat(cfg, model, messages, think=args.think, max_tokens=args.max_tokens)
        except KeyboardInterrupt:
            print("\n(中断しました)\n")
            messages.pop()
            continue
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print(f"\nエラー: {e}\n")
            messages.pop()
            continue
        messages.append({"role": "assistant", "content": reply})
        print()


if __name__ == "__main__":
    raise SystemExit(main())
