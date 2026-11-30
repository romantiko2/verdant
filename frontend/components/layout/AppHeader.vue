<script setup lang="ts">
import { Leaf, ShoppingBag, UserRound } from "lucide-vue-next";

const auth = useAuthStore();
const cart = useCartStore();
</script>

<template>
  <header class="sticky top-0 z-40 border-b border-border/70 bg-white/90 backdrop-blur">
    <div class="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
      <NuxtLink to="/" class="flex items-center gap-2 font-semibold text-accent-foreground">
        <span class="grid h-9 w-9 place-items-center rounded-xl bg-primary text-white">
          <Leaf :size="18" />
        </span>
        <span class="text-lg">verdant</span>
      </NuxtLink>

      <nav class="hidden items-center gap-6 text-sm text-muted-foreground sm:flex">
        <NuxtLink to="/" class="transition hover:text-primary">Shop</NuxtLink>
        <NuxtLink v-if="auth.isAuthenticated" to="/orders" class="transition hover:text-primary">
          Orders
        </NuxtLink>
      </nav>

      <div class="flex items-center gap-2">
        <Button as-child variant="ghost" size="icon">
          <NuxtLink to="/cart" aria-label="Cart" class="relative">
            <ShoppingBag :size="19" />
            <span
              v-if="cart.count"
              class="absolute -right-1 -top-1 grid h-5 min-w-5 place-items-center rounded-full bg-primary px-1 text-[10px] font-semibold text-white"
            >
              {{ cart.count }}
            </span>
          </NuxtLink>
        </Button>
        <Button as-child variant="outline" size="sm">
          <NuxtLink v-if="auth.isAuthenticated" to="/account" class="flex items-center gap-1.5">
            <UserRound :size="15" />
            <span class="hidden sm:inline">{{ auth.user?.full_name?.split(" ")[0] }}</span>
          </NuxtLink>
          <NuxtLink v-else to="/login">Sign in</NuxtLink>
        </Button>
      </div>
    </div>
  </header>
</template>
