export interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "DELETE";
  body?: unknown;
  auth?: boolean;
}

export function useApi() {
  const config = useRuntimeConfig();
  const auth = useAuthStore();

  async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
    const base = import.meta.server ? config.apiBase : config.public.apiBase;
    const headers: Record<string, string> = {};
    if (options.body !== undefined) headers["Content-Type"] = "application/json";
    if (options.auth !== false && auth.token) {
      headers.Authorization = `Bearer ${auth.token}`;
    }
    return await $fetch<T>(`${base}${path}`, {
      method: options.method ?? "GET",
      body: options.body as Record<string, unknown> | undefined,
      headers,
    });
  }

  return { request };
}

export function apiMessage(error: unknown): string {
  const data = (error as { data?: { detail?: string } })?.data;
  return data?.detail ?? (error as Error)?.message ?? "Something went wrong";
}
