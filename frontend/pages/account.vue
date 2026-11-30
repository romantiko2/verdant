<script setup lang="ts">
import { LogOut, UserRound } from "lucide-vue-next";
import { apiMessage } from "~/composables/useApi";
import type { User } from "~/types";

definePageMeta({ middleware: "auth" });

const auth = useAuthStore();
const account = useOrdersService();
const name = ref(auth.user?.full_name ?? "");
const message = ref("");
const error = ref("");
const saving = ref(false);

const { data, refresh } = await useAsyncData("account", () => account.account(), {
  server: false,
});

watch(
  data,
  (value) => {
    if (value?.user) name.value = (value.user as User).full_name;
  },
  { immediate: true },
);

async function save() {
  saving.value = true;
  message.value = "";
  error.value = "";
  try {
    const user = await account.updateProfile(name.value);
    auth.setUser(user);
    message.value = "Profile updated.";
    await refresh();
  } catch (err) {
    error.value = apiMessage(err);
  } finally {
    saving.value = false;
  }
}

function logout() {
  auth.logout();
  navigateTo("/");
}
</script>

<template>
  <div class="mx-auto max-w-2xl px-4 py-12 sm:px-6">
    <h1 class="text-3xl font-semibold">Your account</h1>
    <p class="mt-1 text-sm text-muted-foreground">Manage your profile and orders.</p>

    <div class="mt-8 space-y-6">
      <Card class="p-6">
        <CardHeader class="px-0 pt-0">
          <CardTitle class="flex items-center gap-2">
            <UserRound :size="19" class="text-primary" />
            Profile
          </CardTitle>
          <CardDescription>{{ auth.user?.email }}</CardDescription>
        </CardHeader>
        <CardContent class="space-y-4 px-0">
          <Alert v-if="message" tone="success">{{ message }}</Alert>
          <Alert v-if="error" tone="error">{{ error }}</Alert>
          <div class="space-y-2">
            <Label for="account-name">Full name</Label>
            <Input id="account-name" v-model="name" />
          </div>
          <Button :disabled="saving || !name.trim()" @click="save">
            {{ saving ? "Saving..." : "Save changes" }}
          </Button>
        </CardContent>
      </Card>

      <Card class="flex flex-wrap items-center justify-between gap-4 p-6">
        <div>
          <p class="font-medium">{{ data?.total_orders ?? 0 }} orders placed</p>
          <p class="text-sm text-muted-foreground">View your order history and payment status.</p>
        </div>
        <div class="flex gap-2">
          <Button as-child variant="outline">
            <NuxtLink to="/orders">View orders</NuxtLink>
          </Button>
          <Button variant="ghost" @click="logout">
            <LogOut :size="16" />
            Sign out
          </Button>
        </div>
      </Card>
    </div>
  </div>
</template>
