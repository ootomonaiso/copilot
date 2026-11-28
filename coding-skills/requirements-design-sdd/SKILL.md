---
name: requirements-design-sdd
description: >-
  要件定義・軽量設計ドキュメント作成のためのSkill。EARS記法による曖昧さのない受け入れ基準の記述、ADR(Architecture Decision Record)によるアーキテクチャ決定の記録、C4モデル/シーケンス図によるシステム構造の可視化、REST/GraphQL API設計規約、ドメインモデリング(境界づけられたコンテキスト・ユビキタス言語)を扱う。
  「要件を整理して」「要件定義を手伝って」「設計書を書いて」「ADRを作って」「このAPIの設計をレビューして」「仕様をまとめて」のような依頼、またはコーディング作業の前に仕様・設計が固まっていない場合は、明示的に頼まれていなくても必ず使うこと。他のコーディングSkill(python-coding-standards等)を使う前段として、要件が曖昧なまま実装に進もうとしている場面でも積極的に使う。
license: Unlicensed
---

# 要件定義・設計 Skill

要件定義・軽量設計ドキュメント作成を、曖昧さを残さない形で行う。実装(コーディング)の前段として使う。

## Core Principles

1. **曖昧な自然文より構造化された構文を使う**: 「適切に対応する」のような表現を許さず、EARS記法で受け入れ基準を書く。
2. **決定は記録し、記録は変更しない**: アーキテクチャ決定はADRとして残し、一度Acceptedにしたら書き換えず、撤回時は新しいADRでsupersedeする。
3. **ドキュメントは「最小で十分」**: 重厚な設計書より、C4モデル・シーケンス図・ADRなど軽量な形式を優先する。
4. **一貫した語彙を強制する**: ドメイン用語の表記ゆれ(「顧客」と「ユーザー」が同じものを指すなど)を要件定義の時点で排除する。
5. **要件が曖昧なまま実装に進まない**: コーディングSkillを使う前に、このSkillで要件・受け入れ基準を確定させる。

## 1) 要件を整理する前に確認すること

ユーザーの依頼を受けたら、まず以下を確認する(すでに情報があれば省略):

- **対象(WHO)**: 誰のための機能か
- **目的(WHY)**: なぜ必要か、解決したい問題は何か
- **スコープ**: このタスクが「やること」「やらないこと」
- **既存の制約**: 既存システム・API・用語との整合性

## 2) 受け入れ基準をEARS記法で書く

曖昧さの残る自然文ではなく、以下5パターン+複合パターンのいずれかで受け入れ基準を記述する。

| パターン | 構文 | 用途 |
| - | - | - |
| Ubiquitous(常時要件) | `THE <system> SHALL <response>` | 常に真であるべき性質 |
| Event-driven(イベント駆動) | `WHEN <trigger>, THE <system> SHALL <response>` | 何かが起きたときの反応 |
| State-driven(状態駆動) | `WHILE <precondition>, THE <system> SHALL <response>` | 状態が続いている間の挙動 |
| Optional feature(オプション機能) | `WHERE <feature is included>, THE <system> SHALL <response>` | 条件付きで存在する機能 |
| Unwanted behaviour(異常系) | `IF <trigger>, THEN THE <system> SHALL <response>` | エッジケース・異常入力への対応 |
| 複合要件 | `WHILE <precondition>, WHEN <trigger>, THE <system> SHALL <response>` | 状態+イベントの組み合わせ |

例:
```
WHEN 入力テキストに「返金」というキーワードが含まれる,
THE 問い合わせ分類機能 SHALL 判定結果を「超緊急」とする

IF 入力テキストが空である,
THEN THE 問い合わせ分類機能 SHALL 「問い合わせ内容を入力してください」と返す
```

ユーザーストーリー形式を使う場合は **INVEST** 原則(Independent/Negotiable/Valuable/Estimable/Small/Testable)でチェックし、受け入れ基準はGiven/When/Then(BDD形式)で3〜7件/ストーリーを目安に書く。Definition of Ready(着手可否: エッジケース文書化済み等)とDefinition of Done(完了基準: happy pathのみで完了扱いにしない)をチームの合意事項として明示する。

## 3) 軽量設計ドキュメントを書く

### ADR(Architecture Decision Record)

Michael Nygard形式を使う。決定した**その場で**書く。

```markdown
# ADR-001: 認証方式にJWTを採用する

## Status
Accepted

## Context
{{この決定が必要になった背景・制約}}

## Decision
{{何を決定したか}}

## Consequences
{{この決定によって生じる利点・欠点・今後の制約}}

## Considered Alternatives
{{検討したが採用しなかった選択肢と、不採用の理由}}
```

却下した代替案も必ず記録する(後から見たとき最も価値がある部分になることが多い)。`docs/adr/0001-xxx.md`のように連番でコードと一体管理する。撤回する場合は新しいADRを作り、元のADRのStatusを`Superseded by ADR-00X`に変更する(削除しない)。

### C4モデル(構造の可視化)

