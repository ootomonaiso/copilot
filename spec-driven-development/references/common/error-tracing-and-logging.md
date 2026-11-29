# エラー追跡とログ

## エラー分類

- ValidationError: 利用者入力・設定値が不正
- ConflictError: 現在状態と操作が競合
- DependencyError: DB、HTTP、デバイスなど外部依存が失敗
- SafetyError: 継続すると安全性や完全性を損なう
- InternalError: 想定外のプログラム不具合

プロジェクトの既存型があればそれを優先する。同じ情報を例外文字列だけに埋め込まず、code、operation、target、retryable、causeを保持する。

## ログレベル

- `DEBUG`: 開発時の詳細。通常運用では抑制可能にする。
- `INFO`: 起動、停止、設定読込、接続確立、業務上重要な成功イベント。ループごとの正常値を無制限に出さない。
- `WARNING`: 自動回復できた異常、再試行、設定のフォールバック、閾値接近。
- `ERROR`: 要求された処理が失敗したがプロセス継続可能。
- `CRITICAL`: サービス継続不能、データ破損の危険、安全停止。

## ログイベント

文章を毎回変えるより安定event名を使う。例:

- `application.started`
- `loan.borrow.requested`
- `loan.borrow.completed`
- `device.unlock.failed`
- `database.migration.failed`
- `notification.retrying`

最低限 `timestamp`, `level`, `logger`, `event`, `correlation_id`, `operation`, `result` を持たせる。対象IDは必要最小限にし、個人情報を避ける。

## 例外処理

- 元例外を `raise ... from exc` 等で保持する。
- 再試行は一時障害だけに限定し、回数、間隔、最終失敗を記録する。
- タイムアウトを必ず設定し、無限待ちを避ける。
- finallyまたはコンテキスト管理でGPIO OFF、ファイルclose、トランザクションrollbackを保証する。
- 利用者には対処可能な短い文言、運用ログには原因と文脈を出す。

## 検証

- 正常時のログ量が持続運用可能
- 1操作を相関IDで追跡可能
- 異常の原因、対象、再試行、最終結果が分かる
- 秘密値と個人情報が出ない
- ローテーションまたはjournalで容量上限を持つ
- 二重ハンドラー、同一イベントの重複出力がない
