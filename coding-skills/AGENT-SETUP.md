# コーディングアシスタント エージェント セットアップ手順

8つのSkill(requirements-design-sdd / python / react / vue / html / css /
javascript / web-design)を束ねた、1つのCopilot宣言型エージェントを作る手順。
Agent Builder GUI(ノーコード)と Teams Toolkit(マニフェスト直接編集)の
2つの経路がある。詳細は`copilot-agent-skill-sdd/references/declarative-agent-manifest.md`
を参照。

## 経路A: Agent Builder(ノーコード、GUI)

1. [Agent Builder](https://copilot.microsoft.com/agent-builder) を開く
2. 新しいエージェントを作成し、**Name**に「コーディングアシスタント」、
   **Description**に`agent-manifest.json`の`description`の内容を入力
3. **Instructions**欄に、[`agent-instructions.md`](agent-instructions.md)の
   `---`以降の本文をそのまま貼り付ける
4. アップロード直前に、8つのSkillフォルダをそれぞれZIP化する(ZIPは
   アップロード用の一時ファイルであり、リポジトリにコミットして持ち歩く
   必要はない。都度生成すればよい):

   ```bash
   python copilot-agent-skill-sdd/scripts/package_skill.py coding-skills/python-coding-standards --version 1.0
   # 他の7つも同様に実行(requirements-design-sdd / react / vue / html / css / javascript / web-design)
   ```

   Build タブ > Skills > Add skill > Upload から、生成した8つのZIPを
   1つずつアップロードする(8個が上限。これで上限ちょうどに達する)
5. Preview タブで動作確認し、組織内に共有する

## 経路B: Teams Toolkit(プロコード、マニフェスト直接編集)

1. Teams Toolkitプロジェクトを作成する
2. [`agent-manifest.json`](agent-manifest.json)をプロジェクトの
   マニフェストとして配置する(`agent_skills`の`folder`パスは
   このJSONファイルからの相対パスなので、`requirements-design-sdd/`等の
   8つのスキルフォルダをマニフェストと同じ階層に配置する)
3. `teamsapp provision` → `teamsapp publish` で発行する

## ファイル構成

```
coding-skills/
├── agent-manifest.json         # 経路B用マニフェスト(schema 1.9)
├── agent-instructions.md       # 経路A用Instructions本文(コピー用)
├── AGENT-SETUP.md              # このファイル
├── _packaged/                  # 経路A用ZIP(8個、Agent Builderにアップロード)
│   ├── requirements-design-sdd-v1.0.zip
│   ├── python-coding-standards-v1.0.zip
│   ├── react-coding-standards-v1.0.zip
│   ├── vue-coding-standards-v1.0.zip
│   ├── html-coding-standards-v1.0.zip
│   ├── css-coding-standards-v1.0.zip
│   ├── javascript-coding-standards-v1.0.zip
│   └── web-design-principles-v1.0.zip
├── requirements-design-sdd/    # Skill本体(経路B用、フォルダそのまま使う)
├── python-coding-standards/
├── react-coding-standards/
├── vue-coding-standards/
├── html-coding-standards/
├── css-coding-standards/
├── javascript-coding-standards/
└── web-design-principles/
```

## Skillを更新した場合

SKILL.mdやreferences/assetsを編集したら、必ず検証とZIPの再生成を行う
(`copilot-agent-skill-sdd`スキルの検証・パッケージ化ツールを使う):

```bash
python ../copilot-agent-skill-sdd/scripts/validate_skill.py ./python-coding-standards
python ../copilot-agent-skill-sdd/scripts/package_skill.py ./python-coding-standards --version 1.1
```

生成されたZIPで`_packaged/`内の対応ファイルを置き換え、Agent Builderで
再アップロードする。
