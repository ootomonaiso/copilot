<script setup lang="ts">
// コンポーネント雛形: Composition API + <script setup lang="ts">
import { computed } from 'vue'

interface Props {
  {{propName}}: {{PropType}}
}

const { {{propName}} } = defineProps<Props>()

const emit = defineEmits<{
  {{eventName}}: [{{payloadName}}: {{PayloadType}}]
}>()

const derived = computed(() => {
  // propsから導出する値。独自のrefで複製しない
  return {{propName}}
})

function handleAction() {
  emit('{{eventName}}', derived.value)
}
</script>

<template>
  <div>
    <!-- derived.value を表示 -->
    <button @click="handleAction">実行</button>
  </div>
</template>
