# 宣言型エージェント マニフェスト仕様(schema 1.9)と Skill の関係

Agent Builder(GUI/ノーコード)でSkillを追加する方法とは別に、**Teams Toolkit(プロコード)**を使って宣言型エージェントのマニフェストファイル(`manifest.json`)に直接 `agent_skills` プロパティとしてSkillを組み込む方法がある。CI/CD・バージョン管理・複数エージェントへの一括配布をしたい場合はこちらを使う。

## `agent_skills` プロパティ(schema 1.9で追加)

2026年のschema 1.9で、宣言型エージェントマニフェストのトップレベルに `agent_skills` プロパティが追加された。これは [Agent Skills オープン仕様](agent-skills-spec.md) に準拠したスキルディレクトリをマニフェストから直接参照する仕組み。

### フィールド定義

| プロパティ | 型 | 説明 |
| - | - | - |
| `agent_skills` | Array of Agent skill object | 任意。`SKILL.md`を含むスキルディレクトリを参照するオブジェクトの配列。**最大8個まで**(Agent Builder GUIの上限と同じ)。 |

### Agent skill object

| プロパティ | 型 | 説明 |
| - | - | - |
| `folder` | String | 必須。マニフェストファイルからスキルの`SKILL.md`を含むディレクトリへの相対パス。アプリパッケージ内の有効なディレクトリを指す必要があり、`../`でパッケージ外に出ることは禁止。パス区切りは`/`。1文字以上の非空白文字を含む必要がある。 |

### JSON例

```json
{
  "agent_skills": [
    {
      "folder": "./skills/repair-lookup"
    },
    {
      "folder": "./skills/ticket-analysis"
    }
  ]
}
```

### マニフェスト全体での位置づけ

```json
{
  "$schema": "https://developer.microsoft.com/json-schemas/copilot/declarative-agent/v1.9/schema.json",
  "version": "v1.9",
  "name": "Repairs agent",
  "description": "このエージェントはチケットと修理対応を支援します",
  "instructions": "ServiceNowとJiraのチケット/インスタンスを確認し、未対応項目を整理する手助けをしてください",
  "capabilities": [
    { "name": "WebSearch" }
  ],
  "actions": [
    { "id": "repairsPlugin", "file": "repairs-hub-api-plugin.json" }
  ],
  "agent_skills": [
    { "folder": "./skills/repair-lookup" },
    { "folder": "./skills/ticket-analysis" }
  ]
}
```

## `capabilities` / `actions` / `agent_skills` の違い

宣言型エージェントの拡張手段は3種類あり、目的によって使い分ける。設計フェーズでどれを使うべきかを判断すること。

| 拡張手段 | 目的 | 典型例 | SDD skillの対象か |
| - | - | - | - |
| `capabilities` | Microsoft 365内のデータソース(SharePoint, OneDrive, Teams, Outlook, Web検索, Fabricなど)に接地(grounding)する | `WebSearch`, `OneDriveAndSharePoint`, `Fabric` | 対象外(設定のみで実装不要) |
| `actions`(plugin) | 外部API・カスタムAPIを呼び出す「ツール」を追加する。OpenAPI仕様などに基づくプラグインマニフェストが必要 | 社内システムAPIの呼び出し、外部サービス連携 | 対象外(API統合が必要、ネットワークアクセスを伴うため**Agent Skillでは実装不可**) |
| `agent_skills` | 手順・判断ロジック・出力フォーマットなど「手続き的知識」をMarkdownで注入する。ネットワークアクセス不要 | 問い合わせ分類、文書フォーマット変換、チェックリスト適用 | **これがこのSDD skillの対象** |

**重要な設計判断**: 要件定義フェーズで「外部APIが必要か」を聞いた際、必要と判明した場合は `agent_skills`(Agent Skill)ではなく `actions`(plugin)で実装すべきであり、このskillの対象範囲外であることをユーザーに伝える。

## 実装・デプロイの2つの経路

### 経路A: Agent Builder(ノーコード、GUI)

1. [Agent Builder](https://copilot.microsoft.com/agent-builder) でエージェントを作成
2. Build タブ > Skills > Add skill(Upload / Create from blank / Generate with AI)
3. `SKILL.md`を含むzipをアップロード、またはGUIで直接作成
4. GUI上で最大8個まで追加・管理
5. Preview タブでテスト → 組織内で共有

**向いているケース**: 単発のエージェント、業務部門メンバーが自分でメンテナンスする、バージョン管理が不要

### 経路B: Teams Toolkit(プロコード、マニフェスト直接編集)

1. Teams Toolkit(VS Code拡張 or CLI `teamsapp`)でプロジェクトを作成
2. `manifest.json`に`agent_skills`配列で`folder`参照を追加
3. 参照先フォルダに`SKILL.md`一式を配置(Gitでバージョン管理可能)
4. `teamsapp provision` / `teamsapp publish` でTeams管理センターに発行
5. 複数エージェント・複数環境への一括デプロイが可能

**向いているケース**: 複数エージェントで同じSkillを再利用したい、CI/CDパイプラインに組み込みたい、Gitでのレビュー・変更履歴管理をしたい

このSDD skillの実装フェーズ(フェーズ4)では、ユーザーがどちらの経路を使うか(Design Phaseで)確認し、経路Bの場合は`manifest.json`への`agent_skills`追記例も合わせて提示すること。

## 制約の再確認(マニフェストレベル)

- `agent_skills`配列は最大8個(Agent Builder GUIと同一上限。両者は同じ制約を共有している)
- `folder`パスは`../`禁止、相対パス必須、フォワードスラッシュ使用
- マニフェストの文字列プロパティは原則4,000文字以内(`instructions`フィールドのみ特別に8,000文字まで。ただしこれは宣言型エージェント自体のinstructionsで、Skillの`SKILL.md`とは別物)
