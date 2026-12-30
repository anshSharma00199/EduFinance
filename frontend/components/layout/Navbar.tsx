"use client";
import Link from "next/link";
import { GraduationCap, Calculator, Search, Menu, X } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/Button";

const navItems = [
  { href: "/universities", label: "Universities", icon: GraduationCap },
  { href: "/calculators/education-cost", label: "Cost Calculator", icon: Calculator },
  { href: "/loans", label: "Loan Comparison", icon: Search },
  { href: "/guides", label: "Guides", icon: null },
];

export function Navbar() {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 bg-white/95 backdrop-blur-sm border-b border-neutral-200">
      <nav className="container-main" aria-label="Main navigation">
        <div className="flex h-16 items-center justify-between">
          <Link href="/" className="flex items-center gap-2" aria-label="EduFinance AI Home">
            <GraduationCap className="h-8 w-8 text-primary-600" />
            <span className="font-bold text-xl text-neutral-900">EduFinance AI</span>
          </Link>

          <div className="hidden lg:flex items-center gap-6">
            {navItems.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="flex items-center gap-1.5 text-sm font-medium text-neutral-600 hover:text-primary-600 transition-colors"
              >
                {item.icon && <item.icon className="h-4 w-4" />}
                {item.label}
              </Link>
            ))}
            <Link href="/planner" className="btn-primary">
              Start Planning
            </Link>
          </div>

          <div className="lg:hidden flex items-center gap-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              aria-expanded={isMobileMenuOpen}
              aria-controls="mobile-menu"
              aria-label={isMobileMenuOpen ? "Close menu" : "Open menu"}
            >
              {isMobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </Button>
          </div>
        </div>

        <div
          id="mobile-menu" hidden={!isMobileMenuOpen}
          className={cn(
            "lg:hidden overflow-hidden transition-all duration-200",
            isMobileMenuOpen ? "max-h-96 opacity-100" : "max-h-0 opacity-0"
          )}
        >
          <div className="py-4 space-y-2 border-t border-neutral-200">
            {navItems.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="flex items-center gap-3 px-2 py-2 text-sm font-medium text-neutral-600 hover:text-primary-600 rounded-lg hover:bg-neutral-50 transition-colors"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                {item.icon && <item.icon className="h-5 w-5" />}
                {item.label}
              </Link>
            ))}
            <Link
              href="/planner"
              className="btn-primary w-full justify-center mt-2"
              onClick={() => setIsMobileMenuOpen(false)}
            >
              Start Planning
            </Link>
          </div>
        </div>
      </nav>
    </header>
  );
}

import { cn } from "@/lib/utils";