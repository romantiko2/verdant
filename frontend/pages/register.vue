<script setup lang="ts">
const route = useRoute();
const redirect = computed(() => {
  const value = route.query.redirect;
  return typeof value === "string" && value.startsWith("/") && !value.startsWith("//")
    ? value
    : "/";
});
</script>

<template>
  <div class="mx-auto px-4 py-14 sm:px-6">
    <AuthCard title="Create your account" description="A few details and you are ready to go.">
      <RegisterForm :redirect="redirect" />
    </AuthCard>
  </div>
</template>
