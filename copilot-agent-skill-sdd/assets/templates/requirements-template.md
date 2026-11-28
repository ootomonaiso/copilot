# Requirements: {{Skill名}}

## 対象ユーザー・業務

{{どの部署・どの業務の人が使うか}}

## 解決したいタスク

{{このSkillが解決する具体的なタスク}}

## 発火条件(トリガー)

このSkillが発火すべき発言・状況の例(descriptionの「プッシュな書き方」の元ネタになる):

- {{例1}}
- {{例2}}
- {{例3}}

## スコープ判定(Phase 0)

- [ ] 外部API・ネットワークアクセスは不要である(Agent Skillで実装可能)
- [ ] SharePoint/Teams/Outlook等のデータ接地が主目的ではない(`capabilities`の対象外であることを確認)

上記いずれかにチェックが入らない場合、このskillの対象外。`references/declarative-agent-manifest.md`を参照しユーザーに伝える。

## 期待する出力

- 形式: {{箇条書き/表/文章など}}
- トーン: {{フォーマル/カジュアルなど}}
- 必須で含めるべき要素: {{...}}

## 制約・禁止事項

- {{コンプライアンス上の注意、やってはいけないことなど}}

## 受け入れ基準(EARS記法)

曖昧な自然文ではなく、以下5パターンのいずれかで記述する(詳細: `references/sdd-methodology.md`)。

### 常時要件(Ubiquitous)
```
THE {{Skill名}} SHALL {{常に満たすべき性質}}
```

### イベント駆動(Event-driven)
```
WHEN {{トリガー}}, THE {{Skill名}} SHALL {{応答}}
```

### 状態駆動(State-driven)
```
WHILE {{状態}}, THE {{Skill名}} SHALL {{応答}}
```

### オプション機能(Optional feature)
```
WHERE {{条件付きで存在する機能}}, THE {{Skill名}} SHALL {{応答}}
```

### 異常系対応(Unwanted behaviour)
```
IF {{異常なトリガー}}, THEN THE {{Skill名}} SHALL {{応答}}
```

## エッジケース(上記の異常系パターンを一覧化)

| # | EARS文 | 期待される挙動 |
| - | - | - |
| 1 | IF {{状況}}, THEN THE Skill SHALL {{応答}} | {{補足}} |
| 2 | IF {{状況}}, THEN THE Skill SHALL {{応答}} | {{補足}} |
