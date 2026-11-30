<script setup lang="ts">
import { ArrowLeft, Minus, Plus, ShoppingBag } from "lucide-vue-next";
import { apiMessage } from "~/composables/useApi";

const route = useRoute();
const id = computed(() => String(route.params.id ?? ""));
const products = useProductsService();
const cart = useCartStore();
const quantity = ref(1);
const added = ref(false);

const { data: product, error, refresh } = await useAsyncData(
  () => `product-${id.value}`,
  () => products.detail(id.value),
);

watch(product, (value) => {
  quantity.value = 1;
  if (value) added.value = false;
});

function addToCart() {
  if (!product.value) return;
  cart.add(product.value, quantity.value);
  added.value = true;
  setTimeout(() => (added.value = false), 2000);
}
</script>

<template>
  <div class="mx-auto max-w-6xl px-4 py-12 sm:px-6">
    <NuxtLink to="/" class="mb-8 inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary">
      <ArrowLeft :size="16" />
      Back to shop
    </NuxtLink>

    <Alert v-if="error" tone="error">
      {{ apiMessage(error) }}
      <Button variant="ghost" size="sm" class="ml-1 h-auto px-1 py-0 underline" @click="refresh()">
        Try again
      </Button>
    </Alert>

    <div v-else-if="product" class="grid gap-10 lg:grid-cols-2">
      <div class="overflow-hidden rounded-2xl border border-border bg-muted">
        <img :src="product.image_url" :alt="product.name" class="aspect-square w-full object-cover" />
      </div>
      <div class="flex flex-col justify-center">
        <p class="text-xs font-medium uppercase tracking-wide text-primary">
          {{ product.category?.name ?? "Store" }}
        </p>
        <h1 class="mt-2 text-3xl font-semibold sm:text-4xl">{{ product.name }}</h1>
        <p class="mt-4 leading-relaxed text-muted-foreground">{{ product.description }}</p>
        <p class="mt-6 text-3xl font-semibold text-accent-foreground">
          {{ new Intl.NumberFormat("en-PH", { style: "currency", currency: "PHP" }).format(product.price_cents / 100) }}
        </p>
        <Badge :tone="product.stock < 10 ? 'amber' : 'green'" class="mt-3 w-fit">
          {{ product.stock }} in stock
        </Badge>

        <div class="mt-8 flex flex-wrap items-center gap-3">
          <div class="flex items-center rounded-lg border border-input">
            <Button variant="ghost" size="icon" aria-label="Decrease" @click="quantity = Math.max(1, quantity - 1)">
              <Minus :size="16" />
            </Button>
            <span class="w-10 text-center text-sm font-medium">{{ quantity }}</span>
            <Button
              variant="ghost"
              size="icon"
              aria-label="Increase"
              @click="quantity = Math.min(product.stock, quantity + 1)"
            >
              <Plus :size="16" />
            </Button>
          </div>
          <Button size="lg" :disabled="!product.stock" @click="addToCart">
            <ShoppingBag :size="18" />
            Add to cart
          </Button>
        </div>
        <Alert v-if="added" tone="success" class="mt-5 max-w-sm">
          Added to cart. <NuxtLink to="/cart" class="font-medium underline">View cart</NuxtLink>
        </Alert>
      </div>
    </div>
  </div>
</template>
