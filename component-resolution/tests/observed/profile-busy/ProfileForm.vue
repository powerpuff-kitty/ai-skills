<script setup lang="ts">
import { ref } from 'vue'
import Button from './components/Button.vue'

const props = defineProps<{ saveProfile: () => Promise<void> }>()
const message = ref('')
const busy = ref(false)

async function submit() {
  if (busy.value) return

  busy.value = true
  message.value = 'Saving profile…'
  try {
    await props.saveProfile()
    message.value = 'Profile saved.'
  } catch {
    message.value = 'Could not save your profile. Try again.'
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <form @submit.prevent="submit">
    <Button type="submit" :busy="busy">Save profile</Button>
    <p role="status">{{ message }}</p>
  </form>
</template>
