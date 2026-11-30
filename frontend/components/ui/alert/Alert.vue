<script setup lang="ts">
import { cn } from "~/lib/utils";

const props = withDefaults(
  defineProps<{ class?: string; tone?: "info" | "success" | "error" }>(),
  { tone: "info" },
);

const tones = {
  info: "border-primary/25 bg-primary-soft text-accent-foreground",
  success: "border-primary/25 bg-primary-soft text-accent-foreground",
  error: "border-red-200 bg-red-50 text-red-700",
};
</script>

<template>
  <div :class="cn('rounded-lg border px-4 py-3 text-sm', tones[props.tone], props.class)">
    <slot />
  </div>
</template>
