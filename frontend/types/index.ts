export interface Category {
  id: string;
  name: string;
  slug: string;
}

export interface Product {
  id: string;
  name: string;
  description: string;
  price_cents: number;
  image_url: string;
  stock: number;
  is_active: boolean;
  category: Category | null;
}

export interface CartLine {
  product_id: string;
  name: string;
  image_url: string;
  unit_price_cents: number;
  quantity: number;
  line_total_cents: number;
  stock: number;
}

export interface Cart {
  items: CartLine[];
  total_cents: number;
  count: number;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  created_at?: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Payment {
  id: string;
  status: string;
  amount_cents: number;
  xendit_session_id?: string | null;
  xendit_payment_id?: string | null;
  checkout_url?: string | null;
  expires_at?: string | null;
  paid_at?: string | null;
}

export interface OrderItem {
  id: string;
  product_id?: string | null;
  name_snapshot: string;
  unit_price_cents: number;
  quantity: number;
}

export interface Order {
  id: string;
  status: string;
  total_cents: number;
  created_at: string;
  paid_at?: string | null;
  items: OrderItem[];
  payment?: Payment | null;
}

export interface CheckoutResponse {
  order: Order;
  checkout_url?: string | null;
  message?: string | null;
}

export interface ApiError {
  detail?: string;
  message?: string;
}
