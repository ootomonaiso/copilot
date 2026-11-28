# Python + プレーンHTML/CSS/JavaScript 実装手順

## 1. 適用条件

次の構成で使用する。

- Python 3.11前後の単一プロセスまたは小規模サービス
- 標準ライブラリ `http.server` または既存の軽量HTTPサーバー
- プレーンHTML、CSS、JavaScript。React等へ無断移行しない
- Server-Sent Events（SSE）でサーバー状態をpushし、操作は `fetch` のPOSTで送る
- SQLiteによるローカル永続化
- Raspberry Pi OS Bookworm + Chromiumキオスク
- Windows開発機ではカード、GPIO、施錠検知をモックする

既存プロジェクトの技術選定が異なる場合、その構成を優先し、本資料を強制しない。

## 2. 先に固定する契約

実装前に次を表にする。

1. サーバー状態: `screen` と画面固有の `data`
2. 状態遷移: 現状態、イベント、ガード条件、次状態、副作用
3. HTTP API: method、path、request、response、許可される前提状態
4. SSE: 接続直後の初期状態、更新イベント、再接続時の扱い
5. DB: テーブル、制約、移行、トランザクション境界
6. デバイス: 本番アダプターとモックが満たす同一インターフェース
7. タイマー: 無操作復帰、結果画面、自動更新、通電時間を別概念として定義

UI移行やCSS整理では、上記契約を変更対象に含めない。

## 3. 推奨ディレクトリ

```text
app/
  config.py
  context.py
  db.py
  log.py
  domain/
    models.py
    errors.py
  repository/
    members.py
    items.py
    loans.py
  services/
    auth.py
    loan.py
    member.py
    item.py
    report.py
    notify.py
  devices/
    base.py
    factory.py
    mock.py
    nfc_reader.py
    gpio_lock.py
    cam_switch.py
  web/
    terminal.py
    server.py
    templates/index.html
    static/app.js
    static/style.css
main.py
schema.sql
config.json
tests/
```

既存構成がある場合は全面移行せず、責務混在が変更を妨げる箇所だけを段階的に分離する。

## 4. Python側の実装順序

### 4.1 設定

- `config.json` または環境変数を起動時に一度読み、型・範囲・相互制約を検証する。
- 秘密値は環境変数または外部設定へ置き、ログとサンプル設定へ値を出さない。
- 設定画面から変更可能な項目と、再起動が必要な項目を分ける。
- 値の既定、単位、最小、最大、反映タイミングを仕様書へ記載する。

### 4.2 DB

- 起動時に `PRAGMA foreign_keys = ON` を設定する。
- 業務上の一意性はアプリの事前確認だけでなく、可能ならUNIQUE、CHECK、部分インデックスでも保証する。
- 日時はISO 8601で保存し、表示とCSVで変換する。
- 既存DBへの列追加は冪等な移行として実装し、バックアップとロールバックを定義する。
- 貸出登録、解錠、返却確定など複数副作用の順序を仕様化する。デバイス失敗でDBだけ進む状態を作らない。

### 4.3 ドメインとサービス

- DomainはMember、Item、Loan、状態判定、期限計算、入力規則を担当する。
- Serviceは認証、貸出、返却、延長、強制返却、管理操作などユースケースの順序を担当する。
- RepositoryはSQLと行マッピングだけを担当し、画面遷移を判断しない。
- UI文言やHTTP形式をServiceへ混ぜない。
- 他人返却、最後の管理者、最後の有効物品、貸出中物品の無効化などのガードはServiceでも再検査する。

### 4.4 デバイス

`CardReader`、`LockController`、`LockSensor`等のProtocolまたはABCを定義する。

- 実機とモックは同じ引数、戻り値、例外契約を持つ。
- GPIOはBCM/BOARD、ピン、active high/low、通電時間、デバウンスを設定にする。
- 解錠は `try/finally` で必ずOFFへ戻す。
- 解錠中の再入と最小再解錠間隔を防ぐ。
- 施錠検知は `locked / unlocked / unknown` を区別し、offをlockedと偽装しない。
- Pi自動判定はfactoryに集約し、UIやServiceに `if raspberry_pi` を散在させない。

### 4.5 依存組み立て

`context.py` またはmainでConfig、DB、Repository、Service、Device、Terminalを組み立てる。ライブラリモジュール内で接続やスレッドを暗黙起動しない。

## 5. 状態機械 `terminal.py`

サーバー側を唯一の画面遷移決定者にする。

- 状態を `{screen: str, data: dict}` として返す。
- カード入力と画面操作の両方を同じロック下で処理する。
- 各actionは許可状態を検査する。不正状態からの呼出しはConflictErrorとWARNINGログにする。
- 状態変更後だけSSEへpushする。
- 業務処理中に次画面を先に表示しない。
- 一時状態と選択中のmember/item/loanを明示的に保持し、画面キャンセル時に消去する。
- タイマー発火時は生成番号または状態IDを確認し、古いタイマーが新画面を戻さないようにする。

## 6. HTTPサーバー

最低限の契約例:

```text
GET  /              index.html
GET  /events        SSE
GET  /api/state     現在状態
GET  /api/meta      テーマ、モック判定、静的メタ情報
POST /api/action    JSON操作
```

