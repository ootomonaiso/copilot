# Python設計

この資料はPython実装だけを対象とする。業務要求、ユースケース、状態遷移、データ契約、API契約は `references/common/design.md` で先に確定する。HTML、CSS、JavaScriptの設計は `plain-html-css-javascript.md` を別途使用する。

## 1. 環境固定

- `pyproject.toml`、ロックファイル、CI、配備設定からPython版と依存版を確定する。
- 開発、Windowsモック、CI、Raspberry Pi実機、本番の差を環境表にする。
- 設定は起動時に一度読み、型、範囲、相互制約を検証する。
- 秘密値は環境変数または外部設定へ置き、設定例にはダミー値だけを置く。

## 2. 推奨責務

```text
app/
  config.py
  context.py
  logging_config.py
  domain/
  services/
  repositories/
  adapters/
  interfaces/
main.py
tests/
```

- domain: 業務規則と不変条件
- services: ユースケースの実行順序
- repositories: 永続化と行変換
- adapters: HTTP、通知、ファイル、デバイス
- interfaces: CLI、HTTP等の入力境界
- context/main: 依存の組立とライフサイクル

小規模処理では不要な抽象層を増やさず、変更理由が異なる責務だけを分離する。

## 3. 型とインターフェース

- 公開境界には型注釈を付ける。
- 外部I/Oは `Protocol` またはABCで契約を表し、実機とモックを差し替える。
- 辞書のキーが契約ならTypedDict、値に不変条件があるならdataclassや値オブジェクトを検討する。
- `Any`、曖昧な `dict[str, object]`、戻り値の意味を変える `None` を安易に増やさない。

## 4. 例外とログ

- 例外は入力不正、状態競合、外部依存、安全停止、内部不具合に分類する。
- 責務境界で固有例外へ変換し、`raise ... from exc` で原因を保持する。
- `except Exception` で継続しない。最上位では終了、通知、安全停止のために捕捉してよい。
- `logging.getLogger(__name__)` を使い、handler設定はエントリーポイントだけに置く。
- event名、correlation_id、operation、resultを構造化して記録する。
- 秘密値、カードID、認証ヘッダー、個人情報をログへ出さない。
- systemd配下では標準出力・標準エラーをjournalへ集約する構成を優先する。無限ループの測定値を毎回INFOで出さず、状態変化、閾値超過、通信異常、復旧を記録する。再起動回数や最後の正常取得時刻を診断可能にする。

## 5. 並行処理とライフサイクル

- import時にスレッド、DB接続、デバイス接続を開始しない。
- 共有状態はLockまたはRLockで守り、ロック範囲と取得順序を決める。
- タイマーには世代番号や状態IDを持たせ、古いタイマーを無効化する。
- 停止時にスレッド、接続、ファイル、GPIOを確実に解放する。
- 再試行は一時障害だけに限定し、回数、間隔、最終失敗を残す。

## 6. SQLite

- 接続ごとに `PRAGMA foreign_keys = ON` を設定する。
- 業務上の一意性をUNIQUE、CHECK、部分インデックスでも守る。
- transaction境界をユースケースと一致させる。
- migrationは冪等性、既存データ補正、バックアップ、ロールバックを持つ。
- SQLite本体ではなくDDL、migration、fixtureをGit管理する。

## 7. Raspberry Piアダプター

- CardReader、LockController、LockSensor等をPythonのProtocol/ABCで定義する。
- 実機とモックで引数、戻り値、例外契約を一致させる。
- GPIO番号方式、ピン、極性、通電上限、デバウンスを設定化する。
- GPIO出力は `try/finally` で安全状態へ戻す。
- `locked / unlocked / unknown` を区別し、無効状態を正常扱いしない。
- Pi判定はFactoryまたはcomposition rootへ集約する。

## 8. テスト

- pure domain、service、repository、adapter contractの順でテストする。
- `pytest` 等の採用は既存構成を優先する。
- 単一テストが消費するデータの違いを確認したいなら `parametrize` を使う。複数テストで共有する準備・後始末が必要なリソース(DB接続、一時ファイル、モックアダプター等)を提供したいなら `fixture` を使う。
- mockとreal adapterに同一の契約テストを適用する。
- 時刻、乱数、デバイス、HTTPを注入可能にする。
- 回帰テストでは戻り値だけでなくDB、副作用、例外、ログを確認する。
- Pythonテスト成功とRaspberry Pi実機成功を区別する。

## 9. Git管理

共通の `references/common/git-and-gitignore.md` を適用し、`__pycache__/`、仮想環境、coverage、実DB、ログを除外する。`pyproject.toml`、採用したロックファイル、migration、テスト、設定例は追跡する。
