import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PermitFlow — بوابة المواعيد وتصاريح العبور",
  description: "منصة إدارة وفحص وحجز مواعيد MyVisit وتصاريح المنسق COGAT / Almunasseq",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ar" dir="rtl">
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased">
        {children}
      </body>
    </html>
  );
}
