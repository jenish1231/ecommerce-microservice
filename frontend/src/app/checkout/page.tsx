"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, User } from "@/lib/api";
import { useCartStore } from "@/store/cart";

export default function CheckoutPage() {
  const router = useRouter();
  const { items, totalPrice, clearCart } = useCartStore();

  const [users, setUsers] = useState<User[]>([]);
  const [selectedUserId, setSelectedUserId] = useState<string>("");
  const [loadingUsers, setLoadingUsers] = useState(true);
  const [usersError, setUsersError] = useState<string | null>(null);
  const [placing, setPlacing] = useState(false);
  const [placeError, setPlaceError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getUsers()
      .then((data) => {
        const userList = data.users ?? [];
        setUsers(userList);
        if (userList.length > 0) {
          setSelectedUserId(userList[0].id);
        }
      })
      .catch((err) => setUsersError(err.message))
      .finally(() => setLoadingUsers(false));
  }, []);

  const getUserLabel = (u: User) => {
    if (u.firstName || u.lastName) {
      return `${u.firstName ?? ""} ${u.lastName ?? ""}`.trim();
    }
    return u.name ?? u.email ?? u.id;
  };

  const handlePlaceOrder = async () => {
    if (!selectedUserId) {
      setPlaceError("Please select a user");
      return;
    }
    if (items.length === 0) {
      setPlaceError("Your cart is empty");
      return;
    }

    setPlacing(true);
    setPlaceError(null);

    try {
      const response = await api.placeOrder({
        user_id: selectedUserId,
        items: items.map((item) => ({
          product_id: item.product_id,
          quantity: item.quantity,
          unit_price: item.unit_price,
        })),
      });

      clearCart();
      router.push(`/order-success?order_id=${response.orderId}&status=${response.status}`);
    } catch (err) {
      setPlaceError(err instanceof Error ? err.message : "Failed to place order");
    } finally {
      setPlacing(false);
    }
  };

  if (items.length === 0) {
    return (
      <div className="text-center py-20">
        <p className="text-6xl mb-4">🛒</p>
        <h1 className="text-2xl font-bold text-gray-800 mb-2">Your cart is empty</h1>
        <a href="/" className="text-indigo-600 hover:underline">
          Browse products
        </a>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Checkout</h1>

      <div className="grid gap-6">
        {/* Order Summary */}
        <section className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
          <h2 className="font-semibold text-gray-700 text-sm uppercase tracking-wide mb-4">
            Order Summary
          </h2>
          <div className="flex flex-col gap-2">
            {items.map((item) => (
              <div
                key={item.product_id}
                className="flex justify-between text-sm text-gray-700"
              >
                <span>
                  {item.name}{" "}
                  <span className="text-gray-400">× {item.quantity}</span>
                </span>
                <span className="font-medium">
                  ${(item.unit_price * item.quantity).toFixed(2)}
                </span>
              </div>
            ))}
          </div>
          <div className="border-t border-gray-100 mt-4 pt-4 flex justify-between font-bold text-gray-900">
            <span>Total</span>
            <span className="text-indigo-600">${totalPrice().toFixed(2)}</span>
          </div>
        </section>

        {/* User Selection */}
        <section className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
          <h2 className="font-semibold text-gray-700 text-sm uppercase tracking-wide mb-4">
            Customer
          </h2>

          {loadingUsers && (
            <div className="h-10 bg-gray-100 rounded-lg animate-pulse" />
          )}

          {usersError && (
            <p className="text-red-500 text-sm">
              Failed to load users: {usersError}
            </p>
          )}

          {!loadingUsers && !usersError && (
            <select
              value={selectedUserId}
              onChange={(e) => setSelectedUserId(e.target.value)}
              className="w-full border border-gray-200 rounded-lg px-3 py-2.5 text-gray-700 focus:outline-none focus:ring-2 focus:ring-indigo-300 bg-white"
            >
              {users.length === 0 && (
                <option value="">No users available</option>
              )}
              {users.map((u) => (
                <option key={u.id} value={u.id}>
                  {getUserLabel(u)}
                </option>
              ))}
            </select>
          )}
        </section>

        {/* Place Order */}
        {placeError && (
          <div className="bg-red-50 border border-red-200 rounded-lg px-4 py-3 text-red-600 text-sm">
            {placeError}
          </div>
        )}

        <button
          onClick={handlePlaceOrder}
          disabled={placing || loadingUsers}
          className="w-full bg-indigo-600 text-white py-3.5 rounded-xl font-semibold text-lg hover:bg-indigo-700 active:scale-[0.98] transition-all disabled:opacity-60 disabled:cursor-not-allowed"
        >
          {placing ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
              </svg>
              Placing order...
            </span>
          ) : (
            "Place Order"
          )}
        </button>
      </div>
    </div>
  );
}
