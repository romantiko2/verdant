<script setup lang="ts">
import { apiMessage } from "~/composables/useApi";

const props = withDefaults(defineProps<{ redirect?: string }>(), { redirect: "/" });
const auth = useAuthStore();
const fullName = ref("");
const email = ref("");
const password = ref("");
const error = ref("");
const loading = ref(false);

async function submit() {
  error.value = "";
  if (password.value.length < 8) {
    error.value = "Password must be at least 8 characters.";
    return;
  }
  loading.value = true;
  try {
    await auth.register({
      full_name: fullName.value,
      email: email.value,
      password: password.value,
    });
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
      <Label for="register-name">Full name</Label>
      <Input id="register-name" v-model="fullName" placeholder="Juan Dela Cruz" required />
    </div>
    <div class="space-y-2">
      <Label for="register-email">Email</Label>
      <Input id="register-email" v-model="email" type="email" placeholder="you@example.com" required />
    </div>
    <div class="space-y-2">
      <Label for="register-password">Password</Label>
      <Input
        id="register-password"
        v-model="password"
        type="password"
        placeholder="At least 8 characters"
        required
      />
    </div>
    <Button type="submit" class="w-full" :disabled="loading">
      {{ loading ? "Creating account..." : "Create account" }}
    </Button>
    <div class="relative my-5">
      <div class="absolute inset-0 flex items-center"><span class="w-full border-t border-border" /></div>
      <div class="relative flex justify-center text-xs uppercase">
        <span class="bg-card px-2 text-muted-foreground">or</span>
      </div>
    </div>
    <GoogleSignInButton :redirect="redirect" />
    <p class="text-center text-sm text-muted-foreground">
      Already registered?
      <NuxtLink to="/login" class="font-medium text-accent-foreground hover:underline">
        Sign in
      </NuxtLink>
    </p>
  </form>
</template>
