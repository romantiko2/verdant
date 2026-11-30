<script setup lang="ts">
import { apiMessage } from "~/composables/useApi";

const props = withDefaults(defineProps<{ redirect?: string }>(), { redirect: "/" });
const config = useRuntimeConfig();
const auth = useAuthStore();
const buttonEl = ref<HTMLElement | null>(null);
const error = ref("");
const loading = ref(false);
const clientId = computed(() => String(config.public.googleClientId || ""));
const enabled = computed(() => clientId.value.length > 0);

async function handleCredential(response: { credential: string }) {
  error.value = "";
  loading.value = true;
  try {
    await auth.google(response.credential);
    await navigateTo(props.redirect || "/");
  } catch (err) {
    error.value = apiMessage(err);
  } finally {
    loading.value = false;
  }
}

function renderButton() {
  if (!enabled.value || !window.google || !buttonEl.value) return;
  window.google.accounts.id.initialize({
    client_id: clientId.value,
    callback: handleCredential,
  });
  window.google.accounts.id.renderButton(buttonEl.value, {
    theme: "outline",
    size: "large",
    width: 280,
    text: "continue_with",
    shape: "rectangular",
  });
}

onMounted(() => {
  if (!enabled.value) return;
  if (window.google) {
    renderButton();
    return;
  }
  const script = document.createElement("script");
  script.src = "https://accounts.google.com/gsi/client";
  script.async = true;
  script.defer = true;
  script.onload = renderButton;
  document.head.appendChild(script);
});
</script>

<template>
  <div class="space-y-3">
    <Alert v-if="error" tone="error">{{ error }}</Alert>
    <div v-if="enabled" ref="buttonEl" class="flex min-h-11 w-full justify-center" />
    <div
      v-else
      class="rounded-lg border border-dashed border-border px-3 py-3 text-center text-xs text-muted-foreground"
    >
      Google sign-in is not configured. Add the client ID to `.env` to enable it.
    </div>
    <p v-if="loading" class="text-center text-xs text-muted-foreground">Signing in with Google...</p>
  </div>
</template>
