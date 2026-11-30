<script setup lang="ts">
import { Minus, Plus, Trash2 } from "lucide-vue-next";
import type { CartLine } from "~/types";
import { money } from "~/lib/utils";

const props = defineProps<{ item: CartLine }>();
const cart = useCartStore();
const quantity = ref(props.item.quantity);

watch(quantity, (value) => cart.setQuantity(props.item.product_id, Number(value) || 1));
</script>

<template>
  <div class="flex flex-col gap-4 border-b border-border py-5 last:border-0 sm:flex-row sm:items-center">
    <NuxtLink :to="`/products/${item.product_id}`" class="h-24 w-full shrink-0 overflow-hidden rounded-lg bg-muted sm:w-28">
      <img :src="item.image_url" :alt="item.name" class="h-full w-full object-cover" />
    </NuxtLink>
    <div class="min-w-0 flex-1">
      <NuxtLink :to="`/products/${item.product_id}`" class="font-medium hover:text-primary">
        {{ item.name }}
      </NuxtLink>
      <p class="text-sm text-muted-foreground">{{ money(item.unit_price_cents) }} each</p>
    </div>
    <div class="flex items-center gap-2">
      <Button variant="outline" size="icon" aria-label="Decrease" @click="quantity--">
        <Minus :size="15" />
      </Button>
      <Input
        v-model="quantity"
        type="number"
        min="1"
        :max="item.stock"
        class="h-10 w-16 text-center"
      />
      <Button variant="outline" size="icon" aria-label="Increase" @click="quantity++">
        <Plus :size="15" />
      </Button>
    </div>
    <div class="flex items-center justify-between gap-4 sm:w-40 sm:justify-end">
      <span class="font-semibold">{{ money(item.line_total_cents) }}</span>
      <Button variant="ghost" size="icon" aria-label="Remove" @click="cart.remove(item.product_id)">
        <Trash2 :size="17" class="text-muted-foreground" />
      </Button>
    </div>
  </div>
</template>
