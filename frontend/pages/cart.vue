<script setup lang="ts">
import { ShoppingBag } from "lucide-vue-next";
import { money } from "~/lib/utils";

const cart = useCartStore();
</script>

<template>
  <div class="mx-auto max-w-6xl px-4 py-12 sm:px-6">
    <h1 class="text-3xl font-semibold">Your cart</h1>
    <p class="mt-1 text-sm text-muted-foreground">Review your items before checkout.</p>

    <ClientOnly>
      <div v-if="cart.count" class="mt-8 grid gap-8 lg:grid-cols-[1fr_360px]">
        <Card class="px-6">
          <CartItemRow v-for="item in cart.items" :key="item.product_id" :item="item" />
        </Card>
        <div class="lg:sticky lg:top-24 lg:self-start">
          <CartSummary
            :total-cents="cart.totalCents"
            :count="cart.count"
            @action="navigateTo('/checkout')"
          />
        </div>
      </div>
      <div v-else class="mt-10 flex flex-col items-center rounded-2xl border border-dashed border-border py-20 text-center">
        <span class="grid h-14 w-14 place-items-center rounded-2xl bg-primary-soft text-primary">
          <ShoppingBag :size="26" />
        </span>
        <h2 class="mt-4 text-lg font-semibold">Your cart is empty</h2>
        <p class="mt-1 text-sm text-muted-foreground">Find something you like and add it here.</p>
        <Button as-child class="mt-6">
          <NuxtLink to="/">Browse products</NuxtLink>
        </Button>
      </div>
      <template #fallback>
        <div class="mt-8 h-64 animate-pulse rounded-2xl bg-muted" />
      </template>
    </ClientOnly>

    <p class="mt-6 text-center text-xs text-muted-foreground">
      Cart total: {{ money(cart.totalCents) }}
    </p>
  </div>
</template>
