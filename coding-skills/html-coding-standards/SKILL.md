---
name: html-coding-standards
description: >-
  セマンティックHTML5のベストプラクティスを適用するSkill。適切な要素選択(header/nav/main/article/section/aside/footer)、アクセシビリティ(ARIA、WCAG 2.2、フォーカス管理)、フォームの検証属性・autocomplete、`<dialog>`/`<details>`/Popover APIなどの新しいネイティブ要素、構造化データによるSEO、画像のlazy loading・リソースヒントによるパフォーマンス最適化を扱う。CSS/JS自体は別のSkillが扱うのでマークアップ構造に集中する。
  「HTMLを書いて」「マークアップをレビューして」「アクセシビリティを改善して」「フォームを作って」「セマンティックに直して」のような依頼があれば必ず使うこと。.htmlファイルやJSX/Vueテンプレート内のマークアップ構造を扱う場面でも適用する。
license: Unlicensed
---

# HTML コーディング Skill

セマンティックHTML5のマークアップ・アクセシビリティ・パフォーマンスのベストプラクティスを適用する。

## Core Principles

1. **意味で要素を選ぶ、見た目で選ばない**: 「divを使う前に、意味を持つ要素が既にあるか」を自問する。
2. **ネイティブ要素を再実装しない**: ARIAで作る前に、同じ仕事をするHTML要素がないか確認する。
3. **フォームはHTML側の検証を最優先する**: JavaScriptはHTMLで処理できないルールのみに使う。
4. **above-the-foldは優先読み込み、below-the-foldは遅延読み込み**。
5. **見出し階層とランドマークは文書構造そのものである**: 見た目の都合で崩さない。

## 1) 書く前に確認すること

- このマークアップはページ全体の一部か、再利用可能なコンポーネントか
- フォームが含まれるか(検証要件・autocomplete対象の確認)
- SEO上重要なページか(構造化データが必要か)

## 2) 必須の基礎

### セマンティック要素の正しい配置

```html
<body>
  <header>
    <nav aria-label="メインナビゲーション">
      <ul><li><a href="/">ホーム</a></li></ul>
    </nav>
  </header>
  <main>
    <article>
      <h1>記事タイトル</h1>
      <section>
        <h2>セクション見出し</h2>
        <p>本文…</p>
      </section>
    </article>
    <aside aria-label="関連リンク">…</aside>
  </main>
  <footer>…</footer>
</body>
```

**よくある誤用**: `<main>`を1ページに複数置く・入れ子にする(1ページに1つ、トップレベルに配置)。`<section>`を単なるスタイリング用コンテナとして使う(見出しを持つ意味のあるまとまりにのみ使い、装飾目的なら`<div>`)。`<article>`を「ページの一区画」程度の意味で使う(単独で配信・再利用可能な自己完結コンテンツに限定)。見出しレベル(h1→h2→h3)を飛ばす、1ページに複数の`h1`を無秩序に置く。

### アクセシビリティ(ARIA / WCAG 2.2)

```html
<label for="email">メールアドレス</label>
<input type="email" id="email" name="email" autocomplete="email" required>

<button aria-expanded="false" aria-controls="menu1">メニュー</button>
<ul id="menu1" hidden>…</ul>
```

ランドマークは`<header>`/`<nav>`/`<main>`/`<footer>`等の構造的要素を使う(`role="banner"`等のARIAロール後付けより優先)。ラベリングは可視テキスト+`<label for>`を優先し、ARIA命名が必要な場合は`aria-labelledby`で可視テキストを参照する。

WCAG 2.2の実務上の要点:
- **2.4.11 Focus Not Obscured(AA)**: フォーカスされた要素が固定ヘッダーやCookieバナーで完全に隠れないこと
- **2.5.7 Dragging Movements**: ドラッグ操作には単一ポインタの代替手段を用意する
- **2.5.8 Target Size(Minimum)**: インタラクティブ要素は最低24×24 CSSピクセル

モーダルは`<dialog>`の`showModal()`を使う。フォーカストラップ・Escapeキーでの閉鎖をネイティブに提供する。

### フォームのベストプラクティス

