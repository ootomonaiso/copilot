---
name: vue-coding-standards
description: >-
  モダンなVue.js(3.5系以降)のベストプラクティスを適用するSkill。Composition APIと`<script setup>`、リアクティビティシステムの正しい使い方(ref/reactiveの使い分け、分割代入によるリアクティビティロストの回避)、Props/Emits/Slots/Composableの設計、Piniaによる状態管理、Vite構成、TypeScript統合、Vitest/Vue Test Utilsでのテストを扱う。
  「Vueで実装して」「このコンポーネントをレビューして」「Piniaでstateを管理して」「Composableを作って」「リアクティビティが効かない」のような依頼があれば必ず使うこと。.vueファイルを新規作成・編集する場面では明示的に頼まれていなくても適用する。
license: Unlicensed
---

# Vue.js コーディング Skill

モダンなVue.js(3.5系以降)のコーディング規約・設計パターンを適用する。

## Core Principles

1. **Composition API + `<script setup lang="ts">`を標準とする**: 新規コードはOptions APIではなくこちらを既定にする。
2. **状態は予測可能に保つ**: 単一の情報源(single source of truth)を持ち、それ以外はそこから導出する。
3. **デフォルトで`ref`を使う**: `reactive`はオブジェクト専用で分割代入時にリアクティビティを失いやすい。
4. **Composableは1関心事に専念させる**: DOM操作・CSS操作・テンプレートロジックを含めない。
5. **要件に応じて機能を足す**: Options APIからの移行やVapor Modeなどの任意機能は、要件がない限り導入しない。

## 1) 書く前に確認すること(アーキテクチャ確認)

- 対象のVueバージョン(既定: 3.5以降)
- TypeScriptを使うか
- 既存コンポーネントの境界(このコンポーネントが持つべき責務はどこまでか)

## 2) 必須の基礎

### `<script setup>`とリアクティビティ

```vue
<script setup lang="ts">
import { ref, computed } from 'vue'

interface Props {
  initialCount?: number
}
// Vue 3.5+: defineProps から直接分割代入してもリアクティビティが失われない
const { initialCount = 0 } = defineProps<Props>()
const count = ref(initialCount)
const doubled = computed(() => count.value * 2)
</script>
```

**よくある誤用**:

```ts
// NG: reactiveオブジェクトの分割代入でリアクティビティが切断される
const { name, age } = reactive({ name: 'A', age: 1 })

// OK: toRefsで各プロパティをrefに変換する
const state = reactive({ name: 'A', age: 1 })
const { name, age } = toRefs(state)

// NG: reactiveの再代入はプロキシ参照を破壊する
state = { name: 'B', age: 2 }
// OK
Object.assign(state, { name: 'B', age: 2 })

// NG: プリミティブへのreactiveの誤用(単なる値を返すだけ)
const count = reactive(0)
// OK: refを使う
const count = ref(0)
```

### Props / Emits / defineModel

```ts
const emit = defineEmits<{
  itemAdded: [item: Item]
  statusChanged: [status: 'active' | 'inactive']
}>()

// 双方向バインディングの標準API
const modelValue = defineModel<string>({ required: true })
```

イベント名は原因となった動作・変化を表す具体的な名前にする(`itemAdded`、`statusChanged`)。Propsは読み取り専用として扱い、子コンポーネントで直接変更しない。

### Composableの設計

```ts
// 引数はMaybeRefOrGetterとして受け取り、toValueで正規化する
function useFeature(source: MaybeRefOrGetter<number>) {
  const value = computed(() => toValue(source) * 2)
  return { value }
}
```

`use`で始まる明確な名前を持ち、呼び出し元が必要とするものだけを返す。自身の副作用のクリーンアップ(`onUnmounted`)は自分で行う。条件分岐やループ内で呼び出さず、常にトップレベルで呼び出す。

### 状態管理: Pinia

```ts
// Setup Store(推奨・柔軟性が高い)
export const useCounterStore = defineStore('counter', () => {
  const count = ref(0)
  const doubled = computed(() => count.value * 2)
  function increment() { count.value++ }
  return { count, doubled, increment } // 必ずすべてのstateをreturnする
})
```

コンポーネント側では`storeToRefs()`でリアクティビティを保持しながら分割代入する。Options Storeは組み込みの`$reset()`が必要な場合に選ぶ(Setup Storeには存在しない)。

## 3) TypeScript統合(該当する場合)

```vue
<script setup lang="ts" generic="T extends { id: string }">
const props = defineProps<{ items: T[] }>()
defineSlots<{ item: (props: { item: T }) => any }>()
</script>
```

`defineProps<T>()`/`defineEmits<{...}>()`/`defineSlots<{...}>()`はすべて型構文で統一する(片方だけランタイム構文にしない)。テンプレート参照は`useTemplateRef<HTMLElement>()`(3.5+)を使う。

```ts
const inputRef = useTemplateRef('input')
onMounted(() => inputRef.value?.focus())
```

## 4) ビルドツール(Vite)

```ts
// vite.config.ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  resolve: { alias: { '@': '/src' } },
})
```

環境変数は`VITE_`プレフィックス付きのもののみ`import.meta.env`経由でクライアントに公開される。

## 5) 任意機能(要件がある場合のみ)

- **Options APIからの段階的移行**: ビッグバン的な全面書き換えは避け、ロジックが重いコンポーネント(フォーム・リスト・データフェッチ)から移行する
- **Vapor Mode(Vue 3.6+)**: Virtual DOMを経由しない高性能コンパイルモード。実験的機能として言及するが強制しない

## 6) パフォーマンス最適化(正しさを確認した後)

機能が正しく動作することを確認した後にのみ最適化する。不要な`watch`の多用、巨大なreactiveオブジェクトの深い監視を避ける。

## 7) 参考資料・テンプレート

- [`references/composables-patterns.md`](references/composables-patterns.md) — `MaybeRefOrGetter`・データフェッチ・合成パターンの詳細
- [`assets/templates/component.vue`](assets/templates/component.vue) — `<script setup lang="ts">`のコンポーネント雛形
- [`assets/templates/pinia-store.ts`](assets/templates/pinia-store.ts) — Setup Store形式のPiniaストア雛形

## 8) テスト(Vitest, Vue Test Utils)

```ts
import { mount } from '@vue/test-utils'
import { describe, it, expect } from 'vitest'
import Counter from './Counter.vue'

describe('Counter', () => {
  it('increments on click', async () => {
    const wrapper = mount(Counter)
    await wrapper.find('[data-testid="increment"]').trigger('click')
    expect(wrapper.emitted('update')).toBeTruthy()
  })
})
```

子コンポーネントが重い、または別途テスト済みでない限り`shallowMount`より`mount`を優先する。内部stateではなくコンポーネントのインターフェース(props/emits/表示結果)をテストする。`trigger()`は`await`してリアクティビティキューをフラッシュする。Piniaを使うコンポーネントは`createTestingPinia({ createSpy: vi.fn })`でモックする。

## 9) 最終セルフチェック

- [ ] `<script setup lang="ts">`を使っているか、Options APIを無自覚に混在させていないか
- [ ] `reactive`オブジェクトを分割代入してリアクティビティを失っていないか(`toRefs`の使用)
- [ ] Composableは1関心事に専念し、トップレベルで呼び出されているか
- [ ] Piniaの Setup Store で全stateを`return`しているか
- [ ] テストはコンポーネントのインターフェース(props/emits/表示)を検証しているか、`await`でリアクティビティをフラッシュしているか
