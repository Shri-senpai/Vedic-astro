import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "वैदिक ज्योतिषीय मासिक रिपोर्ट | Vedic Astrology Monthly Report",
  description: "Integrated Vedic Astrology Monthly Report Engine",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="hi" suppressHydrationWarning>
      <body className="bg-slate-50 text-slate-900 antialiased" suppressHydrationWarning>{children}</body>
    </html>
  );
}
