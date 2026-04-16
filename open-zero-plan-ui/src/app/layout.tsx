import type { Metadata } from "next";
import { Outfit } from "next/font/google";
import "./globals.css";

const outfit = Outfit({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Open Zero Plan | Business Agent Suite",
  description: "IA Local Adaptativa para la generación industrial de planes de negocio.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es">
      <body className={outfit.className}>
        <main className="main-container">
          {children}
        </main>
      </body>
    </html>
  );
}
