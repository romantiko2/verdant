<script setup lang="ts">
import type { Order } from "~/types";
import { money } from "~/lib/utils";

defineProps<{ order: Order }>();

function formatDate(value: string) {
  return new Date(value).toLocaleDateString("en-PH", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}
</script>

<template>
  <NuxtLink
    :to="`/orders/${order.id}`"
    class="block rounded-xl border border-border bg-card p-5 transition hover:border-primary/40 hover:shadow-soft"
  >
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <p class="text-sm font-medium">Order {{ order.id.slice(0, 8) }}</p>
        <p class="text-xs text-muted-foreground">{{ formatDate(order.created_at) }}</p>
      </div>
      <StatusBadge :status="order.status" />
    </div>
    <div class="mt-4 flex items-center justify-between border-t border-dashed border-border pt-3">
      <span class="text-sm text-muted-foreground">{{ order.items.length }} item(s)</span>
      <span class="font-semibold text-accent-foreground">{{ money(order.total_cents) }}</span>
    </div>
  </NuxtLink>
</template>
