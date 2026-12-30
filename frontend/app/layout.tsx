import type { Metadata, Viewport } from "next";
import "./globals.css";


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
  },
  twitter: {
    card: "summary_large_image",
    title: "EduFinance AI",
    description:
      "Plan your international education finances with confidence.",
  },
};
export const viewport: Viewport = {width:"device-width",initialScale:1,themeColor:"#ffffff"};
export default function RootLayout({children}:{children:React.ReactNode}){
  return <html lang="en" className="font-sans"><body className="min-h-screen bg-neutral-50">{children}</body></html>
}
