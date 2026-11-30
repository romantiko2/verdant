import type { CartLine, CheckoutResponse, Payment } from "~/types";

export function usePaymentsService() {
  const { request } = useApi();
  return {
    checkout: (items: CartLine[]) =>
      request<CheckoutResponse>("/checkout", {
        method: "POST",
        body: {
          items: items.map((item) => ({
            product_id: item.product_id,
            quantity: item.quantity,
          })),
        },
      }),
    status: (orderId: string) => request<Payment>(`/payments/${orderId}`),
    sync: (orderId: string) =>
      request<Payment>(`/payments/${orderId}/sync`, { method: "POST" }),
    cancel: (orderId: string) =>
      request<Payment>(`/payments/${orderId}/cancel`, { method: "POST" }),
  };
}
