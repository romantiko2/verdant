<script setup lang="ts">
import { RotateCcw } from "lucide-vue-next";
import { apiMessage } from "~/composables/useApi";

definePageMeta({ middleware: "auth" });

const route = useRoute();
const orders = useOrdersService();
const orderId = computed(() => {
  const value = route.query.order_id;
  if (typeof value === "string" && value) return value;
  if (import.meta.client) return sessionStorage.getItem("verdant_last_order") ?? "";
  return "";
});

const { data: order, error } = await useAsyncData(
  () => `failed-${orderId.value}`,
  () => orders.detail(orderId.value),
  { server: false },
);
</script>

<template>
  <div class="mx-auto max-w-xl px-4 py-16 sm:px-6">
    <Card class="p-10">
      <PaymentStatus
        :status="order?.status ?? 'FAILED'"
        title="Payment was not completed"
        message="No charge was confirmed for this order. You can try again or browse the shop."
      />
      <Alert v-if="error" tone="error" class="mt-6">{{ apiMessage(error) }}</Alert>
      <div class="mt-8 flex flex-wrap justify-center gap-3">
        <Button as-child>
          <NuxtLink to="/cart" class="flex items-center gap-2">
            <RotateCcw :size="16" />
            Try again
          </NuxtLink>
        </Button>
        <Button as-child variant="outline">
          <NuxtLink to="/orders">View order details</NuxtLink>
        </Button>
      </div>
    </Card>
  </div>
</template>
