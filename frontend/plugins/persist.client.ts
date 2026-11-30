export default defineNuxtPlugin(() => {
  useAuthStore().hydrate();
  useCartStore().hydrate();
});
