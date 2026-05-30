import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "E-Commerce Store",
  description: "Order placement demo",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-50">
        <nav className="bg-white shadow-sm border-b border-gray-200">
          <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
            <a href="/" className="text-xl font-bold text-indigo-600">
              🛒 EComm Store
            </a>
            <div className="flex gap-6">
              <a href="/" className="text-gray-600 hover:text-indigo-600 transition-colors">
                Products
              </a>
              <a href="/cart" className="text-gray-600 hover:text-indigo-600 transition-colors">
                Cart
              </a>
              <a href="/checkout" className="text-gray-600 hover:text-indigo-600 transition-colors">
                Checkout
              </a>
            </div>
          </div>
        </nav>
        <main className="max-w-6xl mx-auto px-4 py-8">
          {children}
        </main>
      </body>
    </html>
  );
}
