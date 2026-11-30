<script setup lang="ts">
import { money } from "~/lib/utils";

const props = withDefaults(
  defineProps<{ totalCents: number; count: number; label?: string; busy?: boolean }>(),
  { label: "Continue to checkout", busy: false },
);
const emit = defineEmits<{ action: [] }>();
</script>

<template>
  <Card>
    <CardHeader>
      <CardTitle>Order summary</CardTitle>
      <CardDescription>{{ count }} item{{ count === 1 ? "" : "s" }} in your cart</CardDescription>
    </CardHeader>
    <CardContent class="space-y-3">
      <div class="flex items-center justify-between text-sm">
        <span class="text-muted-foreground">Subtotal</span>
        <span class="font-medium">{{ money(totalCents) }}</span>
      </div>
      <div class="flex items-center justify-between text-sm">
        <span class="text-muted-foreground">Payment fee</span>
        <span class="font-medium text-primary">Calculated by Xendit</span>
      </div>
      <div class="border-t border-dashed border-border pt-3">
        <div class="flex items-center justify-between">
          <span class="font-medium">Total</span>
          <span class="text-xl font-semibold text-accent-foreground">{{ money(totalCents) }}</span>
        </div>
      </div>
      <slot />
      <Button class="mt-2 w-full" :disabled="busy || !count" @click="emit('action')">
        {{ busy ? "Please wait..." : label }}
      </Button>
      <p class="text-center text-xs text-muted-foreground">
        You will be redirected to Xendit to pay securely.
      </p>
    </CardContent>
  </Card>
</template>
