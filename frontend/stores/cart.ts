import { defineStore } from "pinia";
import type { CartLine, Product } from "~/types";

const CART_KEY = "verdant_cart";

export const useCartStore = defineStore("cart", () => {
  const items = ref<CartLine[]>([]);
  const count = computed(() => items.value.reduce((sum, item) => sum + item.quantity, 0));
  const totalCents = computed(() =>
    items.value.reduce((sum, item) => sum + item.line_total_cents, 0),
  );

  function hydrate() {
    if (!import.meta.client) return;
    const saved = localStorage.getItem(CART_KEY);
    if (saved) items.value = JSON.parse(saved) as CartLine[];
  }

  function persist() {
    if (import.meta.client) localStorage.setItem(CART_KEY, JSON.stringify(items.value));
  }

  function add(product: Product, quantity = 1) {
    const existing = items.value.find((item) => item.product_id === product.id);
    if (existing) {
      existing.quantity = Math.min(existing.quantity + quantity, product.stock);
      existing.line_total_cents = existing.quantity * existing.unit_price_cents;
    } else {
      items.value.push({
        product_id: product.id,
        name: product.name,
        image_url: product.image_url,
        unit_price_cents: product.price_cents,
        quantity: Math.min(quantity, product.stock),
        line_total_cents: product.price_cents * Math.min(quantity, product.stock),
        stock: product.stock,
      });
    }
    persist();
  }

  function setQuantity(productId: string, quantity: number) {
    const item = items.value.find((entry) => entry.product_id === productId);
    if (!item) return;
    item.quantity = Math.max(1, Math.min(quantity, item.stock));
    item.line_total_cents = item.quantity * item.unit_price_cents;
    persist();
  }

  function remove(productId: string) {
    items.value = items.value.filter((item) => item.product_id !== productId);
    persist();
  }

  function clear() {
    items.value = [];
    persist();
  }

  return { items, count, totalCents, hydrate, add, setQuantity, remove, clear };
});
