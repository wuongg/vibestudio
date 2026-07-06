import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "VibeStudio — Vibe code your own AI agents",
  description: "The meta-agent that builds other agents. Kaggle Vibe Coding Capstone 2026.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
