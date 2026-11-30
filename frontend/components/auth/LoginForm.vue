<script setup lang="ts">
import { apiMessage } from "~/composables/useApi";

const props = withDefaults(defineProps<{ redirect?: string }>(), { redirect: "/" });
const auth = useAuthStore();
const email = ref("");
const password = ref("");
const error = ref("");
const loading = ref(false);

async function submit() {
  error.value = "";
  loading.value = true;
  try {
    await auth.login({ email: email.value, password: password.value });
    await navigateTo(props.redirect || "/");
  } catch (err) {
    error.value = apiMessage(err);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <form class="space-y-4" @submit.prevent="submit">
    <Alert v-if="error" tone="error">{{ error }}</Alert>
    <div class="space-y-2">
      <Label for="login-email">Email</Label>
      <Input id="login-email" v-model="email" type="email" placeholder="you@example.com" required />
    </div>
    <div class="space-y-2">
      <Label for="login-password">Password</Label>
      <Input
        id="login-password"
        v-model="password"
        type="password"
        placeholder="At least 8 characters"
        required
      />
    </div>
    <Button type="submit" class="w-full" :disabled="loading">
      {{ loading ? "Signing in..." : "Sign in" }}
    </Button>
    <div class="relative my-5">
      <div class="absolute inset-0 flex items-center"><span class="w-full border-t border-border" /></div>
      <div class="relative flex justify-center text-xs uppercase">
        <span class="bg-card px-2 text-muted-foreground">or</span>
      </div>
    </div>
    <GoogleSignInButton :redirect="redirect" />
    <p class="text-center text-sm text-muted-foreground">
      New here?
      <NuxtLink to="/register" class="font-medium text-accent-foreground hover:underline">
        Create an account
      </NuxtLink>
    </p>
  </form>
</template>
