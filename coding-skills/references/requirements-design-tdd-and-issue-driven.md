# TDD(テスト駆動開発)・Issue駆動開発

要件定義・設計を実装に橋渡しする際の2つの実践的な進め方。EARS記法で書いた
受け入れ基準は、この両方にそのまま使える。

## テスト駆動開発(TDD)

### Red-Green-Refactorサイクル

1. **Red**: 失敗するテストを先に書く。まだ実装がないので失敗するのが正しい
2. **Green**: テストを通す最小限の実装を書く。美しさは後回し
3. **Refactor**: テストが通った状態を保ちながら、コードを整理する

```python
# 1. Red: 先に書く(まだfizzbuzz関数は存在しない)
def test_fizzbuzz_returns_fizz_for_multiples_of_three():
    assert fizzbuzz(3) == "Fizz"

# 2. Green: 最小実装
def fizzbuzz(n: int) -> str:
    if n % 3 == 0:
        return "Fizz"
    return str(n)

# 3. Refactor: 次のテスト(15の倍数等)を追加しながら一般化していく
```

### EARS記法からテストケースへの変換

EARS文はそのままテストの入力と期待値に対応するため、要件定義フェーズの
出力を直接テストケースに変換できる。

```
WHEN 入力テキストに「返金」というキーワードが含まれる,
THE 問い合わせ分類機能 SHALL 判定結果を「超緊急」とする
```

```python
def test_classifies_as_urgent_when_refund_keyword_present():
    # WHEN 入力テキストに「返金」というキーワードが含まれる
    result = classify("返金してほしい")
    # THE 問い合わせ分類機能 SHALL 判定結果を「超緊急」とする
    assert result.priority == "超緊急"
```

異常系(`IF ... THEN ...`)のEARS文も同様にエッジケーステストへ変換する:

```
IF 入力テキストが空である,
THEN THE 問い合わせ分類機能 SHALL 「問い合わせ内容を入力してください」と返す
```

```python
def test_returns_prompt_when_input_is_empty():
    result = classify("")
    assert result.error_message == "問い合わせ内容を入力してください"
```

### TDDをいつ使うか

- ロジックが明確で、入出力の対応関係を事前に定義できる場合に最も効果的
  (パーサー、分類ロジック、計算処理、API応答の整形等)
- 見た目・UXの微調整やプロトタイピングのような「正解が事前に分からない」
  作業には不向き。まず動くものを作ってから、後でテストを追加する方が速い
- 既存コードへの変更(リファクタリング)では、変更前にまず現状の振る舞いを
  固定する「特性化テスト(characterization test)」を書いてからRefactorする

## Issue駆動開発

### 1 Issue = 1つの検証可能な変更

Issueは「やることリスト」ではなく、受け入れ基準を持つ最小単位にする。
このSkillのEARS記法・INVEST原則をそのままIssue記述に使う。

```markdown
## Issue: 問い合わせの優先度判定にVIP顧客対応を追加する

### 背景(WHY)
VIP顧客からの問い合わせが一般顧客と同じ優先度で扱われており、
対応が遅れるケースが報告されている。

### 受け入れ基準(EARS記法)
WHILE 顧客ステータスがVIPである,
THE 問い合わせ分類機能 SHALL 判定結果に「VIP対応」のタグを付与する

### スコープ
- やること: VIPステータスの顧客にタグを付与するロジックの追加
- やらないこと: VIP判定基準そのものの変更(別Issueで扱う)

### Definition of Done
- [ ] 受け入れ基準に対応するテストが書かれ、通っている
- [ ] 既存のテストが壊れていない
- [ ] コードレビューを通過した
```

### Issueの粒度(INVEST原則の適用)

- **Independent**: 他のIssueの完了を待たずに着手・完了できるか
- **Negotiable**: 実装方法に柔軟性があるか(詳細すぎる手順を書かない)
- **Valuable**: 完了すると何らかの価値(ユーザー・開発チームへの)が生まれるか
- **Estimable**: 作業量を見積もれるか(見積もれない場合は、調査Issueに分割する)
- **Small**: 1〜数日で完了する規模か(大きすぎる場合は分割する)
- **Testable**: 受け入れ基準が検証可能な形(EARS記法)で書けるか

### ブランチ・コミットとの対応

1 Issue = 1 ブランチ(または1コミット群)という対応を基本にすると、
「このコミットは何のためか」が常にIssueの受け入れ基準から説明できる。
コミットメッセージにIssue番号を含める(`fix: VIP対応タグを追加 (#42)`)。

## TDD × Issue駆動 × このSkillのSDDフローの関係

```
要件定義(EARS記法で受け入れ基準を書く)
        ↓
Issue化(1 Issue = 1つの検証可能な変更、受け入れ基準をそのまま転記)
        ↓
TDD(Red: 受け入れ基準をテストに変換 → Green: 実装 → Refactor)
        ↓
Definition of Doneの確認(受け入れ基準テストが全て通っているか)
```

EARS記法で要件を書く効果は、要件定義フェーズだけでなく、Issue化・テスト
作成まで一貫して「曖昧さを持ち込まない」ことにある。
