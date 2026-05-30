"use client";

import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { Suspense } from "react";

function OrderSuccessContent() {
  const params = useSearchParams();
  const orderId = params.get("order_id");
  const status = params.get("status") ?? "CONFIRMED";

  return (
    <div className="text-center py-16 max-w-lg mx-auto">
      <div className="text-7xl mb-6">🎉</div>
      <h1 className="text-3xl font-bold text-gray-900 mb-2">Order Confirmed!</h1>
      <p className="text-gray-500 mb-8">
        Your order has been placed successfully and is being processed.
      </p>

      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-6 mb-8 text-left">
        <div className="flex justify-between items-center mb-3">
          <span className="text-sm font-medium text-gray-500 uppercase tracking-wide">
            Order ID
          </span>
          <span className="inline-flex items-center gap-1.5 bg-green-50 text-green-700 border border-green-200 text-xs font-semibold px-2.5 py-1 rounded-full">
            <span className="w-1.5 h-1.5 rounded-full bg-green-500 inline-block" />
            {status}
          </span>
        </div>
        <p className="font-mono text-gray-800 text-sm break-all bg-gray-50 rounded-lg px-4 py-3">
          {orderId ?? "N/A"}
        </p>
      </div>

      <div className="flex gap-3 justify-center">
        <Link
          href="/"
          className="bg-indigo-600 text-white px-6 py-3 rounded-lg hover:bg-indigo-700 transition-colors font-medium"
        >
          Continue Shopping
        </Link>
        <Link
          href="/cart"
          className="bg-white text-gray-700 border border-gray-200 px-6 py-3 rounded-lg hover:bg-gray-50 transition-colors font-medium"
        >
          View Cart
        </Link>
      </div>
    </div>
  );
}

export default function OrderSuccessPage() {
  return (
    <Suspense fallback={<div className="text-center py-20 text-gray-400">Loading...</div>}>
      <OrderSuccessContent />
    </Suspense>
  );
}
