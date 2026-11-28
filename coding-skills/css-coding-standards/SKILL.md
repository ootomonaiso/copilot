---
name: css-coding-standards
description: >-
  モダンなCSSのベストプラクティスを適用するSkill。Flexbox/Gridの使い分け、コンテナクエリ(`@container`)・`:has()`・CSSネスティング・論理プロパティなどの最新機能、カスケードレイヤー(`@layer`)による詳細度管理、CSS変数によるデザイントークン3層構造、BEM/utility-firstの使い分け、View Transitions API、`prefers-reduced-motion`等のアクセシビリティ対応メディアクエリを扱う。
  「CSSを書いて」「レイアウトを組んで」「レスポンシブにして」「スタイルをレビューして」「ダークモードに対応して」「アニメーションをつけて」のような依頼があれば必ず使うこと。.cssファイルやスタイル定義(styled-components、Tailwind設定等)を扱う場面でも適用する。
license: Unlicensed
---

# CSS コーディング Skill

モダンなCSS(コンテナクエリ・カスケードレイヤー・論理プロパティ等)のベストプラクティスを適用する。

## Core Principles

1. **1次元はFlexbox、2次元はGrid**: 行または列のみの配置はFlexbox、行と列を同時制御する配置はGrid。
2. **まずintrinsicな機能で解決する**: `auto-fit`/`minmax()`等で解決できないかを確認してから、media query/container queryを追加する。
3. **詳細度は`@layer`で制御し、`!important`は避ける**。
4. **色コードを直接書かない**: プリミティブ→セマンティック→コンポーネントの3層トークンを経由する。
5. **モーション・配色はユーザー設定を尊重する**: `prefers-reduced-motion`/`prefers-color-scheme`を常に考慮する。

## 1) 書く前に確認すること

- このコンポーネントは単独で複数の場所(サイドバー/メインカラム等)に置かれるか(→コンテナクエリの対象)
- 既存のデザイントークン・CSS変数があるか
- アニメーション・テーマ切り替えが必要か

## 2) 必須の基礎

### レイアウト: Flexbox/Grid併用 + intrinsicレスポンシブ

```css
/* ページ骨格: Grid、auto-fitで画面幅に応じ自動調整 */
.page {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

/* カード内部: Flexbox */
.card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
```

「Gridで外枠を組み、Flexboxでセル内部を整える」が最もクリーンな構成。レイアウトの構造自体を変える必要があるときだけmedia queryを追加する。

### モダンCSS機能

```css
/* コンテナクエリ: 親コンテナのサイズに応じて切り替え(ビューポートではない) */
.card-container { container-type: inline-size; container-name: card; }
@container card (min-width: 400px) {
  .card { grid-template-columns: 1fr 2fr; }
}

/* :has(): 子要素の状態に応じて親をスタイリング。深いネストは避ける */
label:has(input:checked) { background: var(--color-accent-soft); }

/* CSSネスティング */
.button {
  color: var(--color-text);
  &:hover { color: var(--color-text-hover); }
  & > .icon { margin-inline-end: 0.5rem; }
}

/* :where()は詳細度ゼロ、上書きしやすい基盤スタイルに使う */
:where(h1, h2, h3) { line-height: 1.2; }

/* 論理プロパティ: LTR/RTL・多言語対応に自動追従。物理プロパティより優先 */
.container { margin-inline: auto; padding-block: 2rem; }
```

### デザイントークン(CSS変数、3層構造)

```css
:root {
  /* 1. プリミティブトークン */
  --blue-500: #3b82f6;
  --space-4: 1rem;

  /* 2. セマンティックトークン */
  --color-primary: var(--blue-500);
  --spacing-md: var(--space-4);

  /* 3. コンポーネントトークン */
  --btn-bg: var(--color-primary);
  --btn-padding: var(--spacing-md);
}

.btn {
  background: var(--btn-bg);
  padding: var(--btn-padding);
}
```

新規変数は常にプリミティブ→セマンティック→コンポーネントの順で参照させ、コンポーネントCSS内で直接色コードを書かない。テーマ切り替えは`data-theme`属性でセマンティック層の参照先を変える:

```css
:root { --color-bg: #fff; --color-text: #111; }
[data-theme="dark"] { --color-bg: #111; --color-text: #eee; }

@media (prefers-color-scheme: dark) {
  :root:not([data-theme]) { --color-bg: #111; --color-text: #eee; }
}
```

