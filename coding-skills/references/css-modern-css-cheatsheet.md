# モダンCSS機能チートシート

## コンテナクエリ: ブレークポイントの対象を切り替える

```css
.sidebar-card { container-type: inline-size; container-name: card; }
.main-card { container-type: inline-size; container-name: card; }

/* 同じ.cardクラスが、置かれた場所(サイドバーかメインか)に関わらず
   自分のコンテナ幅で判断する */
@container card (min-width: 400px) {
  .card { grid-template-columns: 1fr 2fr; }
}

@container card (max-width: 399px) {
  .card { grid-template-columns: 1fr; }
}
```

## :has()の実務パターン

```css
/* 画像を持つカードだけパディングを調整 */
.card:has(img) { padding-top: 0; }

/* 入力エラー時に親のfieldsetをハイライト */
fieldset:has(input:invalid) { border-color: var(--color-danger); }

/* 直後にリストが続く見出しだけ下マージンを減らす */
h2:has(+ ul) { margin-bottom: 0.5rem; }
```

深いネスト(`.a:has(.b .c:has(.d))`のような多重入れ子)は再評価コストが
高くパフォーマンス劣化の原因になるため避ける。

## カスケードレイヤーの典型構成

```css
@layer reset, tokens, base, components, utilities;

@layer reset { /* assets/templates/reset.css の内容 */ }
@layer tokens { /* assets/templates/tokens.css の内容 */ }
@layer base {
  body { font-family: var(--font-sans); color: var(--color-text); }
}
@layer components {
  .button { /* ... */ }
}
@layer utilities {
  .sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; }
}
```

サードパーティCSSの取り込み:

```css
@import url("https://cdn.example.com/lib.css") layer(vendor);
@layer vendor, reset, tokens, base, components, utilities;
```

## 論理プロパティ対応表

| 物理プロパティ(避ける) | 論理プロパティ(推奨) |
| - | - |
| `margin-left` / `margin-right` | `margin-inline-start` / `margin-inline-end`(または`margin-inline`で両方) |
| `padding-top` / `padding-bottom` | `padding-block-start` / `padding-block-end`(または`padding-block`) |
| `width` | `inline-size` |
| `height` | `block-size` |
| `left` / `right` | `inset-inline-start` / `inset-inline-end` |

## View Transitions の実務チェックリスト

- [ ] `view-transition-name`は「状態間で同一概念を表す要素」にのみ付与したか
- [ ] 持続時間は200〜400msに収めているか
- [ ] `prefers-reduced-motion: reduce`で`animation: none !important`に
      フォールバックしているか
- [ ] トランジション中に他の重いアニメーションを同時実行していないか
