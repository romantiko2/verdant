<script setup lang="ts">
import type { OrderItem } from "~/types";
import { money } from "~/lib/utils";

defineProps<{ items: OrderItem[] }>();
</script>

<template>
  <div class="divide-y divide-border">
    <div v-for="item in items" :key="item.id" class="flex items-center justify-between gap-4 py-3">
      <div class="min-w-0">
        <p class="truncate text-sm font-medium">{{ item.name_snapshot }}</p>
        <p class="text-xs text-muted-foreground">
          {{ money(item.unit_price_cents) }} × {{ item.quantity }}
        </p>
      </div>
      <span class="shrink-0 text-sm font-semibold">
        {{ money(item.unit_price_cents * item.quantity) }}
      </span>
    </div>
  </div>
</template>