型付きカスタムプロパティが必要な場合は`@property`を使う:

```css
@property --rotation {
  syntax: "<angle>";
  inherits: false;
  initial-value: 0deg;
}
```

### カスケードレイヤーで詳細度を管理する

```css
@layer reset, framework, components, utilities;

@layer reset {
  * { margin: 0; box-sizing: border-box; }
}

@layer components {
  .button { padding: 0.5rem 1rem; border-radius: 4px; }
}

@layer utilities {
  .mt-0 { margin-top: 0; }
}
```

後のレイヤーが詳細度に関わらず常に勝つ。サードパーティCSSも`@layer`に取り込む(`@import url("bootstrap.css") layer(framework);`)。**`@layer`で囲まれていないスタイルは、常にどのレイヤーよりも優先される**ため、一度レイヤー運用を始めたらすべてのCSSをレイヤー内に収める。IDセレクタでの詳細度操作や`!important`の濫用は避ける。

## 3) 設計手法の選択(プロジェクトの既存コードに倣う)

| 状況 | 推奨手法 |
| - | - |
| 新規グリーンフィールド、コンポーネントフレームワーク(React/Vue)利用 | utility-first(Tailwind的) |
| 既存の大規模デザインシステム・スタイルガイド運用 | BEM(またはCSS Modules/scoped CSS版) |
| どちらか既に使われている既存プロジェクト | 既存の手法に従う(混在させない) |

```html
<!-- BEM -->
<div class="card card--featured">
  <h3 class="card__title">タイトル</h3>
</div>

<!-- utility-first -->
<div class="rounded-lg border p-4 shadow-sm hover:shadow-md">
  <h3 class="text-lg font-semibold">タイトル</h3>
</div>
```

## 4) 任意機能: アニメーション・トランジション(要件がある場合のみ)

```css
/* エントリーアニメーション: display: noneからの出現にはallow-discreteが必要 */
.dialog {
  opacity: 1;
  transition: opacity 0.3s, display 0.3s allow-discrete;
  @starting-style { opacity: 0; }
}
.dialog[hidden] { opacity: 0; display: none; }

/* View Transitions: 状態間で同一概念を表す要素にのみ付与 */
.hero-image { view-transition-name: hero; }
::view-transition-old(root),
::view-transition-new(root) {
  animation-duration: 0.3s;
  animation-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
}
```

持続時間は200〜400msに収める。デフォルトのクロスフェードから始める。

## 5) アクセシビリティ観点のCSS(必須)

```css
/* アニメーションを追加する際は常にこの分岐を併記する */
@media (prefers-reduced-motion: reduce) {
  .animated { transition: none; }
  ::view-transition-group(*),
  ::view-transition-old(*),
  ::view-transition-new(*) {
    animation: none !important;
  }
}

/* outline: noneを単独で書かない。:focus-visibleで代替する */
button:focus { outline: none; }
button:focus-visible {
  outline: 2px solid var(--color-focus-ring);
  outline-offset: 2px;
}
```

`prefers-reduced-motion`は「全アニメーションの完全排除」ではなく「本質的でないモーションの削減」を行う(微細なフェードは残し、大きなパララックスは止める)。

## 6) 参考資料・テンプレート

- [`references/modern-css-cheatsheet.md`](references/modern-css-cheatsheet.md) — コンテナクエリ/`:has()`/カスケードレイヤー/論理プロパティの実務パターン
- [`assets/templates/tokens.css`](assets/templates/tokens.css) — 3層デザイントークン+ダークモード対応の雛形
- [`assets/templates/reset.css`](assets/templates/reset.css) — `@layer reset`に入れる最小限のCSSリセット

## 7) 最終セルフチェック

- [ ] レイアウトはFlexbox/Gridの使い分け原則に従っているか、media queryの前にintrinsicな解決を検討したか
- [ ] 色コードを直接書いていないか、トークン(プリミティブ→セマンティック→コンポーネント)を経由しているか
- [ ] 詳細度操作に`!important`やIDセレクタを使わず`@layer`で制御しているか
- [ ] アニメーションを追加する箇所に`prefers-reduced-motion`分岐があるか
- [ ] `outline: none`を単独で書かず`:focus-visible`で代替しているか
- [ ] 既存プロジェクトのCSS設計手法(BEM/utility-first)に従っているか
