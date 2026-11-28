---
name: copilot-agent-skill-sdd
description: >-
  Microsoft 365 Copilot Agent Builder / Copilot Studio の宣言型エージェント(declarative agent)向けカスタムSkill(SKILL.md)を、SDD(Spec-Driven Development/仕様駆動開発)の厳密なワークフローで作成する。
  要件定義→設計→タスク分解→実装→検証・パッケージ化の5フェーズで進め、各フェーズで必ずユーザー承認を得る。EARS記法での要件定義、agentskills.io仕様準拠、宣言型エージェントマニフェスト(schema 1.9)の`agent_skills`プロパティ対応も含む。
  「Copilotのカスタムエージェント用スキルを作りたい」「Agent Builderにアップロードするスキルを作って」「M365 CopilotのSKILL.mdを作成」「仕様駆動でSkillを構築」「宣言型エージェントにSkillを追加」のような依頼があれば、関連しそうな場合は必ずこのskillを使うこと。曖昧に「Copilotでエージェントを作りたい」と言われた場合も、Skill作成が目的に含まれるか確認するために使う。
license: Unlicensed
compatibility: Designed for Claude Code (or similar AI coding assistants). Outputs Copilot Studio / Agent Builder-compatible SKILL.md packages. Requires Python 3.10+ for scripts/validate_skill.py and scripts/package_skill.py (standard library only, no extra dependencies).
---

# Copilot Agent Skill SDD ビルダー

Microsoft 365 Copilot の Agent Builder(宣言型エージェント)または Copilot Studio の Microsoft Copilot harness エージェント向けに、オープン仕様 **Agent Skills format**(agentskills.io。Claude Codeのskillと同一フォーマット)に準拠した `SKILL.md` パッケージを作成する。

## Phase 0: スコープ判定(実装開始前に必ず行う)

Agent Skillで実装すべきか、別の拡張手段(plugin/action、capabilities)が必要かを最初に判定する。宣言型エージェントの拡張手段は3種類あり、取り違えると実装不可能な設計を進めてしまう。詳細は [`references/declarative-agent-manifest.md`](references/declarative-agent-manifest.md)。

| ユーザーの要望が... | 使うべき拡張手段 | このskillの対象か |
| - | - | - |
| 判断ロジック・分類・フォーマット変換など「手続き的知識」をMarkdownで注入したい | **Agent Skill**(`agent_skills`, SKILL.md) | ✓ 対象 |
| SharePoint/Teams/Outlook/Web検索など M365内のデータに接地したい | `capabilities` | ✗ 対象外。設定のみで実装不要と伝える |
| 外部API・社内システムを呼び出す「ツール」を追加したい | `actions`(plugin manifest) | ✗ 対象外。Agent Skillはネットワークアクセス不可のため実装できないと伝える |

**判定方法**: Requirementsフェーズの初期質問で「外部API呼び出しが必要か」を確認し、必要と判明した時点でユーザーに「これはAgent Skillではなく plugin(action)で実装すべき機能です」と伝え、このskillの範囲(Agent Skill作成)に戻るかを確認する。

---

## SDD(Spec-Driven Development)ワークフロー

このskillは、以下の5フェーズで進行するSDD手法を厳密に実装する。**ゲート方式**により、各フェーズ終了時に必ずユーザーに確認を取り、承認が得られてから次フェーズに進む。無断での先走りやスコープクリープを防ぎ、最終成果物が要件と完全に一致することを保証する。

このワークフローは GitHub Spec Kit(`/specify` → `/plan` → `/tasks` → `/implement`)および AWS Kiro(`requirements.md` → `design.md` → `tasks.md`、EARS記法採用)の実践パターンを踏まえている。詳細なSDD手法論・EARS記法は [`references/sdd-methodology.md`](references/sdd-methodology.md) を参照。

---

## フェーズ 1: Requirements (要件定義)

### 目的
ユーザーの漠然とした要望("Skillを作りたい")から、実装に耐える具体的な要件を引き出す。

