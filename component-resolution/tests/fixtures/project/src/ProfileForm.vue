<script setup lang="ts">
import { ref } from 'vue'
import Button from './components/Button.vue'

const props = defineProps<{ saveProfile: () => Promise<void> }>()
const message = ref('')

async function submit() {
  message.value = ''
  try {
    await props.saveProfile()
    message.value = 'Profile saved.'
  } catch {
    message.value = 'Could not save your profile. Try again.'
  }
}
</script>

<template>
  <form @submit.prevent="submit">
    <Button type="submit">Save profile</Button>
    <p role="status">{{ message }}</p>
  </form>
</template>
