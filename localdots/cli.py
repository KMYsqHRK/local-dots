"""python -m localdots <command>"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

from . import dotenv
from .backend import BackendError
from .config import ConfigError, load_app, load_dots
from .inbox import Inbox
from .scheduler import due_dots, is_due, run_dots
from .state import DotState, now_local

DOT_TEMPLATE = """\
description = "{name} の説明を一行で"
enabled = true

[schedule]
every = "1h"
# at = "02:00"
# window = ["00:00", "06:00"]
# manual = true

[agent]
max_steps = 10
instructions_file = "instructions.md"
"""

INSTRUCTIONS_TEMPLATE = """\
ここに担当の仕事内容を書く。毎回の実行で何を確認し、何をして、いつ finish するか。
"""

TOOLS_TEMPLATE = '''\
"""この dot 専用のツール。@tool を付けた関数が LLM から呼べるようになる。"""

from localdots.tools import tool


@tool
def example(ctx, text: str) -> dict:
    """例: 受け取った文字列の長さを返す。"""
    return {"length": len(text)}
'''

WORKSPACE_CONFIG_TEMPLATE = """\
# local-dots ワークスペース設定

[backend]
# OpenAI 互換サーバーの場所(Strata / llama-server / Ollama など)
base_url = "http://127.0.0.1:8080/v1"
model = ""                # 空なら /v1/models の先頭

# true なら、サーバーが止まっていれば start_cmd で起動し、終わったら stop_cmd で止める。
# もともと動いていたサーバーは止めない。
manage = false
start_cmd = []
stop_cmd = []
startup_timeout_s = 600

temperature = 0.3
max_tokens = 1024
context_tokens = 8192
thinking = false

# 別のモデルを試すプロファイル例: localdots --backend alt run <dot>
# [backends.alt]
# base_url = "http://127.0.0.1:8081/v1"
# start_cmd = [...]

[paths]
# 複数リポジトリの dot をまとめて動かすときは dots_dirs = ["dots", "../other-dots/dots"]
dots_dir = "dots"
state_dir = "state"

# 担当ごとの設定上書き例(enabled / schedule / settings)
# [dots.my-dot.schedule]
# at = "03:00"
# days = "weekdays"
"""

ENV_EXAMPLE_TEMPLATE = """\
# 機密情報(API キー・メール設定など)。.env にコピーして使う(.gitignore 対象)

