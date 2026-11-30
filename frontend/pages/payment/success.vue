<script setup lang="ts">
import { PackageCheck } from "lucide-vue-next";
import { apiMessage } from "~/composables/useApi";
import { money } from "~/lib/utils";

definePageMeta({ middleware: "auth" });

const route = useRoute();
const orders = useOrdersService();
const cart = useCartStore();
const orderId = computed(() => {
  const value = route.query.order_id;
  if (typeof value === "string" && value) return value;
  if (import.meta.client) return sessionStorage.getItem("verdant_last_order") ?? "";
  return "";
});

const { data: order, error, refresh } = await useAsyncData(
  () => `success-${orderId.value}`,
  () => orders.detail(orderId.value),
  { server: false },
);

const paid = computed(() => {
  const status = (order.value?.payment?.status ?? order.value?.status ?? "").toUpperCase();
  return status === "PAID" || status === "COMPLETED";
});

let timer: ReturnType<typeof setInterval> | null = null;

onMounted(() => {
  cart.clear();
  timer = setInterval(async () => {
    if (paid.value) {
      if (timer) clearInterval(timer);
      return;
    }
    await refresh();
  }, 4000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>

<template>
  <div class="mx-auto max-w-2xl px-4 py-16 sm:px-6">
    <Card v-if="order" class="p-10">
      <PaymentStatus
        :status="paid ? 'PAID' : 'PENDING'"
        :title="paid ? 'Thank you for your order!' : 'Confirming your payment'"
        :message="
          paid
            ? 'Your payment has been verified. A receipt is on its way to your email.'
            : 'Xendit has not confirmed the payment yet. This page will update automatically.'
        "
      />
      <div class="mt-8 rounded-xl bg-muted p-5 text-sm">
        <div class="flex items-center justify-between">
          <span class="text-muted-foreground">Order</span>
          <span class="font-medium">{{ order.id.slice(0, 8) }}</span>
        </div>
        <div class="mt-2 flex items-center justify-between">
          <span class="text-muted-foreground">Total paid</span>
          <span class="font-semibold text-accent-foreground">{{ money(order.total_cents) }}</span>
        </div>
      </div>
      <div class="mt-8 flex flex-wrap justify-center gap-3">
        <Button as-child>
          <NuxtLink to="/orders" class="flex items-center gap-2">
            <PackageCheck :size="17" />
            View my orders
          </NuxtLink>
        </Button>
        <Button as-child variant="outline">
          <NuxtLink to="/">Continue shopping</NuxtLink>
        </Button>
      </div>
    </Card>
    <Alert v-else-if="error" tone="error" class="mx-auto max-w-lg">
      {{ apiMessage(error) }}
      <NuxtLink to="/orders" class="ml-2 underline">View orders</NuxtLink>
    </Alert>
    <div v-else class="h-64 animate-pulse rounded-2xl bg-muted" />
  </div>
</template>