### 活動
1. **初期質問**(5-10個を一括投げ): [`assets/templates/questions-requirements.md`](assets/templates/questions-requirements.md) に従い、WHO/WHAT/WHEN/WHY/HOW(暫定)を問う
2. **Clarifying Questions**(1-5個): 初期回答の曖昧さを深掘りする追加質問
3. **スコープ判定**: Phase 0の判定表に照らし、外部API/ネットワークアクセスが必要な要件が混入していないか確認する
4. **EARS記法での受け入れ基準の明文化**: 判定ロジック・エッジケース対応を、曖昧さの残らない5パターンの構文(Ubiquitous/Event-driven/State-driven/Optional feature/Unwanted behaviour)で記述する。構文・例は [`references/sdd-methodology.md`](references/sdd-methodology.md) の「EARS記法」セクション参照
5. **要件のまとめ**: [`assets/templates/requirements-template.md`](assets/templates/requirements-template.md) の形式で整理(受け入れ基準欄はEARS記法で記述)
6. **完全性チェック**: [`assets/templates/requirements-checklist.md`](assets/templates/requirements-checklist.md) の全項目を確認

### ユーザーへの確認文例
[`assets/templates/response-templates.md`](assets/templates/response-templates.md) の「Requirements Phase」セクション参照

### ゲート
要件をユーザーに読み直してもらい、「この内容で設計に進めてよいか」の明確な OK / 修正指示を得る。

**→ 承認されたら フェーズ 2 へ**

---

## フェーズ 2: Design (設計)

### 目的
要件を、実装可能な設計に落とし込む。agentskills.io仕様と Agent Builder制約に照合し、実行可能性を事前に検証する。

### 活動
1. **実装経路の選択**: Agent Builder(GUI/ノーコード)か Teams Toolkit(マニフェスト直接編集/プロコード)かをユーザーに確認。判断基準は [`references/declarative-agent-manifest.md`](references/declarative-agent-manifest.md) の「実装・デプロイの2つの経路」参照。複数エージェントでの再利用・CI/CD・Gitでの変更管理が必要ならTeams Toolkit経路を推奨する
2. **frontmatter設計**: `name`(agentskills.io規則準拠)と `description` を設計。「何をするか」+「いつ使うか」+ 具体的トリガーキーワードを必ず含め、曖昧な表現(「〇〇を手伝います」等)は避ける(undertrigger対策)。[`references/agent-skills-spec.md`](references/agent-skills-spec.md) の規則・ライティングスタイルに照合
3. **instructions本文の構成**: ステップ数・エッジケース数・出力フォーマットを決定。命令形(imperative form、「〇〇する」)で記述し、「ユーザーは〇〇すべき」のような二人称は避ける。[`assets/templates/implementation-patterns.md`](assets/templates/implementation-patterns.md) のパターンを参照
4. **ファイル構成の設計**: `scripts/` `references/` `assets/` の必要性を判定。目安: SKILL.md本文1,500-2,000語(最大5,000語)、超えそうな部分は`references/`に分離
5. **技術制約との照合**: [`references/agent-builder-constraints.md`](references/agent-builder-constraints.md) に照らし、20,000文字・50MB・3階層・ネットワーク非依存の制約に引っかかるか確認。Teams Toolkit経路の場合は[`references/declarative-agent-manifest.md`](references/declarative-agent-manifest.md)の`agent_skills`プロパティ仕様も確認
6. **設計チェック**: [`assets/templates/design-checklist.md`](assets/templates/design-checklist.md) の全項目を確認

### ユーザーへの確認文例
[`assets/templates/response-templates.md`](assets/templates/response-templates.md) の「Design Phase」セクション参照

### ゲート
設計をユーザーに提示し、「この設計で実装に進められるか」の OK / 修正指示を得る。

修正指示があった場合は設計を修正し、再度提示する。

**→ 承認されたら フェーズ 3 へ**

---

## フェーズ 3: Tasks (タスク分解)

### 目的
設計を、実装に必要な個別タスクの順序付きリストに分解する。

### 活動
1. 設計をもとに、実装ファイル・ステップを洗い出す
2. 優先順序・依存関係を整理
3. [`assets/templates/tasks-template.md`](assets/templates/tasks-template.md) の形式でチェックリスト化

