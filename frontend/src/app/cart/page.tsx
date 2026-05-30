"use client";

import { useCartStore } from "@/store/cart";
import { CartItem } from "@/components/CartItem";
import Link from "next/link";

export default function CartPage() {
  const { items, clearCart, totalPrice, totalItems } = useCartStore();

  if (items.length === 0) {
    return (
      <div className="text-center py-20">
        <p className="text-6xl mb-4">🛒</p>
        <h1 className="text-2xl font-bold text-gray-800 mb-2">Your cart is empty</h1>
        <p className="text-gray-500 mb-6">Add some products to get started</p>
        <Link
          href="/"
          className="bg-indigo-600 text-white px-6 py-3 rounded-lg hover:bg-indigo-700 transition-colors inline-block"
        >
          Browse Products
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Shopping Cart</h1>
        <button
          onClick={clearCart}
          className="text-sm text-red-400 hover:text-red-600 transition-colors"
        >
          Clear all
        </button>
      </div>

      <div className="flex flex-col gap-3 mb-6">
        {items.map((item) => (
          <CartItem key={item.product_id} item={item} />
        ))}
      </div>

      {/* Summary */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
        <div className="flex justify-between text-sm text-gray-600 mb-2">
          <span>Items ({totalItems()})</span>
          <span>${totalPrice().toFixed(2)}</span>
        </div>
        <div className="flex justify-between font-bold text-gray-900 text-lg border-t border-gray-100 pt-3 mt-3">
          <span>Total</span>
          <span className="text-indigo-600">${totalPrice().toFixed(2)}</span>
        </div>

        <Link
          href="/checkout"
          className="mt-4 w-full bg-indigo-600 text-white py-3 rounded-lg hover:bg-indigo-700 transition-colors font-medium text-center block"
        >
          Proceed to Checkout →
        </Link>
      </div>
    </div>
  );
}
