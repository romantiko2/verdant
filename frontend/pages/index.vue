<script setup lang="ts">
import { ArrowRight, Leaf, ShieldCheck, Truck } from "lucide-vue-next";
import { apiMessage } from "~/composables/useApi";

const products = useProductsService();
const auth = useAuthStore();
const { data, error, refresh } = await useAsyncData("home-products", () => products.list());

const items = computed(() => data.value?.items ?? []);
const heroImages = [
  "/products/headphones.svg",
  "/products/lamp.svg",
  "/products/tote.svg",
  "/products/bottle.svg",
];
</script>

<template>
  <div>
    <section class="border-b border-border bg-gradient-to-b from-primary-soft/70 to-white">
      <div class="mx-auto grid max-w-6xl gap-10 px-4 py-16 sm:px-6 lg:grid-cols-2 lg:py-24">
        <div class="flex flex-col items-start justify-center">
          <span class="inline-flex items-center gap-2 rounded-full bg-white px-3 py-1 text-xs font-medium text-accent-foreground shadow-sm">
            <Leaf :size="14" class="text-primary" />
            Thoughtfully chosen essentials
          </span>
          <h1 class="mt-5 text-4xl font-semibold leading-tight tracking-tight sm:text-5xl">
            Good things,
            <span class="text-primary">simply.</span>
          </h1>
          <p class="mt-4 max-w-lg text-base leading-relaxed text-muted-foreground">
            A small collection of everyday favorites. Simple checkout, secure Xendit payments,
            and no unnecessary noise.
          </p>
          <div class="mt-7 flex flex-wrap gap-3">
            <Button as-child size="lg">
              <NuxtLink to="#shop" class="flex items-center gap-2">
                Shop the collection
                <ArrowRight :size="17" />
              </NuxtLink>
            </Button>
            <Button as-child variant="outline" size="lg">
              <NuxtLink v-if="auth.isAuthenticated" to="/orders">My orders</NuxtLink>
              <NuxtLink v-else to="/register">Create an account</NuxtLink>
            </Button>
          </div>
          <div class="mt-10 flex flex-wrap gap-6 text-sm text-muted-foreground">
            <span class="flex items-center gap-2"><ShieldCheck :size="17" class="text-primary" /> Secure payments</span>
            <span class="flex items-center gap-2"><Truck :size="17" class="text-primary" /> Local delivery</span>
          </div>
        </div>
        <div class="relative hidden lg:block">
          <div class="absolute inset-0 rounded-3xl bg-primary/10 blur-2xl" />
          <div class="relative grid grid-cols-2 gap-4 rounded-3xl border border-border bg-white p-6 shadow-soft">
            <img :src="heroImages[0]" alt="Studio headphones" class="aspect-square w-full rounded-2xl object-cover" />
            <img :src="heroImages[1]" alt="Desk lamp" class="mt-8 aspect-square w-full rounded-2xl object-cover" />
            <img :src="heroImages[2]" alt="Canvas tote" class="-mt-8 aspect-square w-full rounded-2xl object-cover" />
            <img :src="heroImages[3]" alt="Steel bottle" class="aspect-square w-full rounded-2xl object-cover" />
          </div>
        </div>
      </div>
    </section>

    <section id="shop" class="mx-auto max-w-6xl px-4 py-14 sm:px-6">
      <div class="mb-8 flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 class="text-2xl font-semibold sm:text-3xl">Shop all</h2>
          <p class="mt-1 text-sm text-muted-foreground">Six good things, ready for your cart.</p>
        </div>
        <Badge tone="green">{{ items.length }} products</Badge>
      </div>

      <Alert v-if="error" tone="error" class="mb-6">
        {{ apiMessage(error) }}
        <Button variant="ghost" size="sm" class="ml-1 h-auto px-1 py-0 underline" @click="refresh()">
          Try again
        </Button>
      </Alert>
      <ProductGrid v-else :items="items" />
    </section>
  </div>
</template>
