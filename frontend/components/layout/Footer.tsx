import Link from "next/link";
import { GraduationCap } from "lucide-react";

export function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-neutral-900 text-neutral-400">
      <div className="container-main py-12">
        <div className="grid md:grid-cols-4 gap-8 mb-8">
          <div>
            <Link href="/" className="flex items-center gap-2 mb-4" aria-label="EduFinance AI Home">
              <GraduationCap className="h-8 w-8 text-primary-400" />
              <span className="font-bold text-xl text-white">EduFinance AI</span>
            </Link>
            <p className="text-sm text-neutral-500 max-w-xs">
              Helping Indian students make informed financial decisions for
              US graduate education.
            </p>
          </div>
          <div>
            <h4 className="text-white font-medium mb-4">Calculators</h4>
            <ul className="space-y-2 text-sm">
              <li>
                <Link
                  href="/calculators/education-cost"
                  className="hover:text-white transition-colors"
                >
                  Education Cost Calculator
                </Link>
              </li>
              <li>
                <Link
                  href="/calculators/education-loan-emi"
                  className="hover:text-white transition-colors"
                >
                  Loan EMI Calculator
                </Link>
              </li>
              <li>
                <Link
                  href="/calculators/funding-gap"
                  className="hover:text-white transition-colors"
                >
                  Funding Gap Calculator
                </Link>
              </li>
            </ul>
          </div>
          <div>
            <h4 className="text-white font-medium mb-4">Resources</h4>
            <ul className="space-y-2 text-sm">
              <li>
                <Link
                  href="/universities"
                  className="hover:text-white transition-colors"
                >
                  University Directory
                </Link>
              </li>
              <li>
                <Link
                  href="/loans"
                  className="hover:text-white transition-colors"
                >
                  Loan Comparison
                </Link>
              </li>
              <li>
                <Link
                  href="/guides"
                  className="hover:text-white transition-colors"
                >
                  Financial Guides
                </Link>
              </li>
            </ul>
          </div>
          <div>
            <h4 className="text-white font-medium mb-4">Legal</h4>
            <ul className="space-y-2 text-sm">
              <li>
                <Link
                  href="/privacy"
                  className="hover:text-white transition-colors"
                >
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link
                  href="/terms"
                  className="hover:text-white transition-colors"
                >
                  Terms of Service
                </Link>
              </li>
              <li>
                <Link
                  href="/disclaimer"
                  className="hover:text-white transition-colors"
                >
                  Financial Disclaimer
                </Link>
              </li>
            </ul>
          </div>
        </div>
        <div className="border-t border-neutral-800 pt-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <p className="text-sm text-neutral-500 text-center md:text-left">
              © {currentYear} EduFinance AI. All rights reserved.
            </p>
            <p className="text-xs text-neutral-600 text-center md:text-right">
              This tool provides estimates for planning purposes only. Not
              financial advice. Consult a qualified advisor before making
              financial decisions.
            </p>
          </div>
        </div>
      </div>
    </footer>
  );
}