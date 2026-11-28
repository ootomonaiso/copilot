---
name: javascript-coding-standards
description: >-
  モダンなプレーンJavaScript(フレームワーク非依存、ES2025)のベストプラクティスを適用するSkill。ESMモジュールシステム、Promise/async-awaitのエラーハンドリングパターン、配列・オブジェクトの非破壊メソッド(toSorted/with等)、オプショナルチェイニング/Null合体演算子、`var`・暗黙の型変換・`this`バインディング誤り・メモリリークなどのアンチパターン回避、Web Workers/Intersection Observer等の標準APIを扱う。React/Vue固有の内容は別Skillが扱う。
  「JavaScriptで実装して」「このコードをレビューして」「非同期処理を直して」「メモリリークを調査して」「Vanilla JSで書いて」のような依頼があれば必ず使うこと。.jsファイル(フレームワーク非依存の部分)を扱う場面では明示的に頼まれていなくても適用する。
license: Unlicensed
---

# JavaScript コーディング Skill

モダンなプレーンJavaScript(ES2025時点)のコーディング規約・イディオム・標準APIを適用する。

## Core Principles

1. **`let`/`const`のみを使う**: `var`は使わない。再代入不要な値は`const`を優先する。
2. **厳密等価(`===`)のみを使う**: 暗黙の型変換を起こす`==`は使わない。
3. **非破壊(immutable)な操作を優先する**: 配列・オブジェクトはミューテーションせず新しい値を作る。
4. **非同期処理は構造化し、エラーを握りつぶさない**。
5. **ステージが不安定な仕様に依存しない**: Decorators・パイプライン演算子など標準化が揺れている機能は本番コードで前提にしない。

## 1) 書く前に確認すること

- 対象の実行環境(ブラウザ/Node)とターゲットバージョン(Temporal APIなど新機能が使えるか)
- モジュールシステム(ESM前提か、CJSとの相互運用が必要か)
- ループ内の非同期処理が直列か並列で良いか

## 2) 必須の基礎

### モジュールシステム(ESM)

```js
// 静的import: 常にファイル先頭(ツリーシェイキング対象)
import { formatDate } from './utils.js';

// 動的import: ランタイムで条件分岐が必要な場合、重い依存の遅延ロードのみ
if (needsChart) {
  const { renderChart } = await import('./chart.js');
  renderChart(data);
}
```

トップレベルawaitはエントリポイントなど実行順序が直線的な場所に限定する。共有ユーティリティ/ライブラリのモジュールでは使わない(importする側すべての評価がブロックされる)。

### 非同期処理: エラーハンドリングと並行実行

```js
// NG: ループ内awaitは直列化される
for (const id of ids) {
  const r = await fetchItem(id);
}

// OK: 並列実行
const settled = await Promise.allSettled(ids.map(fetchItem));
const ok = settled.filter(r => r.status === 'fulfilled').map(r => r.value);
const errors = settled.filter(r => r.status === 'rejected').map(r => r.reason);
```

全部成功しないと意味がない処理(トランザクション的)は`Promise.all`(fail-fast)、一部失敗を許容できる処理は`Promise.allSettled`。同期/非同期どちらで例外が出るか分からない関数は`Promise.try()`で統一的に`.catch`する。

```js
Promise.try(() => maybeSyncOrAsyncFn()).catch(handleError);
```

カスタムエラークラスで原因を型として区別する:

```js
class ValidationError extends Error {
  constructor(message, field) {
    super(message);
    this.name = 'ValidationError';
    this.field = field;
  }
}
```

### 配列・オブジェクトの現代的なイディオム

```js
// 非破壊メソッド(ES2023+): 元配列を変更せず新しい配列を返す
const sorted = nums.toSorted((a, b) => b - a);
const updated = nums.with(0, 99);

// グルーピング
const grouped = Object.groupBy(users, u => u.role);

// 分割代入+デフォルト値
function createUser({ name, age = 18, role = 'member' } = {}) {
  return { name, age, role };
}

// オプショナルチェイニング: 「本当に存在しないかもしれない」場合のみ使う
user.greet?.();
arr?.[0];

// Nullish coalescing: 0や''を正当な値として扱いたい場合は??(||ではなく)
const quantity = input.value ?? 1;   // 0 は保持される
```

