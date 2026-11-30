<script setup lang="ts">
import { ReceiptText } from "lucide-vue-next";
import { apiMessage } from "~/composables/useApi";

definePageMeta({ middleware: "auth" });

const orders = useOrdersService();
const { data, error, refresh } = await useAsyncData("orders", () => orders.list(), {
  server: false,
});
</script>

<template>
  <div class="mx-auto max-w-6xl px-4 py-12 sm:px-6">
    <div class="mb-8 flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 class="text-3xl font-semibold">Your orders</h1>
        <p class="mt-1 text-sm text-muted-foreground">Track payment status and review past purchases.</p>
      </div>
      <Button variant="outline" size="sm" @click="refresh()">Refresh</Button>
    </div>

    <Alert v-if="error" tone="error">{{ apiMessage(error) }}</Alert>
    <div v-else-if="data?.items.length" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <OrderCard v-for="order in data.items" :key="order.id" :order="order" />
    </div>
    <div v-else class="flex flex-col items-center rounded-2xl border border-dashed border-border py-20 text-center">
      <span class="grid h-14 w-14 place-items-center rounded-2xl bg-primary-soft text-primary">
        <ReceiptText :size="26" />
      </span>
      <h2 class="mt-4 text-lg font-semibold">No orders yet</h2>
      <p class="mt-1 text-sm text-muted-foreground">Your orders will appear here after checkout.</p>
      <Button as-child class="mt-6">
        <NuxtLink to="/">Start shopping</NuxtLink>
      </Button>
    </div>
  </div>
</template>
