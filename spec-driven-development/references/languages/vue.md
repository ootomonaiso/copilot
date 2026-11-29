# Vue設計

この資料はVue実装だけを対象とする。業務要求、ユースケース、状態遷移、データ契約、API契約は `references/common/design.md` で先に確定する。CSS、JavaScriptの言語非依存部分は `css.md`・`javascript.md` を併用する。

## 1. 適用条件

- Vue 3.5以降、Composition API + `<script setup lang="ts">` を既定とする。
- 既存プロジェクトがOptions APIで統一されている場合は、全面移行せず既存方式に合わせる。

## 2. Props・Emits・状態

- `defineProps`・`defineEmits`・`defineModel` は型構文(`defineProps<{...}>()`)で宣言し、ランタイム宣言と混在させない。
- 画面固有の一時状態は `ref` を既定にする。`reactive` はオブジェクト全体を1つの値として扱う場合に限る。
  - NG: `const state = reactive({ count: 0 })` を分割代入して `const { count } = state` とすると、`count` は以後リアクティブに追従しない。
  - OK: `reactive` を使う場合は分割代入せず `state.count` のまま参照する。分割して使いたいなら最初から `ref` にする。

## 3. Composable

- 1つのComposableは1つの関心事に限定する(例: `useAuth`と`usePagination`を混在させない)。
- トップレベルで呼び出し、条件分岐やループの中で呼び出さない。
- `watch`・`watchEffect`・イベントリスナーなど後始末が必要なものは `onUnmounted` で解除する。

## 4. 状態管理(Pinia)

- Setup Store形式(`defineStore(id, () => { ... return {...} })`)を既定とし、内部で使う `ref`・`computed`・関数はすべて `return` する。返し忘れた値はコンポーネントから参照できない。
- Options Store(`state`/`getters`/`actions`)は、`$reset()` など既存の挙動に依存している場合だけ維持する。

## 5. テスト

- Vue Test Utils + Vitestを使い、`mount` を優先する(`shallowMount`は子コンポーネントの実装詳細を隠しすぎるため限定的に使う)。
- props・emitされたイベント・表示されたテキストなどコンポーネントの「インターフェース」を検証し、内部の`ref`やcomposableの戻り値そのものを直接検証しない。
- イベント発火後は `await nextTick()` または `await wrapper.trigger(...)` の完了を待ってからアサーションする。

## 6. Git管理

共通の `references/common/git-and-gitignore.md` を適用する。`node_modules/`、ビルド出力、`.env*` を除外し、`package.json`、ロックファイル、`vite.config.ts` は追跡する。
