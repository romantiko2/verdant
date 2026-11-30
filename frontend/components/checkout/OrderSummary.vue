<script setup lang="ts">
import type { CartLine } from "~/types";
import { money } from "~/lib/utils";

defineProps<{ lines: CartLine[]; totalCents: number }>();
</script>

<template>
  <Card>
    <CardHeader class="pb-4">
      <CardTitle>Your items</CardTitle>
    </CardHeader>
    <CardContent class="space-y-3">
      <div v-for="line in lines" :key="line.product_id" class="flex items-center gap-3">
        <img :src="line.image_url" :alt="line.name" class="h-14 w-14 rounded-lg object-cover" />
        <div class="min-w-0 flex-1">
          <p class="truncate text-sm font-medium">{{ line.name }}</p>
          <p class="text-xs text-muted-foreground">Qty {{ line.quantity }}</p>
        </div>
        <span class="text-sm font-medium">{{ money(line.line_total_cents) }}</span>
      </div>
      <div class="flex items-center justify-between border-t border-dashed border-border pt-3">
        <span class="font-medium">Total to pay</span>
        <span class="text-lg font-semibold text-accent-foreground">{{ money(totalCents) }}</span>
      </div>
    </CardContent>
  </Card>
</template>
