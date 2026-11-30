<script setup lang="ts">
import { Plus } from "lucide-vue-next";
import type { Product } from "~/types";
import { money } from "~/lib/utils";

const props = defineProps<{ product: Product }>();
const cart = useCartStore();
const added = ref(false);

function add() {
  cart.add(props.product);
  added.value = true;
  setTimeout(() => (added.value = false), 1200);
}
</script>

<template>
  <Card class="group flex h-full flex-col overflow-hidden transition hover:-translate-y-0.5 hover:shadow-lg">
    <NuxtLink :to="`/products/${product.id}`" class="relative block aspect-[4/3] overflow-hidden bg-muted">
      <img
        :src="product.image_url"
        :alt="product.name"
        class="h-full w-full object-cover transition duration-300 group-hover:scale-105"
      />
      <Badge v-if="product.stock < 10" tone="amber" class="absolute left-3 top-3">
        Only {{ product.stock }} left
      </Badge>
    </NuxtLink>
    <CardContent class="flex flex-1 flex-col pt-5">
      <p class="text-xs font-medium uppercase tracking-wide text-primary">
        {{ product.category?.name ?? "Store" }}
      </p>
      <NuxtLink :to="`/products/${product.id}`" class="mt-1 font-semibold hover:text-primary">
        {{ product.name }}
      </NuxtLink>
      <p class="mt-1 line-clamp-2 text-sm text-muted-foreground">{{ product.description }}</p>
      <div class="mt-auto flex items-center justify-between pt-5">
        <span class="text-lg font-semibold text-accent-foreground">{{ money(product.price_cents) }}</span>
        <Button size="sm" :disabled="!product.stock" @click="add">
          <Plus :size="15" />
          {{ added ? "Added" : "Add" }}
        </Button>
      </div>
    </CardContent>
  </Card>
</template>
