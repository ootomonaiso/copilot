# ADR 実例集

実際のADRがどう書かれるかの完全な例。SKILL.mdのテンプレートだけでは埋め方が分かりにくい場合にここを読む。

## 例1: 技術選定のADR

```markdown
# ADR-003: 状態管理にZustandを採用する

## Status
Accepted

## Context
フロントエンドの状態管理ライブラリが未決定のまま3つのコンポーネントで
それぞれ独自のContext実装が増えており、再レンダーのパフォーマンス問題が
報告されている。チームはRedux Toolkitの経験があるが、ボイラープレートの
多さに不満がある。

## Decision
クライアント状態管理にZustandを採用する。サーバーデータはTanStack Query
に委譲し、Zustandはクライアント側の状態(UIの開閉状態、フィルタ条件等)
にのみ使う。

## Consequences
- 良い点: ボイラープレートが減り、セレクタによる再レンダー最小化が容易になる
- 悪い点: チームにZustand経験者がおらず、学習コストが発生する
- 今後: 状態が10フィールドを超えるストアが出た場合、スライスパターンへの
  分割を検討する(ADR-003で合意済みの拡張方針)

## Considered Alternatives
- **Redux Toolkit**: チームに経験者がいるが、本件の規模ではボイラープレートが
  過剰と判断し不採用
- **Context APIのみ**: 既に再レンダー問題が発生しているため不採用
- **Jotai**: atomベースの細粒度管理は魅力的だが、チームの既存メンタルモデル
  (グローバルストア)との乖離が大きいため今回は見送り
```

## 例2: 撤回(Superseded)のADR

```markdown
# ADR-001: データベースにMongoDBを採用する

## Status
Superseded by ADR-007

## Context
(省略: 当初の決定背景)

## Decision
(省略: 当初の決定内容)

## Consequences
(省略: 当初想定した影響)

## Considered Alternatives
(省略: 当初検討した代替案)
```

```markdown
# ADR-007: データベースをMongoDBからPostgreSQLに移行する

## Status
Accepted

## Context
ADR-001でMongoDBを採用したが、運用8ヶ月でリレーショナルなクエリ要件
(複数テーブルの集計)が増え、アプリケーション側でのJOIN相当処理が
複雑化し保守コストが増大した。

## Decision
PostgreSQLに移行する。既存のMongoDBコレクションはマイグレーションスクリプト
で段階的に移す。

## Consequences
- 良い点: SQLでの集計・JOINが可能になり、アプリケーション側のロジックが単純化する
- 悪い点: 移行期間中は2つのDBを並行運用する必要があり、一時的に複雑性が増す

## Considered Alternatives
- **MongoDBのまま、集計をAggregation Pipelineで頑張る**: 学習コストと可読性の
  問題から不採用
- **PostgreSQL + MongoDB併用(ポリグロット永続化)**: 運用対象DBが増えることの
  コストが、得られる柔軟性に対して大きすぎると判断し不採用
```

元のADR-001は**削除しない**。Statusだけ`Superseded by ADR-007`に変更し、履歴として残す。

## よくある失敗パターン

- **Contextを書かない**: 「なぜこの決定が必要になったか」がないと、後から読んだ人が決定の妥当性を再検証できない
- **Consequencesに良い点しか書かない**: トレードオフを隠すと、将来同じ問題で議論が繰り返される
- **Considered Alternativesを省略する**: 1年後に最も価値を持つのがこの部分であることが多い。「なぜBを選ばなかったか」の記録がないと、同じ議論が再発する
- **決定から時間が経ってから書く**: 記憶が薄れ、Contextが不正確になる。決定した**その場**で書く
