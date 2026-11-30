<script setup lang="ts">
const props = defineProps<{ status: string }>();

const tones: Record<string, "green" | "amber" | "red" | "slate"> = {
  PAID: "green",
  COMPLETED: "green",
  PENDING: "amber",
  FAILED: "red",
  EXPIRED: "slate",
  CANCELED: "slate",
  CANCELLED: "slate",
};

const tone = computed(() => tones[props.status.toUpperCase()] ?? "slate");
</script>

<template>
  <Badge :tone="tone">{{ status.toUpperCase() }}</Badge>
</template>
