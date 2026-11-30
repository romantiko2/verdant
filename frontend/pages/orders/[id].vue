<script setup lang="ts">
import { CircleDollarSign, RefreshCw, XCircle } from "lucide-vue-next";
import { apiMessage } from "~/composables/useApi";
import { money } from "~/lib/utils";

definePageMeta({ middleware: "auth" });

const route = useRoute();
const orders = useOrdersService();
const payments = usePaymentsService();
const orderId = computed(() => String(route.params.id ?? ""));
const busy = ref(false);
const actionError = ref("");

const { data: order, error, refresh } = await useAsyncData(
  () => `order-${orderId.value}`,
  () => orders.detail(orderId.value),
  { server: false },
);

const isPending = computed(() =>
  ["PENDING", "pending"].includes(order.value?.payment?.status ?? ""),
);

async function run(action: "sync" | "cancel") {
  busy.value = true;
  actionError.value = "";
  try {
    if (action === "sync") await payments.sync(orderId.value);
    else await payments.cancel(orderId.value);
    await refresh();
  } catch (err) {
    actionError.value = apiMessage(err);
  } finally {
    busy.value = false;
  }
}

function formatDate(value: string) {
  return new Date(value).toLocaleString("en-PH", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
</script>

<template>
  <div class="mx-auto max-w-4xl px-4 py-12 sm:px-6">
    <NuxtLink to="/orders" class="mb-6 inline-block text-sm text-muted-foreground hover:text-primary">
      ← All orders
    </NuxtLink>

    <Alert v-if="error" tone="error">{{ apiMessage(error) }}</Alert>
    <div v-else-if="order" class="space-y-6">
      <Card class="p-6">
        <div class="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 class="text-2xl font-semibold">Order {{ order.id.slice(0, 8) }}</h1>
            <p class="mt-1 text-sm text-muted-foreground">Placed {{ formatDate(order.created_at) }}</p>
          </div>
          <StatusBadge :status="order.status" />
        </div>
        <div class="mt-6 grid gap-4 border-t border-border pt-5 sm:grid-cols-3">
          <div>
            <p class="text-xs uppercase tracking-wide text-muted-foreground">Total</p>
            <p class="mt-1 font-semibold">{{ money(order.total_cents) }}</p>
          </div>
          <div>
            <p class="text-xs uppercase tracking-wide text-muted-foreground">Payment</p>
            <p class="mt-1 font-medium">{{ order.payment?.status ?? "N/A" }}</p>
          </div>
          <div>
            <p class="text-xs uppercase tracking-wide text-muted-foreground">Paid at</p>
            <p class="mt-1 text-sm">{{ order.paid_at ? formatDate(order.paid_at) : "—" }}</p>
          </div>
        </div>
      </Card>

      <Card class="p-6">
        <CardHeader class="px-0 pt-0">
          <CardTitle>Items</CardTitle>
        </CardHeader>
        <OrderItems :items="order.items" />
      </Card>

      <Card v-if="order.payment" class="p-6">
        <CardHeader class="px-0 pt-0">
          <CardTitle>Payment details</CardTitle>
          <CardDescription>Status is verified against Xendit's servers.</CardDescription>
        </CardHeader>
        <CardContent class="space-y-2 px-0 text-sm">
          <div class="flex justify-between gap-4">
            <span class="text-muted-foreground">Reference</span>
            <span class="truncate font-medium">{{ order.payment.xendit_session_id ?? order.id }}</span>
          </div>
          <div class="flex justify-between gap-4">
            <span class="text-muted-foreground">Amount</span>
            <span class="font-medium">{{ money(order.payment.amount_cents) }}</span>
          </div>
          <div v-if="order.payment.expires_at" class="flex justify-between gap-4">
            <span class="text-muted-foreground">Expires</span>
            <span class="font-medium">{{ formatDate(order.payment.expires_at) }}</span>
          </div>
        </CardContent>
        <div v-if="isPending" class="flex flex-wrap gap-3 border-t border-border pt-5">
          <Button variant="outline" :disabled="busy" @click="run('sync')">
            <RefreshCw :size="16" />
            Check status
          </Button>
          <Button variant="ghost" :disabled="busy" @click="run('cancel')">
            <XCircle :size="16" />
            Cancel payment
          </Button>
        </div>
        <Alert v-if="actionError" tone="error" class="mt-4">{{ actionError }}</Alert>
      </Card>

      <div class="flex items-center justify-center gap-2 text-sm text-muted-foreground">
        <CircleDollarSign :size="16" class="text-primary" />
        Payments are processed securely by Xendit.
      </div>
    </div>
    <div v-else class="h-64 animate-pulse rounded-2xl bg-muted" />
  </div>
</template>
