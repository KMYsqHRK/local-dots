# local-dots

ローカル LLM で動く、**担当を持ったエージェント**の小さな実行エンジンです。
仕事を割り当てておくと定期的に起きて少しずつ進め、判断が必要なときだけ人に質問します。

- **常駐しない**: 期限の来た担当があるときだけ LLM サーバー(Strata / llama-server など)を起動し、終わったら止めます。
- **小さいコンテキストで回る**: ループと記録はコードが持ち、LLM には次の行動を選ばせるだけです。会話は実行ごとに捨て、要約と記憶だけを引き継ぎます。
- **エンジンとタスクを分離**: このリポジトリは実行エンジンに絞り、実際の担当(dot)や環境設定・状態ファイルは別のワークスペース(プライベートリポジトリなど)に置いて運用します。
- Python 3.11+ の標準ライブラリだけで動きます。OpenAI 互換 API(`/v1/chat/completions`)なら任意のサーバーで使えます。

設計の詳細は [docs/DESIGN.md](docs/DESIGN.md) にあります。

## インストールとワークスペースの作成

エンジンをインストールします:

```powershell
pip install -e .
```

自分のタスクを管理するワークスペースフォルダー(別リポジトリなど)を初期化します:

```powershell
localdots init /path/to/my-dots
cd /path/to/my-dots
```

`localdots init` は `localdots.toml` / `.env.example` / `.gitignore` / `dots/` を作ります。
既存のテンプレートは [localdots.example.toml](localdots.example.toml) と [.env.example](.env.example) を参照してください。

## 使い方

ワークスペース直下で実行するか、`--root <path>`(または環境変数 `LOCALDOTS_ROOT`)を指定します。

```powershell
localdots list                  # 担当の一覧と、次に動く時刻
localdots run my-dot            # 今すぐ動かす(サーバーを自動で起動・停止)
localdots tick                  # 期限の来た担当だけを動かす
localdots inbox                 # 担当からの質問
localdots answer <id> "回答"    # 質問に答える(次の tick で続きから動く)
localdots status my-dot         # 状態と最近の記憶
localdots new my-dot            # 新しい担当のひな形を作成
```

サーバーをすでに手で起動している場合や、起動・停止させたくない場合は `--no-manage` を付けます。

### 別のモデルを試す

`localdots.toml` の `[backends.<名前>]` に `[backend]` と違う項目だけを書いておくと、`--backend <名前>` を付けたときだけそちらで動きます。

```powershell
localdots --backend alt run my-dot
```

### 複数のタスクリポジトリを束ねる

`localdots.toml` の `[paths]` で `dots_dirs` を使うと、別フォルダーや別リポジトリに置いた複数の担当群を1つの `tick` でまとめて動かせます。同じ LLM サーバーを共有する場合は、別々に `tick` を登録すると起動・停止が競合するため、1つのワークスペースの `tick` に束ねて運用してください。

```toml
[paths]
dots_dirs = [
  "dots",
  "../other-tasks/dots",
]
state_dir = "state"
```

### 定期実行(Windows タスクスケジューラー)

ワークスペースを指定して、`tick` を15分ごとに呼ぶタスクを登録します(期限の来た担当が無ければ LLM サーバーは起動しません)。

```powershell
powershell -ExecutionPolicy Bypass -File scripts\register-task.ps1 -Root C:\path\to\my-dots
```

外すときは `Unregister-ScheduledTask -TaskName local-dots-tick` です。

> **Windows での注意**: Strata のように `%LOCALAPPDATA%` に書き込むサーバーを使う場合、サンドボックス化されたアプリ(Claude Desktop など)の中から起動すると書き込み先が仮想化されることがあります。通常の PowerShell またはタスクスケジューラーから実行してください。

## 担当(dot)を作る

```
dots/<name>/
  dot.toml          説明・スケジュール・1回の行動数の上限
  instructions.md   仕事内容(LLM への指示)
  tools.py          この担当専用のツール(任意)
```

```toml
description = "夜間にパラメータスタディを進める"

[schedule]
every = "30m"               # または at = "02:00"(毎日1回)、manual = true(手動のみ)
window = ["01:00", "06:00"] # この時間帯だけ動く(任意)
# days = "weekdays"         # 動かす曜日(任意)。["mon", "wed"] のようにも書ける

[agent]
max_steps = 10
```

専用ツールは `@tool` を付けた関数です。第1引数は `ctx`(`ToolContext`)で、`ctx.state.data` に担当ごとの永続データを置けます。別の担当のフォルダーを参照したいときは `ctx.dot_dir("<name>")` を使います。
型注釈と docstring がそのまま LLM への説明になります。

```python
from localdots.tools import tool

@tool
def evaluate(ctx, x: float, y: float) -> dict:
    """パラメータ (x, y) で1回評価して loss を返す。"""
    ...
```

すべての担当で使える組み込みツール:

| ツール | 用途 |
|---|---|
| `note(text)` | 次回以降も覚えておく気づきを残す |
| `ask_human(question, options)` | 人に質問して止まる。回答が来たら続きから動く |
| `snooze(minutes, reason)` | 次に起きる時刻を自分で決める(タイミングを選ぶエージェント向け) |
| `finish(summary)` | 今回の仕事を終える。summary は次回に読まれる |

## サンプル: `examples/param-sweep-demo`

2変数の目的関数を最小化する最小のパラメータスタディのサンプルです。1回の実行で最大4点を評価し、結果と気づきを残して終わります。
ワークスペースの `dots/` にコピーして試せます。

## 機密情報とメール送信(`.env`)

パスワードや API キーはワークスペース直下の `.env` に書きます(git には入れません)。コマンド実行時に自動で読み込まれ、既存の環境変数があればそちらが優先されます。

メール通知を行いたい dot は、ツールの中から `localdots.mail.send_markdown(subject, markdown)` を呼び出せます(設定項目は [.env.example](.env.example) を参照)。

## テスト

```powershell
python -m unittest discover -s tests
```

LLM を使わず、台本どおりに応答する偽のモデルで、実行ループ・スケジュール・受信箱・複数 `dots_dirs` などを検証します。

## 状態ファイル

ワークスペースの `state/` に、担当ごとの状態・記憶・データ・実行記録(`runs/*.jsonl`)と受信箱が置かれます。
