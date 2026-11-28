---
name: python-coding-standards
description: >-
  モダンなPythonコーディング(3.12/3.13/3.14)のベストプラクティスを適用するSkill。PEP 695ジェネリクス構文、match文、uv/Ruff/mypyのツールチェーン、dataclass/Pydanticの使い分け、pathlib、pytestのfixture/parametrize、asyncio TaskGroup、よくあるアンチパターン(ミュータブルデフォルト引数・裸のexcept・globalの濫用)の回避を扱う。
  「Pythonで書いて」「このPythonコードをレビューして」「pytestのテストを書いて」「非同期処理を実装して」「pyproject.tomlを設定して」のような依頼があれば必ず使うこと。Pythonファイル(.py)を新規作成・編集する場面では明示的に頼まれていなくても適用する。
license: Unlicensed
---

# Python コーディング Skill

モダンなPython(3.12以降)のコーディング規約・イディオム・ツールチェーンを適用する。

## Core Principles

1. **型ヒントを省略しない**: 関数シグネチャには常に型を書き、`mypy`/`pyright`でチェック可能な状態を保つ。
2. **信頼境界でデータ構造を分ける**: 内部データは`dataclass`、外部入力(API・ユーザー入力)は`Pydantic`で検証する。
3. **標準ツールチェーンに従う**: `pyproject.toml`に設定を集約し、`uv`+`Ruff`+`mypy`/`pyright`+`pytest`を既定とする。
4. **例外は握りつぶさない**: 裸の`except:`を書かず、具体的な例外型を捕捉する。
5. **非同期は構造化する**: `asyncio.gather()`より`TaskGroup`を既定にし、例外伝播とキャンセルを正しく扱う。

## 1) 書く前に確認すること

- 対象のPythonバージョン(既定: 3.12以降。3.13/3.14固有の機能を使う場合はその旨明記)
- 既存プロジェクトに`pyproject.toml`があるか(あれば規約に従う。なければ下記の構成を提案)
- 非同期処理が必要か、外部入力の検証が必要か(Pydantic導入の判断)

## 2) 必須の基礎

### プロジェクト構成・ツールチェーン

```toml
[project]
name = "myapp"
requires-python = ">=3.12"
dependencies = ["pydantic>=2"]

[dependency-groups]
dev = ["pytest", "ruff", "mypy"]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM"]

[tool.mypy]
strict = true

[tool.pytest.ini_options]
addopts = "--cov=src --cov-report=term-missing"
```

`uv run` / `uv sync` / `uv add` で依存管理する。`.flake8`や`mypy.ini`のような分散設定ファイルは作らず`pyproject.toml`に集約する。

### 型システム(PEP 695)

```python
# クラス・関数・型エイリアスに直接ブラケット構文で型パラメータを書く
class Box[T]:
    def __init__(self, item: T) -> None:
        self.item = item

def first[T](items: list[T]) -> T:
    return items[0]

type IntOrStr = int | str
```

### match文は「構造」で分岐する場面に使う

```python
match command:
    case Move(x=0, y=0):
        pass
    case Move(x, y) if x == y:
        print("diagonal")
    case [first, *rest]:
        print(first, rest)
    case {"action": "quit"}:
        sys.exit()
    case _:
        raise ValueError("unknown command")
```

### データ構造: dataclass vs Pydantic

```python
from dataclasses import dataclass
from pydantic import BaseModel

@dataclass(slots=True, frozen=True)
class Point:  # 内部データ: 軽量・不変
    x: float
    y: float

class UserCreate(BaseModel):  # 外部入力: 検証が必要
    name: str
    age: int
```

内部データコンテナには`dataclass(slots=True)`(メモリ効率・属性アクセス速度向上)、APIペイロード・設定値・ユーザー入力など信頼境界を越えるデータには`Pydantic`を使う。

### pathlib / コンテキストマネージャ / f-string

```python
from pathlib import Path
config = Path.home() / ".config" / "app" / "settings.toml"
if config.exists():
    data = config.read_text(encoding="utf-8")

name = "world"
print(f"{name=}, {len(name)=}")  # デバッグ用自己文書化f-string
```