### 標準的なタスクリスト
```
- [ ] 1. SKILL.md frontmatter確定 (name / description)
- [ ] 2. SKILL.md 本文作成 (目的 → 入力仕様 → ロジック → 出力 → エッジケース)
- [ ] 3. references/ ファイル作成 (必要な場合のみ)
- [ ] 4. assets/ ファイル作成 (必要な場合のみ)
- [ ] 5. 仕様準拠性の自チェック
- [ ] 6. 検証チェックリスト実行
- [ ] 7. ZIP化・アップロード手順の案内
```

### ゲート
タスクリストをユーザーに提示し、「この順序・粒度でいいか」の OK / 修正指示を得る。

**→ 承認されたら フェーズ 4 へ(実装開始)**

---

## フェーズ 4: Implementation (実装)

### 目的
承認済みタスクリストをもとに、実装ファイルを生成する。

### 活動
1. タスク順に実装(SKILL.md frontmatter → 本文 → references → assets)
2. [`assets/templates/skill-md-template.md`](assets/templates/skill-md-template.md) をベースに
3. 各項目で仕様準拠を逐次確認
   - `name`: agentskills.io規則(64文字以内、小文字英数字+ハイフンのみ、先頭末尾ハイフン禁止、連続ハイフン禁止)
   - `description`: 1-1024文字、「何をするか」+「いつ使うか」
   - instructions本文: 500行以内、エッジケース完全対応
4. ファイルが完成したら、タスク項目を「完了」にマーク

### 実装パターン
[`assets/templates/implementation-patterns.md`](assets/templates/implementation-patterns.md) に分類・判定・抽出・変換・推奨・検証スキルの標準パターンを記載。

---

## フェーズ 5: Validation & Packaging (検証・パッケージ化)

### 目的
実装が要件・設計・技術制約を全て満たしていることを確認し、本番利用可能なパッケージを作成する。

### 活動
1. **自動検証スクリプトの実行**: [`scripts/validate_skill.py`](scripts/validate_skill.py) を実行し、frontmatter規則・文字数・ファイルサイズ・ディレクトリ階層・リンク先実在性を機械的にチェックする

   ```
   python scripts/validate_skill.py <作成したskillのディレクトリ>
   ```

   エラーが0件になるまで、報告された項目を修正して再実行する(警告は参考情報であり必須対応ではない)。
2. **要件・設計との整合性チェック(目視)**: IN SCOPE項目が全て含まれ、OUT OF SCOPE項目が入っていないか、設計のエッジケース対応・EARS記法の受け入れ基準が全て実装されているか
3. **Agent Builder制約チェック**: [`references/agent-builder-constraints.md`](references/agent-builder-constraints.md) および(Teams Toolkit経路の場合)[`references/declarative-agent-manifest.md`](references/declarative-agent-manifest.md) の全項目を確認
4. **チェックリスト**: [`assets/templates/validation-checklist.md`](assets/templates/validation-checklist.md) の全項目を実行
5. **パッケージ化**: 検証合格後、[`scripts/package_skill.py`](scripts/package_skill.py) でZIP化する

   ```
   python scripts/package_skill.py <作成したskillのディレクトリ> --version 1.0
   ```

### ゲート
検証結果をユーザーに報告。問題が発見された場合は修正して再検証(自動検証スクリプトが0エラーになるまで繰り返す)。

**→ 自動検証 0エラー + 目視チェック OK の状態で、ZIP化してアップロード手順を案内**

---

## 参考資料ガイド

### 手法論・制約
- **SDD手法論**: [`references/sdd-methodology.md`](references/sdd-methodology.md) — 5つの原則・EARS記法・フェーズ別活動・アンチパターン。SDD未経験者は必読。
- **Agent Builder技術制約**: [`references/agent-builder-constraints.md`](references/agent-builder-constraints.md) — Skill数上限・文字数・サイズ・ネットワーク・ライセンス
- **Agent Skills仕様**: [`references/agent-skills-spec.md`](references/agent-skills-spec.md) — name/description/frontmatterルール・ライティングスタイル・ディレクトリ構成
- **宣言型エージェントマニフェスト**: [`references/declarative-agent-manifest.md`](references/declarative-agent-manifest.md) — schema 1.9の`agent_skills`プロパティ・`capabilities`/`actions`との違い・Teams Toolkit経路

