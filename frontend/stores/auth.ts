import { defineStore } from "pinia";
import type { TokenResponse, User } from "~/types";

const TOKEN_KEY = "verdant_token";
const USER_KEY = "verdant_user";

interface Credentials {
  email: string;
  password: string;
}

export const useAuthStore = defineStore("auth", () => {
  const token = ref<string | null>(null);
  const user = ref<User | null>(null);
  const isAuthenticated = computed(() => Boolean(token.value));
  const config = useRuntimeConfig();

  function hydrate() {
    if (!import.meta.client) return;
    token.value = localStorage.getItem(TOKEN_KEY);
    const saved = localStorage.getItem(USER_KEY);
    if (saved) user.value = JSON.parse(saved) as User;
  }

  function persist(data: TokenResponse) {
    token.value = data.access_token;
    user.value = data.user;
    if (!import.meta.client) return;
    localStorage.setItem(TOKEN_KEY, data.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
  }

  async function register(payload: Credentials & { full_name: string }) {
    const data = await $fetch<TokenResponse>(`${config.public.apiBase}/auth/register`, {
      method: "POST",
      body: payload,
    });
    persist(data);
  }

  async function login(payload: Credentials) {
    const data = await $fetch<TokenResponse>(`${config.public.apiBase}/auth/login`, {
      method: "POST",
      body: payload,
    });
    persist(data);
  }

  async function google(idToken: string) {
    const data = await $fetch<TokenResponse>(`${config.public.apiBase}/auth/google`, {
      method: "POST",
      body: { id_token: idToken },
    });
    persist(data);
  }

  function setUser(next: User) {
    user.value = next;
    if (import.meta.client) localStorage.setItem(USER_KEY, JSON.stringify(next));
  }

  function logout() {
    token.value = null;
    user.value = null;
    if (import.meta.client) {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
    }
  }

  return { token, user, isAuthenticated, hydrate, register, login, google, setUser, logout };
});
