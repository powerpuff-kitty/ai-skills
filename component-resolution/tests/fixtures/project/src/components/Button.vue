<script setup lang="ts">
withDefaults(defineProps<{
  type?: 'button' | 'submit' | 'reset'
  disabled?: boolean
}>(), { type: 'button', disabled: false })
</script>

<template>
  <button :type="type" :disabled="disabled" class="project-action">
    <slot />
  </button>
</template>

<style scoped>
.project-action {
  color: var(--action-primary-text);
  background: var(--action-primary-bg);
  border: 0;
  border-radius: 0.5rem;
  padding: 0.75rem 1rem;
  font: inherit;
}
.project-action:focus-visible {
  outline: 3px solid var(--focus-ring);
  outline-offset: 3px;
}
</style>
