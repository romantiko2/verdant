<script setup lang="ts">
import { cn } from "~/lib/utils";

const props = defineProps<{ class?: string; modelValue?: string | number }>();
const emit = defineEmits<{ "update:modelValue": [value: string] }>();
</script>

<template>
  <input
    :value="props.modelValue"
    :class="
      cn(
        'flex h-11 w-full rounded-lg border border-input bg-white px-3 py-2 text-sm text-foreground shadow-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50',
        props.class,
      )
    "
    @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
  />
</template>