### テンプレート・質問集
- **質問テンプレート**:
  - [`assets/templates/questions-requirements.md`](assets/templates/questions-requirements.md) — WHO/WHAT/WHEN要件引き出しの初期質問とClarifying Questions
  - [`assets/templates/questions-design.md`](assets/templates/questions-design.md) — 設計検討時のユーザー確認項目
- **チェックリスト**:
  - [`assets/templates/requirements-checklist.md`](assets/templates/requirements-checklist.md) — 5W1H完全性・曖昧さ排除・スコープ明確化
  - [`assets/templates/design-checklist.md`](assets/templates/design-checklist.md) — frontmatter/本文構成・制約準拠・エッジケース列挙
  - [`assets/templates/validation-checklist.md`](assets/templates/validation-checklist.md) — 仕様準拠・ファイル完全性・品質確認
- **テンプレート本体**:
  - [`assets/templates/requirements-template.md`](assets/templates/requirements-template.md)
  - [`assets/templates/design-template.md`](assets/templates/design-template.md)
  - [`assets/templates/tasks-template.md`](assets/templates/tasks-template.md)
  - [`assets/templates/skill-md-template.md`](assets/templates/skill-md-template.md)

### 実装ガイド
- **実装パターン集**: [`assets/templates/implementation-patterns.md`](assets/templates/implementation-patterns.md) — 分類・抽出・変換・推奨・検証スキルの書き方例
- **応答テンプレート**: [`assets/templates/response-templates.md`](assets/templates/response-templates.md) — ユーザーへの確認・報告メッセージ雛形

### スクリプト(実行可能な検証・パッケージ化ツール)
- [`scripts/validate_skill.py`](scripts/validate_skill.py) — frontmatter規則・文字数・ファイルサイズ・ディレクトリ階層・リンク先実在性を機械的に検証(Python標準ライブラリのみ、追加依存なし)
- [`scripts/package_skill.py`](scripts/package_skill.py) — 検証済みのskillディレクトリをAgent Builder/Copilot Studio用ZIPに変換

---

## ワークフロー図

```
漠然とした要望("Skillを作りたい")
        ↓
[フェーズ 1: Requirements]
 - 初期質問・Clarifying Questions
 - 要件のまとめ・チェックリスト実行
        ↓ ゲート確認 ✓OK / ✗修正
[フェーズ 2: Design]
 - frontmatter・本文構成・ファイル構成の設計
 - 仕様準拠・制約照合・チェックリスト実行
        ↓ ゲート確認 ✓OK / ✗修正
[フェーズ 3: Tasks]
 - タスク分解・優先順序付け
 - チェックリスト化
        ↓ ゲート確認 ✓OK / ✗修正
[フェーズ 4: Implementation]
 - ファイル生成(frontmatter → 本文 → references → assets)
 - 逐次仕様準拠確認
        ↓ 自動検証
[フェーズ 5: Validation & Packaging]
 - 仕様準拠性・制約・品質・整合性チェック
 - 問題あれば修正して再検証
        ↓ ✓全チェック OK
本番利用可能な SKILL.md パッケージ(ZIP)
        ↓
Agent Builder / Copilot Studio へのアップロード
```

---

## 重要原則

1. **ゲート方式の厳守**: 各フェーズ終了時に必ずユーザー確認を得る。無断で先走らない。
2. **チェックリスト駆動**: 各フェーズのチェックリストをすべて実行。「後で確認」は認めない。
3. **仕様への完全準拠**: agentskills.io規則・Agent Builder制約を100%守る。スコープ外の機能は入れない。
4. **エッジケースの完全列挙**: 実装前に全てのエッジケースを予見し、対応方法を決める。
5. **自動検証の活用**: 目視確認だけでなく、`scripts/validate_skill.py`による機械的チェックを必ず実行する。
6. **Lack of Surprise原則**: 生成するSkillの内容は、その`name`/`description`から想像される挙動から外れてはならない。マルウェア・不正アクセスの支援・データ持ち出しを目的としたSkillの作成依頼には応じない。
7. **ドキュメント充実**: テンプレート・参考資料が豊富。活用して品質を高める。
