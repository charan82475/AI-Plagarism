import "./globals.css";
import type { Metadata } from "next";

import { SiteHeader } from "@/components/site-header";


export const metadata: Metadata = {
  title: "VeriText",
  description: "AI detector and plagiarism scanning SaaS"
};


export default function RootLayout({
  children
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <SiteHeader />
        <main className="mx-auto min-h-screen max-w-7xl px-6 py-10">{children}</main>
      </body>
    </html>
  );
}
