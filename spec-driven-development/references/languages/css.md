# CSS設計

この資料はフレームワーク有無を問わない、単体のCSS実装を対象とする。キオスク・オフライン表示固有のレイアウト契約は `plain-html-css-javascript.md` を使う。視覚デザインの数値基準(コントラスト比、タイポグラフィ等)は `references/common/web-design-and-accessibility.md` を先に確定する。

## 1. レイアウトの選択

- 1次元(横並びまたは縦並び)のレイアウトにはFlexboxを使う。
- 2次元(行と列を同時に制御する)のレイアウトにはGridを使う。
- 固定の`px`で区切るのではなく、`auto-fit`・`minmax()`・`clamp()`等で内容量に応じて解決できるか(intrinsicなレイアウト)を先に検討し、それで足りない場合だけmedia queryへ進む。

## 2. 詳細度管理

- `@layer`(例: `@layer reset, tokens, base, components, utilities;`)で適用順序を明示し、詳細度の競合を解消する。
- `!important` を使わない。詳細度で勝てない場合は`@layer`の順序かセレクターの構造を見直す。

## 3. デザイントークンの実装

`web-design-and-accessibility.md`の3層構造(プリミティブ/セマンティック/コンポーネント)をCSS変数で実装する。

```css
:root {
  --color-blue-500: #2563eb;        /* プリミティブ */
  --color-bg-accent: var(--color-blue-500); /* セマンティック */
  --button-bg: var(--color-bg-accent);      /* コンポーネント */
}
```

コンポーネント側のCSSはコンポーネントトークンだけを参照し、プリミティブトークンを直接参照しない。

## 4. レスポンシブ・コンテナクエリ

- 画面幅(`@media`)ではなく、要素自身の幅に応じて見た目を変えたい場合は`@container`を使う。
- `:has()`で親要素の状態を子要素の有無から判定できる場合、JavaScriptでのクラス付け替えを避けられる。

## 5. アクセシビリティ

- NG: `*, *::before, *::after { transition: none !important; }` を常時適用してアニメーションを一律禁止する。
- OK: `@media (prefers-reduced-motion: reduce) { ... }` の中でのみアニメーションを無効化し、ユーザーがモーション低減を要求していない場合は通常のまま動かす。
- `:focus` ではなく `:focus-visible` を使い、マウス操作時に不要なフォーカスリングを出さない。

## 6. 命名方針(BEM vs utility-first)

| 状況 | 推奨 |
|---|---|
| 新規かつコンポーネント指向のフレームワーク(Vue/React等)と併用 | utility-first、またはスコープ付きCSS |
| 既存のデザインシステムがBEMで統一されている | BEMを継続する |
| 既存プロジェクトに既定の命名規則がある | 既存方式に合わせる(混在させない) |

## 7. Git管理

共通の `references/common/git-and-gitignore.md` を適用する。CSSはソースなので無視しない。ビルド生成物(コンパイル後のCSS)だけを、生成工程がある場合に除外する。
