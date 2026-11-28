# C4モデル・シーケンス図のMermaid記法詳細

## C4モデル: 3段階の問いに答える

| レベル | 問い | 記法 |
| - | - | - |
| Context | 誰が使い、何に依存するか | `C4Context` |
| Container | 実行単位と通信方法は何か | `C4Container` |
| Component | コンテナ内の主要部品は何か | `C4Component` |

### Context図

```mermaid
C4Context
  Person(user, "利用者", "システムを使う人")
  System(app, "対象システム")
  System_Ext(payment, "外部決済API", "サードパーティ")
  Rel(user, app, "使う")
  Rel(app, payment, "決済をリクエスト")
```

### Container図

```mermaid
C4Container
  Person(user, "利用者")
  Container(web, "Webアプリ", "React", "UIを提供")
  Container(api, "APIサーバー", "Node.js", "業務ロジック")
  ContainerDb(db, "データベース", "PostgreSQL")
  Rel(user, web, "HTTPS")
  Rel(web, api, "REST API呼び出し")
  Rel(api, db, "読み書き")
```

MermaidのC4サポートは実験的扱いのため、レンダリング環境によっては
表示が崩れることがある。その場合は以下のプレーンテキスト代替記法を使う:

```
[利用者] --使う--> [対象システム] --決済リクエスト--> [外部決済API]

Container: 対象システム
  - Webアプリ (React) --HTTPS--> APIサーバー (Node.js)
  - APIサーバー --読み書き--> データベース (PostgreSQL)
```

## シーケンス図

```mermaid
sequenceDiagram
  participant U as User
  participant A as App
  participant P as PaymentAPI
  autonumber
  U->>A: 注文確定
  A->>P: 決済リクエスト
  P-->>A: 決済結果
  alt 決済成功
    A-->>U: 完了通知
  else 決済失敗
    A-->>U: エラー通知
  end
```

- `->>`: 同期的な呼び出し(実線)
- `-->>`: 応答(点線)
- `alt`/`else`/`end`: 分岐の表現
- `autonumber`: ステップ番号を自動付与(複雑なフローで追跡しやすくする)

## 使い分けの指針

- アーキテクチャ全体の構造を説明したい → C4モデル(Context/Container/Component)
- 時系列の処理フロー・複数コンポーネント間のやりとりを説明したい → シーケンス図
- 両方必要な場合、ADRにはC4のContainer図を、個別の処理フローにはシーケンス図を併記する
