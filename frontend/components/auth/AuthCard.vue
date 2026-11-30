<script setup lang="ts">
import { Leaf } from "lucide-vue-next";

defineProps<{ title: string; description?: string }>();
</script>

<template>
  <div class="mx-auto w-full max-w-md">
    <div class="mb-6 flex flex-col items-center text-center">
      <span class="mb-3 grid h-11 w-11 place-items-center rounded-2xl bg-primary text-white">
        <Leaf :size="22" />
      </span>
      <h1 class="text-2xl font-semibold text-foreground">{{ title }}</h1>
      <p v-if="description" class="mt-1 text-sm text-muted-foreground">{{ description }}</p>
    </div>
    <Card>
      <CardContent class="pt-6">
        <slot />
      </CardContent>
    </Card>
  </div>
</template>