`os.path`は使わず`pathlib`で統一する。リソース管理(ファイル・DB接続・ロック)は必ず`with`文を使う。

## 3) テスト(pytest)

「単一テストが消費するデータを変える」なら`parametrize`、「複数テストが必要とするリソースを提供する」なら`fixture`。

```python
import pytest

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c  # setup → yield → teardown

@pytest.mark.parametrize(
    "input_value,expected",
    [
        pytest.param(1, 1, id="identity"),
        pytest.param(-1, 1, id="negative"),
        pytest.param(0, 0, id="zero"),
    ],
)
def test_abs(input_value, expected):
    assert abs(input_value) == expected
```

fixtureスコープは`function`から始め、セットアップが高コストかつ共有安全な場合のみ`class`/`module`/`session`に広げる。カバレッジは`--cov-report=term-missing`で未カバー行を可視化し、80%前後を目安にする。

## 4) 非同期処理(該当する場合)

```python
async def fetch_all(urls: list[str]) -> list[str]:
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(fetch(u)) for u in urls]
    return [t.result() for t in tasks]

async def fetch(url: str) -> str:
    async with asyncio.timeout(10):  # wait_forより推奨
        async with httpx.AsyncClient() as client:
            resp = await client.get(url)
            return resp.text
```

**落とし穴**:
- 無制限並行実行(タスクボム) → `asyncio.Semaphore`で並行数を制限する
- `create_task()`の結果をawaitも保存もしない(fire-and-forget) → 例外が握りつぶされる。`TaskGroup`を使うか参照を保持する
- 同期ブロッキングI/O(`requests.get()`等)をasync関数内で呼ぶ → イベントループが停止する。非同期クライアントか`asyncio.to_thread()`を使う
- `except Exception`で`CancelledError`を誤って捕捉する → キャンセル伝播が壊れる

## 5) パフォーマンス最適化(正しさを確認した後)

プロファイリング(`cProfile`等)で根拠を示さずに最適化しない。まず正しさとテストを通し、ボトルネックを実測してから対処する。

## 6) 避けるべきアンチパターン

```python
# NG: ミュータブルデフォルト引数(全呼び出しで共有される)
def add_item(item, bucket=[]):
    bucket.append(item)
    return bucket

# OK
def add_item(item, bucket=None):
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket

# NG: 裸のexcept(KeyboardInterruptやSystemExitまで捕捉)
try:
    risky()
except:
    pass

# OK: 具体的な例外型を捕捉
try:
    risky()
except (ValueError, KeyError) as exc:
    logger.warning("failed: %s", exc)
```

グローバル状態の書き込みは依存性注入やクラス/クロージャへのカプセル化で代替する。Ruffのデフォルトルールセットでこれらの多くは検出可能なので、lintを有効にすること自体が最初のアンチパターン対策になる。

## 7) 参考資料・テンプレート

- [`references/async-patterns.md`](references/async-patterns.md) — 並行数制限・タイムアウト・生産者/消費者パターン等の詳細
- [`references/testing-patterns.md`](references/testing-patterns.md) — fixtureスコープ・モック戦略・カバレッジ運用の詳細
- [`assets/templates/pyproject.toml`](assets/templates/pyproject.toml) — uv/Ruff/mypy/pytest設定済みの雛形(そのままコピーして使う)
- [`assets/templates/test_example.py`](assets/templates/test_example.py) — fixture/parametrizeの標準パターン雛形

## 8) 最終セルフチェック

- [ ] すべての関数シグネチャに型ヒントがあるか、`mypy --strict`相当のチェックが通るか
- [ ] 内部データは`dataclass`、外部入力は`Pydantic`で検証しているか
- [ ] ミュータブルデフォルト引数・裸の`except:`・グローバル状態の書き込みがないか
- [ ] 非同期コードで`TaskGroup`を使い、キャンセル伝播を壊していないか
- [ ] `pyproject.toml`にRuff/mypy/pytestの設定が集約されているか
- [ ] テストは`fixture`/`parametrize`を適切に使い分けているか