- `ThreadingHTTPServer` 使用時はDBとTerminal状態をRLock等で保護する。
- JSON bodyのサイズ上限、Content-Type、UTF-8、必須キー、型を検証する。
- `/api/action` は未知actionを400、状態競合を409、入力不正を422相当、内部失敗を500相当として区別する。
- 例外本文やトレースをブラウザーへ返さない。相関IDを返し、詳細はサーバーログへ残す。
- localhost運用なら `127.0.0.1` にbindし、外部公開要件がない状態で `0.0.0.0` にしない。
- SSEは `Content-Type: text/event-stream`、`Cache-Control: no-cache` を使い、接続切断を通常事象として扱う。
- SSEの無制限キューを避け、最新状態を優先する。再接続後は必ず現在状態を送る。

## 7. HTML

- `index.html` はアプリのルート、読み込み順、aria-live領域、noscript表示だけを持つ。
- インラインonclickを使わず、JavaScriptのイベント委譲で処理する。
- ボタンは必ず `button`、入力は `label` と関連付ける。
- 外部CDN、外部フォント、外部画像へ依存せず、完全オフラインで表示する。
- ブラウザーの戻る操作で業務状態を変えない。単一ページとして描画する。

## 8. CSS

- 色、余白、角丸、文字サイズ、タッチ高さをCSSカスタムプロパティへ集約する。
- ダーク/ライトはトークン差し替えで実現し、画面別に色を直書きしない。
- 800x480と1024x600を最低対象とし、操作画面は原則縦スクロールなし、管理画面は本文スクロール可とする。
- 主要タッチターゲット64px以上、行内操作48px以上を目安にする。
- `100dvh` を使い、Chromiumバー変動を考慮する。
- SSE再描画でアニメーションが再起動しないよう、永続アニメーションを抑制する。
- 状態色だけに依存せず、文字ラベルと形でも空き、貸出中、延滞、エラーを区別する。
- 長い氏名、物品名、エラー文、一覧件数増加での折返し・省略・内部スクロールを確認する。

## 9. JavaScript

- `app.js` は状態受信、レンダリング、操作送信、入力検証に限定する。
- 業務ルール、権限判定、返却対象判断をクライアントだけに置かない。
- 画面は `renderers[screen](data)` のように分岐を集約し、巨大なif/else連鎖を避ける。
- DOM文字列には `textContent` を使い、ユーザー値を `innerHTML` へ連結しない。
- action送信中は二重送信を防ぎ、応答またはタイムアウト後に解除する。
- `fetch` にAbortControllerとタイムアウトを設け、HTTPエラーとネットワークエラーを分ける。
- EventSourceのonerrorは再接続中を表示し、毎回エラートーストを増殖させない。
- SSEで同じ状態を受けてもフォーカス中の入力を不用意に再生成しない。管理フォームはサーバー更新と編集中状態を分離する。
- `console.log` を本番ログにしない。利用者向けメッセージとサーバー相関IDを表示する。

## 10. ログ設計

Pythonでは `logging.getLogger(__name__)` を用い、エントリーポイントでのみhandlerを設定する。

推奨イベント:

```text
application.started
http.action.received
terminal.transition.completed
auth.card.rejected
loan.borrow.completed
loan.return.completed
device.unlock.started
device.unlock.failed
device.lock_state.changed
notification.send.failed
```

- 1回のカードタッチまたは管理操作に `correlation_id` を付ける。
- IDm、Webhook URL、氏名、社員番号は要件がなければ出さない。必要なIDはマスキングまたは内部IDにする。
- 監査ログと運用ログを分ける場合、propagateによる二重出力を防ぐ。
- ファイルログはRotatingFileHandler等で上限と保持世代を定義する。systemd運用ではstdout/stderr→journalを優先できる。
- ポーリング成功やSSE heartbeatをINFOで連打しない。

## 11. テスト順序

### Python単体

- 認証、貸出、返却、延滞、設定検証
- DB制約による競合防止
- 最後の管理者・最後の有効物品ガード
- 解錠失敗時に記録が不整合にならないこと
- mockとreal adapterの契約テスト
- ログへ秘密情報が出ないこと

### 状態機械

HTTPを介さずTerminalへカード・actionを入力し、画面遷移、選択状態の破棄、古いタイマー無効化を確認する。

### HTTP/SSE

- 不正JSON、body過大、未知action、状態競合
- SSE初期状態、状態更新、切断、再接続
- 同時actionとDB直列化

### ブラウザー

- 800x480 / 1024x600、dark / light
- タッチ、長押し、連打、戻る、更新、オフライン
- 長文、0件、1件、複数件、大量件数
- SSE切断中表示と復旧
- Chromiumキオスクでのフォーカス、スクロール、ソフトキーボード

### 実機

RC-S380のIDm読取、GPIO17の極性と通電時間、GPIO27の施錠検知、例外時OFF、systemd、Chromium自動起動、NTP/RTC、権限、udevを個別に記録する。

## 12. 完了条件

- 変更要求が要求IDと受け入れ条件へ結び付く
- UIフロー、API、DB、設定の非変更条件を守った
- Python構文、単体、状態機械、ブラウザーまたは阻害理由を記録した
- ログから失敗箇所と相関操作を追跡できる
- 文書のAPI、状態、設定、テスト記述を実装と同期した
- 実機未試験を明示した
