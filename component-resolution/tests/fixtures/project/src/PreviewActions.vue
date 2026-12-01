<script setup lang="ts">
import Button from './components/Button.vue'
defineProps<{ locked: boolean }>()
defineEmits<{ preview: [] }>()
</script>

<template>
  <Button :disabled="locked" @click="$emit('preview')">Preview profile</Button>
  <a href="/profiles">Back to profiles</a>
</template>
