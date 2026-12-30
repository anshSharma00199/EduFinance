import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: {
    default: "EduFinance AI - Education Financial Intelligence Platform",
    template: "%s | EduFinance AI",
  },
  description:
    "Plan your international education finances with confidence. Calculate costs, compare loans, and simulate repayment scenarios for US graduate programs.",
  keywords: [
    "education finance",
    "student loans",
    "study abroad",
    "graduate school",
    "financial planning",
    "education cost calculator",
    "loan comparison",
    "EMI calculator",
  ],
  authors: [{ name: "EduFinance AI" }],
  creator: "EduFinance AI",
  publisher: "EduFinance AI",
  robots: "index, follow",
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://edufinance.ai",
    siteName: "EduFinance AI",
    title: "EduFinance AI - Education Financial Intelligence Platform",
    description:
      "Plan your international education finances with confidence. Calculate costs, compare loans, and simulate repayment scenarios.",
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "EduFinance AI",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "EduFinance AI",
    description:
      "Plan your international education finances with confidence.",
    images: ["/og-image.png"],
  },
  verification: {
    google: "google-site-verification-code",
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#0a0a0a" },
  ],
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${inter.variable} font-sans`}>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
      </head>
      <body className="min-h-screen bg-neutral-50">{children}</body>
    </html>
  );
}