`??`と`||`を混同しない。`||`は7つのfalsy値すべてにフォールバックするが、`??`は`null`/`undefined`のみに反応する。

## 3) 避けるべきアンチパターン

```js
// NG: varはブロックスコープがなく、ループ内クロージャで同じ値を参照する
for (var i = 0; i < 3; i++) setTimeout(() => console.log(i), 0); // 3,3,3
// OK
for (let i = 0; i < 3; i++) setTimeout(() => console.log(i), 0); // 0,1,2

// NG: thisバインディングの誤り
class Timer {
  start() {
    setInterval(function () { this.tick(); }, 1000); // this が Timer を指さない
  }
}
// OK: アロー関数は宣言時のthisを保持する
class Timer {
  start() {
    setInterval(() => this.tick(), 1000);
  }
}
```

**メモリリークの主因と対策**:

```js
function setup() {
  const controller = new AbortController();
  el.addEventListener('click', handler, { signal: controller.signal });
  return () => controller.abort(); // 一括解除、リークを防ぐ
}
```

イベントリスナーの解除漏れ、巨大な外側スコープを保持するクロージャ、デタッチされたDOMノードへの参照、`clearInterval`忘れが主な原因。`AbortController`の`signal`で一括解除するのが2026年の定石。

## 4) 任意機能(環境が対応している場合のみ)

```js
// Set演算(ES2025)
new Set([1,2,3]).intersection(new Set([2,3,4])); // Set {2, 3}

// Iterator Helpers: 中間配列を作らず遅延評価
const first3Even = Iterator.from(nums()).filter(n => n % 2 === 0).take(3).toArray();

// RegExp.escape(): ユーザー入力を安全に正規表現に埋め込む
new RegExp(RegExp.escape(query));
```

**Temporal API**(日付時刻)はブラウザ対応が約69%(Safari未対応)のため、現時点ではポリフィル(`temporal-polyfill`)併用が前提。**パイプライン演算子(`|>`)**と**Decorators**(2026年にStage後退)はTC39で不安定なため、標準採用を前提にしたコードは書かない。

## 5) パフォーマンスに関わる標準API(該当する場合のみ)

```js
// Intersection Observer: スクロールイベント監視の代替、遅延読み込み等
const io = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      requestIdleCallback(() => loadImage(entry.target));
    }
  });
}, { threshold: 0 });

// Web Workers: CPU負荷の高い処理をメインスレッドから分離
const buffer = new ArrayBuffer(1024 * 1024 * 10);
worker.postMessage({ buffer }, [buffer]); // Transferable Objectsでゼロコピー転送
```

`requestIdleCallback`はアナリティクス送信・プリフェッチなど、ユーザー操作に直結しない処理にのみ使う。不要になったWorkerは`worker.terminate()`で終了させる。

## 6) ツールチェーン

Vite(ビルド/Devサーバー)+ ESLint flat config(`eslint.config.js`、旧`.eslintrc`は廃止)または Biome(Rust製、ESLint+Prettierより高速)が2026年の標準スタック。新規Vanilla JSプロジェクトは「Vite + Biome」が最短構成。型情報を要する高度なルールが必要な場合はESLintを併用する。

## 7) 参考資料・テンプレート

- [`references/async-patterns.md`](references/async-patterns.md) — デバウンス・リトライ・EventTargetパターンの詳細
- [`assets/templates/eslint.config.js`](assets/templates/eslint.config.js) — ESLint flat config雛形
- [`assets/templates/fetch-wrapper.js`](assets/templates/fetch-wrapper.js) — タイムアウト・エラーハンドリング統合済みのfetchラッパー

## 8) 最終セルフチェック

- [ ] `var`・`==`を使っていないか
- [ ] ループ内`await`が直列化を意図していないか(並列可能な処理は`Promise.allSettled`/`Promise.all`)
- [ ] イベントリスナー・タイマーの解除漏れ(メモリリーク)がないか、`AbortController`で一括管理しているか
- [ ] `this`バインディングが意図通りか(アロー関数 or `.bind()`)
- [ ] Decorators・パイプライン演算子など不安定な仕様に依存していないか
- [ ] `??`と`||`を正しく使い分けているか(0/''を正当な値として扱う場合)
