# Composable 詳細パターン集

## 基本テンプレート

```ts
import { ref, computed, onUnmounted, type MaybeRefOrGetter, toValue } from 'vue'

export function use{{Name}}(source: MaybeRefOrGetter<number>) {
  const state = ref(0)
  const derived = computed(() => toValue(source) * 2)

  function update(value: number) {
    state.value = value
  }

  // 自身の副作用のクリーンアップは自分で行う
  const timer = setInterval(() => { /* ... */ }, 1000)
  onUnmounted(() => clearInterval(timer))

  return { state, derived, update }
}
```

## `MaybeRefOrGetter`で柔軟な引数を受け取る

Composableの引数はref・getter関数・プレーン値のいずれでも受け取れるように
設計すると、呼び出し側の自由度が上がる。

```ts
import { toValue, type MaybeRefOrGetter } from 'vue'

function useDoubled(value: MaybeRefOrGetter<number>) {
  return computed(() => toValue(value) * 2)
}

// どの渡し方でも動く
useDoubled(5)                    // プレーン値
useDoubled(ref(5))               // ref
useDoubled(() => someRef.value)  // getter
```

## データフェッチComposableの定番パターン

```ts
import { ref, watchEffect, toValue, type MaybeRefOrGetter } from 'vue'

export function useFetch<T>(url: MaybeRefOrGetter<string>) {
  const data = ref<T | null>(null)
  const error = ref<Error | null>(null)
  const isLoading = ref(false)

  watchEffect(async (onCleanup) => {
    isLoading.value = true
    error.value = null
    let cancelled = false
    onCleanup(() => { cancelled = true })

    try {
      const res = await fetch(toValue(url))
      const json = await res.json()
      if (!cancelled) data.value = json
    } catch (e) {
      if (!cancelled) error.value = e as Error
    } finally {
      if (!cancelled) isLoading.value = false
    }
  })

  return { data, error, isLoading }
}
```

`watchEffect`の`onCleanup`でリクエストの競合(urlが変わった際に古い
レスポンスが後から上書きする)を防ぐ。

## Composableの合成(小さいものを組み合わせる)

```ts
function usePagination(totalItems: Ref<number>, pageSize = 20) {
  const page = ref(1)
  const totalPages = computed(() => Math.ceil(totalItems.value / pageSize))
  return { page, totalPages }
}

function useSortedList<T>(items: Ref<T[]>, compareFn: (a: T, b: T) => number) {
  return computed(() => [...items.value].sort(compareFn))
}

// 呼び出し側で組み合わせる
const sorted = useSortedList(items, (a, b) => a.name.localeCompare(b.name))
const { page, totalPages } = usePagination(computed(() => sorted.value.length))
```

1つのComposableに機能を詰め込みすぎず、小さく作って組み合わせる方が
テストしやすく再利用しやすい。

## よくある誤り

- Composable内でDOM操作・CSS操作を直接行う(所有コンポーネントの責務)
- 条件分岐・ループ内でComposableを呼び出す(リアクティビティが壊れる)
- 戻り値に内部実装の詳細(内部用の中間ref等)を含めてしまう
