import "./globals.css";
import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import type { ReactNode } from "react";

// Nunito (OFL) embutida no repo: o build não depende de rede para baixar a fonte do Google.
const nunito = localFont({ src: "./fonts/Nunito-latin.woff2", weight: "600 900", variable: "--fonte", display: "swap" });

export const metadata: Metadata = {
  title: "Python no Bolso",
  description: "Pratique lógica de Python em tempo picado, direto do celular.",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#2fb25a",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="pt-BR" className={nunito.variable}>
      <body>
        {children}
      </body>
    </html>
  );
}
