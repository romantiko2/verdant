<script setup lang="ts">
import { CheckCircle2, Clock3, LoaderCircle, XCircle } from "lucide-vue-next";

const props = defineProps<{ status: string; title?: string; message?: string }>();

const state = computed(() => {
  const status = props.status.toUpperCase();
  if (status === "PAID" || status === "COMPLETED") {
    return { icon: CheckCircle2, title: props.title ?? "Payment complete", tone: "text-primary" };
  }
  if (status === "PENDING") {
    return {
      icon: LoaderCircle,
      title: props.title ?? "Waiting for payment",
      tone: "text-amber-500",
    };
  }
  return {
    icon: XCircle,
    title: props.title ?? "Payment not completed",
    tone: "text-destructive",
  };
});
</script>

<template>
  <div class="flex flex-col items-center text-center">
    <component :is="state.icon" :size="56" :stroke-width="1.5" :class="state.tone" />
    <h2 class="mt-5 text-2xl font-semibold">{{ state.title }}</h2>
    <p v-if="message" class="mt-2 max-w-md text-sm text-muted-foreground">{{ message }}</p>
    <div v-if="status.toUpperCase() === 'PENDING'" class="mt-4 flex items-center gap-2 text-xs text-muted-foreground">
      <Clock3 :size="14" />
      Checking your payment status automatically...
    </div>
    <slot />
  </div>
</template>
