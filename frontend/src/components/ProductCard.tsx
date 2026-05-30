"use client";

import { Product } from "@/lib/api";
import { useCartStore } from "@/store/cart";

interface ProductCardProps {
  product: Product;
  price?: number;
}

export function ProductCard({ product, price = 29.99 }: ProductCardProps) {
  const addItem = useCartStore((s) => s.addItem);

  const handleAddToCart = () => {
    addItem({
      product_id: product.id,
      name: product.name,
      unit_price: price,
      quantity: 1,
    });
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-5 flex flex-col gap-3 hover:shadow-md transition-shadow">
      {/* Placeholder image */}
      <div className="w-full h-40 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-lg flex items-center justify-center">
        <span className="text-4xl">📦</span>
      </div>

      <div className="flex-1">
        <h3 className="font-semibold text-gray-800 text-sm leading-snug line-clamp-2">
          {product.name}
        </h3>
        {product.brand && (
          <p className="text-xs text-gray-400 mt-1">{product.brand.name}</p>
        )}
        {product.shortDesc && (
          <p className="text-xs text-gray-500 mt-1 line-clamp-2">
            {product.shortDesc}
          </p>
        )}
      </div>

      <div className="flex items-center justify-between mt-auto">
        <span className="text-lg font-bold text-indigo-600">
          ${price.toFixed(2)}
        </span>
        <button
          onClick={handleAddToCart}
          className="bg-indigo-600 text-white text-sm px-4 py-2 rounded-lg hover:bg-indigo-700 active:scale-95 transition-all"
        >
          Add to Cart
        </button>
      </div>
    </div>
  );
}
