# pytest 詳細パターン集

## fixtureスコープの選び方

| スコープ | 使う場面 |
| - | - |
| `function`(既定) | 大半のケース。安全第一でここから始める |
| `class` | クラス内の複数テストで同じ重いセットアップを共有したい |
| `module` | ファイル内の全テストで共有安全なリソース(読み取り専用DB接続等) |
| `session` | テストスイート全体で1回だけ(Dockerコンテナ起動等、非常に高コストな場合のみ) |

スコープを広げるほど「テストの独立性」が下がる。安全に共有できないリソース
(状態を持つオブジェクト)は`function`スコープのままにする。

## パラメータ化fixture(indirect=True)

```python
@pytest.fixture
def db_engine(request):
    engine_type = request.param
    if engine_type == "sqlite":
        return create_sqlite_engine()
    elif engine_type == "postgres":
        return create_postgres_engine()

@pytest.mark.parametrize("db_engine", ["sqlite", "postgres"], indirect=True)
def test_query(db_engine):
    assert db_engine.execute("SELECT 1").fetchone() == (1,)
```

パラメータ値を直接渡す代わりに、`request.param`経由でfixture側に構築ロジック
を委譲できる。3DBエンジン×4入力値のような行列テストを自動生成する際に有効。

## モック戦略

```python
from unittest.mock import AsyncMock, patch

@patch("myapp.client.httpx.AsyncClient.get", new_callable=AsyncMock)
async def test_fetch_user(mock_get):
    mock_get.return_value.json.return_value = {"id": 1, "name": "Alice"}
    result = await fetch_user(1)
    assert result.name == "Alice"
```

外部API呼び出しは必ずモックする。モックの対象は「境界(boundary)」—
自分のコードが所有していない外部システムとのインターフェース—に限定し、
内部ロジックまでモックしない(モックしすぎるとテストが実装詳細に依存する)。

## アンチパターン

- **50件超のparametrize**: スイード速度が大きく低下する。本質的に違う
  振る舞いをテストしているなら複数のテスト関数に分割する
- **3つ以上のfixtureへの深い依存チェーン**: デバッグが困難になる。
  テストの意図が読み取りづらくなったら、fixtureの統合・簡素化を検討する
- **アサーションのないテスト**: 例外が起きないことだけを確認する「スモーク
  テスト」は、本当にそれだけで十分な場合にのみ書く

## カバレッジの運用

```toml
[tool.pytest.ini_options]
addopts = "--cov=src --cov-report=term-missing --cov-fail-under=80"
```

`--cov-fail-under`でCIゲートを設定する。100%を目指す必要はなく、
クリティカルパス(決済処理、認証等)を優先的にカバーする。