# メール送信(localdots.mail.send_markdown を使う dot 向け)
# LOCALDOTS_SMTP_USER=you@gmail.com
# LOCALDOTS_SMTP_PASSWORD=xxxx-xxxx-xxxx-xxxx
# LOCALDOTS_MAIL_TO=you@example.com
# LOCALDOTS_SMTP_HOST=smtp.gmail.com
# LOCALDOTS_SMTP_PORT=465
"""

GITIGNORE_TEMPLATE = """\
state/
reports/
.env
__pycache__/
*.pyc
.venv/
"""


def find_root(start: Path) -> Path:
    env_root = os.environ.get("LOCALDOTS_ROOT")
    if env_root:
        return Path(env_root).expanduser().resolve()
    for p in [start, *start.parents]:
        if (p / "localdots.toml").exists():
            return p
    return start


def cmd_list(app, dots, args) -> int:
    if not dots:
        dirs = ", ".join(str(d) for d in app.dots_dirs)
        print(f"dot がありません({dirs})")
    inbox = Inbox(app.state_dir)
    now = now_local()
    for d in dots.values():
        status = DotState(app.state_dir, d.name).load_status()
        due, why = is_due(d, status, inbox, now)
        mark = "●" if due else "・"
        print(f"{mark} {d.name:<24} {status.get('status', 'idle'):<8} {why}")
        if d.description:
            print(f"    {d.description}")
    return 0


def cmd_status(app, dots, args) -> int:
    d = _get(dots, args.name)
    status = DotState(app.state_dir, d.name).load_status()
    for k, v in status.items():
        print(f"{k}: {v}")
    notes = DotState(app.state_dir, d.name).notes()[:5]
    if notes:
        print("notes:")
        for n in notes:
            print(f"  - {n['text']}")
    return 0


def _logger_dir(state_dir: Path, echo: bool = True):
    """画面と state/localdots.log の両方に書く(タスクスケジューラーから動かすと画面は無いので)。"""
    path = state_dir / "localdots.log"
    path.parent.mkdir(parents=True, exist_ok=True)

    def log(line: str) -> None:
        if echo:
            print(line)
        with path.open("a", encoding="utf-8") as f:
            f.write(f"{now_local():%Y-%m-%d %H:%M:%S} {line}\n")

    return log


def _logger(app, echo: bool = True):
    return _logger_dir(app.state_dir, echo=echo)


def _run_logger(app):
    log = _logger(app)
    if app.backend_name:
        log(f"[backend] {app.backend_name} を使います({app.backend.base_url})")
    return log


def cmd_run(app, dots, args) -> int:
    targets = [_get(dots, n) for n in args.names]
    results = run_dots(app, targets, manage=False if args.no_manage else None, log=_run_logger(app))
    return 0 if all(r.outcome != "error" for r in results) else 1


def cmd_tick(app, dots, args) -> int:
    targets = due_dots(app, dots.values())
    if not targets:
        print("期限の来た dot はありません")
        return 0
    results = run_dots(app, targets, manage=False if args.no_manage else None, log=_run_logger(app))
    return 0 if all(r.outcome != "error" for r in results) else 1


def cmd_watch(app, dots, args) -> int:
    print(f"{args.interval} 秒ごとに tick します(Ctrl+C で終了)")
    while True:
        try:
            cmd_tick(app, load_dots(app), args)
        except (BackendError, RuntimeError) as e:
            print(f"[watch] {e}", file=sys.stderr)
        time.sleep(args.interval)


def cmd_inbox(app, dots, args) -> int:
    items = Inbox(app.state_dir).list(pending_only=not args.all)
    if not items:
        print("質問はありません")
    for q in items:
        print(f"[{q['id']}] {q['dot']}  ({q['asked_at']})")
        print(f"  Q: {q['question']}")
        if q["options"]:
            print(f"  選択肢: {' / '.join(q['options'])}")
        if q["answer"] is not None:
            print(f"  A: {q['answer']}")
    return 0


def cmd_answer(app, dots, args) -> int:
    try:
        q = Inbox(app.state_dir).answer(args.id, args.text)
    except KeyError:
        print(f"質問 {args.id} が見つかりません", file=sys.stderr)
        return 1
    print(f"{q['dot']} に回答しました。次の tick で続きから動きます")
    return 0


def cmd_new(app, dots, args) -> int:
    if (app.dots_dir / "dot.toml").exists():
        raise ConfigError(f"{app.dots_dir} は単体の dot フォルダーなので、その中に新しい dot は作れません")
    path = app.dots_dir / args.name
    if path.exists():
        print(f"{path} はもうあります", file=sys.stderr)
        return 1
    path.mkdir(parents=True)
    (path / "dot.toml").write_text(DOT_TEMPLATE.format(name=args.name), encoding="utf-8")
    (path / "instructions.md").write_text(INSTRUCTIONS_TEMPLATE, encoding="utf-8")
    (path / "tools.py").write_text(TOOLS_TEMPLATE, encoding="utf-8")
    print(f"{path} を作りました。dot.toml と instructions.md を書き換えてください")
    return 0


def cmd_init(args) -> int:
    if args.root is not None and args.dir is not None:
        print("エラー: --root と dir を同時には指定できません", file=sys.stderr)
        return 1
    target_dir = args.dir if args.dir is not None else (args.root if args.root is not None else Path("."))
    root = target_dir.expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    (root / "dots").mkdir(exist_ok=True)
    created: list[str] = []
    for name, content in [
        ("localdots.toml", WORKSPACE_CONFIG_TEMPLATE),
        (".env.example", ENV_EXAMPLE_TEMPLATE),
        (".gitignore", GITIGNORE_TEMPLATE),
    ]:
        target = root / name
        if not target.exists():
            target.write_text(content, encoding="utf-8")
            created.append(name)
    if created:
        print(f"{root} に作成しました: {', '.join(created)}")
    else:
        print(f"{root} はすでに初期化されています")
    return 0


def _get(dots, name):
    if name not in dots:
        raise ConfigError(f"dot {name!r} がありません。あるのは: {', '.join(dots) or 'なし'}")
    return dots[name]


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # Windows のコンソールでも日本語を崩さない
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    p = argparse.ArgumentParser(prog="localdots", description="ローカル LLM で動く、担当を持ったエージェント")
    p.add_argument("--root", type=Path, help="localdots.toml のあるフォルダー(省略時は LOCALDOTS_ROOT またはカレントから探す)")
    p.add_argument("--backend", help="localdots.toml の [backends.<名前>] で動かす(例: alt)。省略時は [backend]")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("init", help="新しいワークスペース(localdots.toml など)を初期化する")
    s.add_argument("dir", nargs="?", type=Path, default=None, help="初期化するフォルダー(省略時は --root またはカレント)")
    sub.add_parser("list", help="dot の一覧と、次に動く時刻")
    s = sub.add_parser("status", help="dot の状態と最近の記憶")
    s.add_argument("name")
    s = sub.add_parser("run", help="スケジュールを無視して今すぐ動かす")
    s.add_argument("names", nargs="+")
    s.add_argument("--no-manage", action="store_true", help="LLM サーバーを起動・停止しない")
    s = sub.add_parser("tick", help="期限の来た dot だけを動かす(タスクスケジューラーから呼ぶ)")
    s.add_argument("--no-manage", action="store_true", help="LLM サーバーを起動・停止しない")
    s = sub.add_parser("watch", help="tick を一定間隔で繰り返す(前面で動かしたいとき)")
    s.add_argument("--interval", type=int, default=300)
    s.add_argument("--no-manage", action="store_true")
    s = sub.add_parser("inbox", help="人への質問の一覧")
    s.add_argument("--all", action="store_true", help="回答済みも表示する")
    s = sub.add_parser("answer", help="質問に答える")
    s.add_argument("id")
    s.add_argument("text")
    s = sub.add_parser("new", help="新しい dot のひな形を作る")
    s.add_argument("name")

    args = p.parse_args(argv)
    if args.command == "init":
        return cmd_init(args)
    commands = {
        "list": cmd_list, "status": cmd_status, "run": cmd_run, "tick": cmd_tick, "watch": cmd_watch,
        "inbox": cmd_inbox, "answer": cmd_answer, "new": cmd_new,
    }
    root = (args.root or find_root(Path.cwd())).expanduser().resolve()
    try:
        explicit_root = args.root is not None or bool(os.environ.get("LOCALDOTS_ROOT"))
        app = load_app(root, backend=args.backend, require_config=explicit_root)
        dotenv.load(app.root / ".env")  # メールのパスワードや API キー(git に入れない)
        dots = load_dots(app)
        return commands[args.command](app, dots, args)
    except (ConfigError, BackendError, RuntimeError) as e:
        print(f"エラー: {e}", file=sys.stderr)
        if "app" in locals():
            _logger(app, echo=False)(f"エラー: {e}")
        elif root.is_dir():
            _logger_dir(root / "state", echo=False)(f"エラー: {e}")
        return 1
    except KeyboardInterrupt:
        return 130
