# ARIA パターン詳細集

## 第一原則の再確認

ARIAを使う前に「ネイティブHTML要素が同じ仕事をできないか」を必ず確認する。
ネイティブ要素はロール・状態・キーボード操作・フォーカス管理を無料で
提供するため、ARIAの再実装はバグの温床になる。

## よく使うパターン

### 開閉可能なメニュー(disclosure pattern)

```html
<button aria-expanded="false" aria-controls="menu1" id="menu-button">
  メニュー
</button>
<ul id="menu1" role="menu" hidden>
  <li role="menuitem"><a href="/a">項目A</a></li>
  <li role="menuitem"><a href="/b">項目B</a></li>
</ul>
```

JavaScriptで開閉時に`aria-expanded`と`hidden`を同期させる。可能なら
ネイティブの`<details>`/`<summary>`や Popover API での実装を先に検討する。

### タブ

```html
<div role="tablist" aria-label="設定">
  <button role="tab" aria-selected="true" aria-controls="panel1" id="tab1">一般</button>
  <button role="tab" aria-selected="false" aria-controls="panel2" id="tab2">詳細</button>
</div>
<div role="tabpanel" id="panel1" aria-labelledby="tab1">...</div>
<div role="tabpanel" id="panel2" aria-labelledby="tab2" hidden>...</div>
```

矢印キーでのタブ間移動、`Home`/`End`での先頭/末尾移動を実装する
(ネイティブのキーボード操作に相当する挙動を提供する責務が発生する点が
ARIA実装のコストであることを示す例)。

### ライブリージョン(動的な通知)

```html
<div role="status" aria-live="polite">保存しました</div>
<div role="alert" aria-live="assertive">エラーが発生しました</div>
```

`status`/`aria-live="polite"`は現在の読み上げを妨げない通知、
`alert`/`aria-live="assertive"`は即座に割り込む緊急の通知に使う。
多用すると支援技術ユーザーの体験を損なうため、本当に必要な箇所だけに絞る。

### モーダル(ネイティブ`<dialog>`推奨)

```html
<dialog id="confirm-dialog" aria-labelledby="dialog-title">
  <h2 id="dialog-title">削除の確認</h2>
  <p>本当に削除しますか？</p>
  <form method="dialog">
    <button value="cancel">キャンセル</button>
    <button value="ok">OK</button>
  </form>
</dialog>
```

`showModal()`を呼ぶとフォーカストラップ・Escapeキー対応・背景への
フォーカス移動制限がすべてネイティブに提供される。独自実装(`role="dialog"`
+ 手動フォーカス管理)は`<dialog>`で要件を満たせない場合のみ検討する。

## フォーカス管理の原則

- モーダルを開く: フォーカスをモーダル内の最初のフォーカス可能要素に移動
- モーダルを閉じる: フォーカスを起点要素(モーダルを開いたボタン等)に戻す
- 動的にコンテンツを追加: 必要に応じて新しいコンテンツにフォーカスを移動
  するか、ライブリージョンで通知する(両方同時に行わない)

## WCAG 2.2 新基準(実務で引っかかりやすいもの)

- **2.4.11 Focus Not Obscured**: 固定ヘッダー・Cookieバナーがフォーカス
  要素を完全に隠さないよう`scroll-margin-top`等で調整する
- **2.5.8 Target Size(Minimum)**: インタラクティブ要素は最低24×24 CSSピクセル
  (実務上は44×44px以上を推奨することが多い)
