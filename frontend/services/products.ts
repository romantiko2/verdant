import type { Product } from "~/types";

export function useProductsService() {
  const { request } = useApi();
  return {
    list: () => request<{ items: Product[]; total: number }>("/products"),
    detail: (id: string) => request<Product>(`/products/${id}`),
  };
}
