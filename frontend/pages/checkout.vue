<script setup lang="ts">
definePageMeta({ middleware: "auth" });

const cart = useCartStore();
const auth = useAuthStore();

onMounted(() => {
  if (!cart.count) navigateTo("/cart");
});
</script>

<template>
  <div class="mx-auto max-w-5xl px-4 py-12 sm:px-6">
    <h1 class="text-3xl font-semibold">Checkout</h1>
    <p class="mt-1 text-sm text-muted-foreground">
      Signing in as {{ auth.user?.email }}. Payment is handled by Xendit.
    </p>

    <ClientOnly class="mt-8 block">
      <CheckoutForm v-if="cart.count" :lines="cart.items" :total-cents="cart.totalCents" />
      <div v-else class="rounded-xl border border-dashed border-border py-16 text-center text-sm text-muted-foreground">
        Redirecting to your cart...
      </div>
      <template #fallback>
        <div class="h-96 animate-pulse rounded-2xl bg-muted" />
      </template>
    </ClientOnly>
  </div>
</template>
