const GATEWAY_URL =
  process.env.NEXT_PUBLIC_GATEWAY_URL || "http://localhost:8000";

// ── Types ─────────────────────────────────────────────────────────────────────

export interface Product {
  id: string;
  name: string;
  shortDesc?: string;
  description?: string;
  skuPrefix?: string;
  brand?: { id: string; name: string };
  tags?: string[];
}

export interface ProductListResponse {
  products: Product[];
  totalCount: number;
}

export interface User {
  id: string;
  firstName?: string;
  lastName?: string;
  email?: string;
  name?: string;
}

export interface UserListResponse {
  users: User[];
}

export interface OrderItem {
  product_id: string;
  quantity: number;
  unit_price: number;
}

export interface PlaceOrderPayload {
  user_id: string;
  items: OrderItem[];
}

export interface PlaceOrderResponse {
  orderId: string;
  status: string;
}

// ── API helpers ───────────────────────────────────────────────────────────────

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${GATEWAY_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(`API error ${res.status}: ${error}`);
  }

  return res.json() as Promise<T>;
}

export const api = {
  getProducts: () => apiFetch<ProductListResponse>("/products"),
  getUsers: () => apiFetch<UserListResponse>("/users"),
  placeOrder: (payload: PlaceOrderPayload) =>
    apiFetch<PlaceOrderResponse>("/api/orders", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