「Context(誰が使うか・何に依存するか)→ Container(実行単位と通信方法)→ Component(コンテナ内の主要部品)」の3段階で設計を言語化する。Mermaidで記述できる場合は使い、使えない環境ではインデント付きのプレーンテキストで代替する。

```mermaid
C4Context
  Person(user, "利用者")
  System(app, "対象システム")
  System_Ext(payment, "外部決済API")
  Rel(user, app, "使う")
  Rel(app, payment, "決済をリクエスト")
```

シーケンス図も同様にMermaidの`sequenceDiagram`で表現する:
```mermaid
sequenceDiagram
  participant U as User
  participant A as App
  participant P as PaymentAPI
  U->>A: 注文確定
  A->>P: 決済リクエスト
  P-->>A: 決済結果
  A-->>U: 完了通知
```

### ドメインモデリング(実践的DDD)

境界づけられたコンテキストを明示し、コンテキストごとに**グロッサリー**(採用語彙と、意図的に使わない同義語)を1つリポジトリ内に置く。

```markdown
## 用語集(注文コンテキスト)
- **注文(Order)**: 顧客が確定した購買意思。「カート」は未確定の状態を指し、注文ではない。
- **顧客(Customer)**: 「ユーザー」という語は使わない。認証の文脈でのみ"User"を使う。
```

AIコーディングエージェントと作業する場合、このグロッサリーを常駐コンテキストとして読ませることで、用語の取り違えによる誤実装を防ぐ。

## 4) API設計規約(該当する場合のみ)

**REST**: リソースは複数形名詞(`/users`, `/orders`)。動詞はHTTPメソッドに委譲し、URLに動詞を含めない(`/getUsers`は誤り)。JSONフィールド名はsnake_caseで統一(`customer_id`)。バージョニングはURLパス方式(`/v1/orders`)を既定とし、後方互換な追加的変更を優先してメジャーバージョンアップは最小限にする。

**GraphQL**: 型はPascalCase、フィールドはcamelCase、リストは複数形。ドメイン用語をそのままスキーマに反映する。バージョンレスを基本とし、`@deprecated`でフィールド単位の段階的廃止を行う。

## 5) 実装への橋渡し: TDD・Issue駆動開発

要件定義が終わったら、EARS記法の受け入れ基準をそのまま次の2つの実践に変換する。詳細は[`references/tdd-and-issue-driven.md`](references/tdd-and-issue-driven.md)。

- **Issue駆動**: 1 Issue = 1つの検証可能な変更とし、Issueの受け入れ基準にEARS文をそのまま転記する。INVEST原則(Independent/Negotiable/Valuable/Estimable/Small/Testable)でIssueの粒度を検証する
- **TDD(Red-Green-Refactor)**: EARS文をテストケースに変換してから(Red)実装し(Green)、テストを保ったままリファクタリングする(Refactor)。既存コードの変更では、まず現状の振る舞いを固定する特性化テストを書く

```
要件定義(EARS記法) → Issue化(受け入れ基準を転記) → TDD(Red→Green→Refactor) → Definition of Done確認
```

ロジックが明確な処理(パーサー・分類・計算・API応答整形)はTDDと相性が良い。見た目・UXの微調整のように正解が事前に分からない作業にはTDDを強制しない。

## 6) 最終セルフチェック

- [ ] 受け入れ基準はすべてEARS記法(またはGiven/When/Then)で書かれているか、曖昧な自然文が残っていないか
- [ ] スコープ(やること/やらないこと)が明示されているか
- [ ] アーキテクチャ上の重要な決定はADRとして記録したか、却下した代替案も書いたか
- [ ] ドメイン用語の表記ゆれがないか、グロッサリーと一致しているか
- [ ] このまま実装(コーディングSkill)に渡して、曖昧さで手が止まらない状態になっているか
- [ ] 受け入れ基準をそのままテストケース・Issue記述に転用できる形(EARS記法)になっているか

## 参考資料・テンプレート

- [`references/adr-examples.md`](references/adr-examples.md) — ADRの完全な実例(技術選定・撤回/Superseded)
- [`references/c4-and-sequence-diagrams.md`](references/c4-and-sequence-diagrams.md) — C4モデル/シーケンス図のMermaid記法詳細
- [`assets/templates/requirements-template.md`](assets/templates/requirements-template.md) — EARS記法の要件定義テンプレート
- [`assets/templates/adr-template.md`](assets/templates/adr-template.md) — ADRテンプレート
- [`assets/templates/glossary-template.md`](assets/templates/glossary-template.md) — ドメイン用語集テンプレート

## 参考: Spec-Driven Development の実践ツール

GitHub Spec Kit(`/specify`→`/plan`→`/tasks`→`/implement`)、AWS Kiro(`requirements.md`→`design.md`→`tasks.md`、EARS記法採用)、OpenSpec(`Explore→Propose→Review→Apply→Archive`の軽量フロー)などが2026年時点の代表的な実践ツール。このSkillはこれらの考え方をツール非依存で適用する。
