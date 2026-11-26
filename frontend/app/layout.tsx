import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "FDE Enterprise AI Control Plane",
  description: "Temporal Claim-Diff RAG, Adversarial Firewall, and Multi-Tenant Observability",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
