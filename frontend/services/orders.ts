import type { Order, User } from "~/types";

export function useOrdersService() {
  const { request } = useApi();
  return {
    list: () => request<{ items: Order[]; total: number }>("/orders"),
    detail: (id: string) => request<Order>(`/orders/${id}`),
    account: () => request<{ user: unknown; total_orders: number }>("/account"),
    updateProfile: (full_name: string) =>
      request<User>("/account", { method: "PATCH", body: { full_name } }),
  };
}
