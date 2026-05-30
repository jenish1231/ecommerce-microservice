"use client";

import { useEffect, useState } from "react";
import { api, Product } from "@/lib/api";
import { ProductCard } from "@/components/ProductCard";
import { useCartStore } from "@/store/cart";
import Link from "next/link";

// Assign deterministic prices to products based on index
const DEMO_PRICES = [19.99, 29.99, 39.99, 49.99, 59.99, 24.99, 34.99, 44.99];

export default function HomePage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const totalItems = useCartStore((s) => s.totalItems());

  useEffect(() => {
    api
      .getProducts()
      .then((data) => setProducts(data.products ?? []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Products</h1>
          <p className="text-gray-500 mt-1">Browse our catalog and add items to your cart</p>
        </div>
        <Link
          href="/cart"
          className="relative bg-indigo-600 text-white px-5 py-2.5 rounded-lg hover:bg-indigo-700 transition-colors flex items-center gap-2"
        >
          🛒 Cart
          {totalItems > 0 && (
            <span className="bg-white text-indigo-600 text-xs font-bold rounded-full w-5 h-5 flex items-center justify-center">
              {totalItems}
            </span>
          )}
        </Link>
      </div>

      {loading && (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {[...Array(8)].map((_, i) => (
            <div key={i} className="bg-white rounded-xl border border-gray-100 p-5 animate-pulse">
              <div className="w-full h-40 bg-gray-200 rounded-lg mb-3" />
              <div className="h-4 bg-gray-200 rounded mb-2" />
              <div className="h-3 bg-gray-100 rounded w-2/3" />
            </div>
          ))}
        </div>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
          <p className="text-red-600 font-medium">Failed to load products</p>
          <p className="text-red-400 text-sm mt-1">{error}</p>
          <p className="text-gray-500 text-xs mt-3">Make sure the gateway is running on port 8000</p>
        </div>
      )}

      {!loading && !error && products.length === 0 && (
        <div className="text-center py-16 text-gray-400">
          <p className="text-5xl mb-4">📭</p>
          <p className="text-lg font-medium">No products found</p>
          <p className="text-sm mt-1">The product catalog is empty.</p>
        </div>
      )}

      {!loading && !error && products.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {products.map((product, i) => (
            <ProductCard
              key={product.id}
              product={product}
              price={DEMO_PRICES[i % DEMO_PRICES.length]}
            />
          ))}
        </div>
      )}
    </div>
  );
}
