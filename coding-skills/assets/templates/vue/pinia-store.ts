// Piniaストア雛形(Setup Store、推奨形式)

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const use{{Name}}Store = defineStore('{{name}}', () => {
  const items = ref<{{ItemType}}[]>([])
  const isLoading = ref(false)

  const count = computed(() => items.value.length)

  async function fetchItems() {
    isLoading.value = true
    try {
      items.value = await api.getItems()
    } finally {
      isLoading.value = false
    }
  }

  function addItem(item: {{ItemType}}) {
    items.value.push(item)
  }

  // 必ずすべてのstateとactionをreturnする(しないとPiniaがstateとして認識しない)
  return { items, isLoading, count, fetchItems, addItem }
})
