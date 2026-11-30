<script setup lang="ts">
import type { Product } from "~/types";
defineProps<{ items: Product[] }>();
</script>

<template>
  <div class="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
    <ProductCard v-for="product in items" :key="product.id" :product="product" />
  </div>
</template>