```html
<label for="phone">電話番号</label>
<input
  type="tel"
  id="phone"
  name="phone"
  inputmode="numeric"
  pattern="[0-9]{10,11}"
  autocomplete="tel"
  required>

<label for="pass">新しいパスワード</label>
<input type="password" id="pass" name="pass"
  autocomplete="new-password" minlength="8" required>
```

優先順位: 適切な`input type` → 検証属性(`required`/`pattern`/`minlength`/`maxlength`) → `autocomplete`/`inputmode` → わかりやすいラベル・ヘルプテキスト → CSS状態 → JavaScript(HTMLで処理できないルールのみ)。ラベルのテキスト・`name`属性・`autocomplete`の値は同じ意味を指すよう一致させる(ブラウザの自動入力が機能する条件)。

## 3) 任意機能(要件がある場合のみ)

### 新しいネイティブ要素・API

```html
<!-- dialog: フォーカストラップ・Escape対応がネイティブ -->
<dialog id="confirm">
  <p>本当に削除しますか？</p>
  <form method="dialog">
    <button value="cancel">キャンセル</button>
    <button value="ok">OK</button>
  </form>
</dialog>

<!-- details/summary: name属性で排他制御(アコーディオン) -->
<details name="faq">
  <summary>よくある質問1</summary>
  <p>回答…</p>
</details>

<!-- Popover API: JavaScript不要でメニュー・ツールチップを実装 -->
<button popovertarget="my-popover">開く</button>
<div id="my-popover" popover>内容</div>

<!-- search要素: 検索UIのセマンティック表現 -->
<search>
  <form role="search">
    <label for="q">検索</label>
    <input type="search" id="q" name="q">
  </form>
</search>
```

JavaScriptライブラリに依存せず、ネイティブHTMLで実装できる範囲は広い。まずこれらの宣言的機能で解決できないか検討する。

### SEO向け構造化データ

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "記事タイトル",
  "author": { "@type": "Person", "name": "著者名" },
  "datePublished": "2026-11-20"
}
</script>
```

`<title>`はページ固有、`<meta name="description">`で要約、`<link rel="canonical">`で重複コンテンツを正規化する。

## 4) パフォーマンス最適化

```html
<!-- below-the-fold画像: 遅延読み込み + サイズ指定でレイアウトシフト防止 -->
<img src="thumb.jpg" width="320" height="200" loading="lazy" alt="説明">

<!-- ヒーロー画像(above-the-fold): 優先読み込み -->
<link rel="preload" as="image" href="hero.avif" fetchpriority="high">
<img src="hero.avif" width="1200" height="600" fetchpriority="high" alt="説明">

<picture>
  <source srcset="photo.avif" type="image/avif">
  <source srcset="photo.webp" type="image/webp">
  <img src="photo.jpg" srcset="photo-480.jpg 480w, photo-960.jpg 960w"
       sizes="(max-width: 600px) 480px, 960px"
       width="960" height="540" loading="lazy" alt="説明">
</picture>
```

`loading="lazy"`をヒーロー画像(LCP候補)に付けるとLCPが悪化するため、above-the-foldには付けない。画像には必ず`width`/`height`を指定する。`srcset`には`sizes`を併記する。遅延画像にも必ず意味のある`alt`属性を付ける(アクセシビリティはlazy loadingと無関係)。

## 5) 参考資料・テンプレート

- [`references/aria-patterns.md`](references/aria-patterns.md) — disclosure/タブ/ライブリージョン等のARIAパターン詳細
- [`assets/templates/page-boilerplate.html`](assets/templates/page-boilerplate.html) — セマンティック構造済みのページ雛形
- [`assets/templates/accessible-form.html`](assets/templates/accessible-form.html) — 検証属性・autocomplete設定済みのフォーム雛形

## 6) 最終セルフチェック

- [ ] `<main>`は1ページに1つだけか、`<section>`は見出しを持つ意味のあるまとまりか
- [ ] 見出し階層(h1→h2→h3)が飛んでいないか、1ページに複数の`h1`がないか
- [ ] フォームの各入力に適切な`type`・検証属性・`autocomplete`が設定されているか
- [ ] ARIAを使う前に、同じ仕事をするネイティブ要素がないか確認したか
- [ ] above-the-fold画像は優先読み込み、below-the-fold画像は`loading="lazy"`になっているか
- [ ] すべての画像に意味のある`alt`属性があるか
