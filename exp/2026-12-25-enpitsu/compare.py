"""records-*.json から、README の表の数字を出し直す。

    python exp/2026-12-25-enpitsu/compare.py

英字率は summary + novelty に占める A-Z/a-z の割合。簡体字は、日本語の文字コード (cp932) で
表せない漢字の数(视・觉・们 など)。日本語でもまれな漢字は数に入りうるので目安。
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def not_japanese(c: str) -> bool:
    if not "一" <= c <= "鿿":
        return False
    try:
        c.encode("cp932")
        return False
    except UnicodeEncodeError:
        return True


def latin(text: str) -> float:
    return len(re.findall(r"[A-Za-z]", text)) / max(1, len(text))


def summarize(path: Path) -> None:
    rows = json.loads(path.read_text(encoding="utf-8"))
    recs = [r["record"] for r in rows if r.get("record")]
    texts = [r["summary"] + r["novelty"] for r in recs]
    imp: dict[int, int] = {}
    for r in recs:
        imp[r["importance"]] = imp.get(r["importance"], 0) + 1
    print(f"## {path.stem}")
    print(f"  記録 {len(recs)} / 飛ばし {sum(1 for r in rows if r.get('skipped'))}")
    print(f"  英字率 {sum(map(latin, texts)) / len(texts):.0%}")
    print(f"  簡体字 {sum(1 for t in texts for c in t if not_japanese(c))} 字")
    found = sorted({c for t in texts for c in t if not_japanese(c)})
    print(f"  簡体字の例 {''.join(found[:30])}")
    print(f"  重要度 {dict(sorted(imp.items()))}")
    # 読んだ順の英字率。何本目から崩れるかを見る
    print("  順番ごとの英字率 " + " ".join(f"{latin(t):.2f}" for t in texts))
    print()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    for path in sorted(HERE.glob("records-*.json")):
        summarize(path)


if __name__ == "__main__":
    main()
