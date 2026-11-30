<script setup lang="ts">
import { cn } from "~/lib/utils";

const props = withDefaults(
  defineProps<{ class?: string; tone?: "green" | "amber" | "red" | "slate" }>(),
  { tone: "green" },
);

const tones = {
  green: "bg-primary-soft text-accent-foreground",
  amber: "bg-amber-100 text-amber-700",
  red: "bg-red-100 text-red-700",
  slate: "bg-muted text-muted-foreground",
};
</script>

<template>
  <span
    :class="
      cn(
        'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium',
        tones[props.tone],
        props.class,
      )
    "
  >
    <slot />
  </span>
</template>
