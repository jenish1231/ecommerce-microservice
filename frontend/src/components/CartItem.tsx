"use client";

import { CartItem as CartItemType } from "@/store/cart";
import { useCartStore } from "@/store/cart";

interface CartItemProps {
  item: CartItemType;
}

export function CartItem({ item }: CartItemProps) {
  const { updateQuantity, removeItem } = useCartStore();

  return (
    <div className="flex items-center gap-4 bg-white rounded-lg border border-gray-100 p-4 shadow-sm">
      <div className="w-14 h-14 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-lg flex items-center justify-center flex-shrink-0">
        <span className="text-2xl">📦</span>
      </div>

      <div className="flex-1 min-w-0">
        <p className="font-medium text-gray-800 truncate">{item.name}</p>
        <p className="text-sm text-gray-500">${item.unit_price.toFixed(2)} each</p>
      </div>

      <div className="flex items-center gap-2">
        <button
          onClick={() => updateQuantity(item.product_id, item.quantity - 1)}
          className="w-7 h-7 rounded-full border border-gray-300 flex items-center justify-center text-gray-600 hover:bg-gray-100 transition-colors"
          aria-label="Decrease quantity"
        >
          −
        </button>
        <span className="w-8 text-center font-semibold text-gray-800">
          {item.quantity}
        </span>
        <button
          onClick={() => updateQuantity(item.product_id, item.quantity + 1)}
          className="w-7 h-7 rounded-full border border-gray-300 flex items-center justify-center text-gray-600 hover:bg-gray-100 transition-colors"
          aria-label="Increase quantity"
        >
          +
        </button>
      </div>

      <div className="text-right min-w-[80px]">
        <p className="font-bold text-gray-800">
          ${(item.unit_price * item.quantity).toFixed(2)}
        </p>
        <button
          onClick={() => removeItem(item.product_id)}
          className="text-xs text-red-400 hover:text-red-600 transition-colors mt-1"
          aria-label="Remove item"
        >
          Remove
        </button>
      </div>
    </div>
  );
}
