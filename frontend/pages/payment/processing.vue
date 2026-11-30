<script setup lang="ts">
import { ExternalLink } from "lucide-vue-next";
import { apiMessage } from "~/composables/useApi";

definePageMeta({ middleware: "auth" });

const route = useRoute();
const payments = usePaymentsService();
const orderId = computed(() => {
  const fromQuery = route.query.order_id;
  if (typeof fromQuery === "string" && fromQuery) return fromQuery;
  if (import.meta.client) return sessionStorage.getItem("verdant_last_order") ?? "";
  return "";
});

const checkoutUrl = ref("");
const status = ref("PENDING");
const error = ref("");
let timer: ReturnType<typeof setInterval> | null = null;

async function check() {
  if (!orderId.value) return;
  try {
    const payment = await payments.status(orderId.value);
    status.value = payment.status;
    const upper = payment.status.toUpperCase();
    if (upper === "PAID" || upper === "COMPLETED") {
      await navigateTo(`/payment/success?order_id=${orderId.value}`);
    } else if (["FAILED", "EXPIRED", "CANCELED", "CANCELLED"].includes(upper)) {
      await navigateTo(`/payment/failed?order_id=${orderId.value}`);
    }
  } catch (err) {
    error.value = apiMessage(err);
  }
}

onMounted(() => {
  if (!orderId.value) {
    error.value = "No order found. Start a new checkout to continue.";
    return;
  }
  checkoutUrl.value = sessionStorage.getItem(`verdant_checkout_${orderId.value}`) ?? "";
  if (route.query.start === "1" && checkoutUrl.value.startsWith("https://")) {
    window.location.assign(checkoutUrl.value);
    return;
  }
  check();
  timer = setInterval(check, 4000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>

<template>
  <div class="mx-auto max-w-xl px-4 py-16 sm:px-6">
    <Card class="p-10">
      <PaymentStatus :status="status" message="Keep this page open. We will confirm your payment automatically." />
      <Alert v-if="error" tone="error" class="mt-6">{{ error }}</Alert>
      <div v-if="checkoutUrl" class="mt-8 text-center">
        <Button as-child variant="outline">
          <a :href="checkoutUrl" target="_blank" rel="noopener">
            Open Xendit checkout
            <ExternalLink :size="15" />
          </a>
        </Button>
      </div>
      <div class="mt-8 border-t border-dashed border-border pt-5 text-center">
        <NuxtLink :to="`/orders/${orderId}`" class="text-sm text-muted-foreground underline">
          View order details
        </NuxtLink>
      </div>
    </Card>
  </div>
</template>
