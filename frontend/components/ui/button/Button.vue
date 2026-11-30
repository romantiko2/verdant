<script setup lang="ts">
import { Primitive } from "reka-ui";
import { buttonVariants, cn, type ButtonVariants } from "~/lib/utils";

const props = withDefaults(
  defineProps<{
    as?: string;
    asChild?: boolean;
    variant?: NonNullable<ButtonVariants["variant"]>;
    size?: NonNullable<ButtonVariants["size"]>;
    class?: string;
  }>(),
  { as: "button", asChild: false },
);
</script>

<template>
  <Primitive
    :as="props.as"
    :as-child="props.asChild"
    :class="cn(buttonVariants({ variant: props.variant, size: props.size }), props.class)"
  >
    <slot />
  </Primitive>
</template>
