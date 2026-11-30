<script setup lang="ts">
import { apiMessage } from "~/composables/useApi";
import type { CartLine } from "~/types";

const props = defineProps<{ lines: CartLine[]; totalCents: number }>();
const auth = useAuthStore();
const cart = useCartStore();
const payments = usePaymentsService();
const error = ref("");
const busy = ref(false);

async function pay() {
  error.value = "";
  busy.value = true;
  try {
    const result = await payments.checkout(props.lines);
    sessionStorage.setItem(`verdant_checkout_${result.order.id}`, result.checkout_url ?? "");
    sessionStorage.setItem("verdant_last_order", result.order.id);
    cart.clear();
    await navigateTo(`/payment/processing?order_id=${result.order.id}&start=1`, { external: false });
  } catch (err) {
    error.value = apiMessage(err);
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <div class="space-y-5">
    <Alert v-if="error" tone="error">{{ error }}</Alert>

    <Card>
      <CardHeader>
        <CardTitle>Contact details</CardTitle>
        <CardDescription>We will send your receipt to this email.</CardDescription>
      </CardHeader>
      <CardContent class="grid gap-4 sm:grid-cols-2">
        <div class="space-y-2">
          <Label for="checkout-name">Full name</Label>
          <Input id="checkout-name" :model-value="auth.user?.full_name ?? ''" readonly />
        </div>
        <div class="space-y-2">
          <Label for="checkout-email">Email</Label>
          <Input id="checkout-email" :model-value="auth.user?.email ?? ''" readonly />
        </div>
      </CardContent>
    </Card>

    <OrderSummary :lines="lines" :total-cents="totalCents" />

    <Button size="lg" class="w-full" :disabled="busy || !lines.length" @click="pay">
      {{ busy ? "Creating secure checkout..." : `Pay ${new Intl.NumberFormat('en-PH', { style: 'currency', currency: 'PHP' }).format(totalCents / 100)}` }}
    </Button>
    <p class="text-center text-xs text-muted-foreground">
      Order status changes to PAID only after Xendit confirms the payment.
    </p>
    <Button
      v-if="cart.count"
      variant="ghost"
      size="sm"
      class="mx-auto text-xs text-muted-foreground underline"
      @click="navigateTo('/cart')"
    >
      Back to cart
    </Button>
  </div>
</template>
