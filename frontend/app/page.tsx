import Link from "next/link";
import {
  Calculator,
  GraduationCap,
  Shield,
  TrendingUp,
  FileText,
  Search,
  ArrowRight,
  CheckCircle,
  Users,
  DollarSign,
  BarChart3,
} from "lucide-react";

const features = [
  {
    icon: Calculator,
    title: "Education Cost Calculator",
    description:
      "Calculate complete tuition and living expenses for US graduate programs using verified university data and realistic growth assumptions.",
  },
  {
    icon: DollarSign,
    title: "Funding Gap Analysis",
    description:
      "Determine exactly how much you need to borrow after accounting for savings, family contributions, and confirmed scholarships.",
  },
  {
    icon: Search,
    title: "Loan Comparison",
    description:
      "Compare verified Indian education loan products side-by-side with transparent interest rates, processing fees, and repayment terms.",
  },
  {
    icon: TrendingUp,
    title: "EMI & Amortization",
    description:
      "Calculate monthly repayments with detailed amortization schedules showing principal vs interest components over the full loan tenure.",
  },
  {
    icon: BarChart3,
    title: "ROI & Scenario Analysis",
    description:
      "Model optimistic, expected, and stress scenarios with salary assumptions, exchange rate fluctuations, and employment delays.",
  },
  {
    icon: FileText,
    title: "Professional PDF Reports",
    description:
      "Generate comprehensive financial assessment reports with all calculations, assumptions, and source references for your records.",
  },
];

const stats = [
  { value: "15+", label: "Verified Universities" },
  { value: "25+", label: "Graduate Programs" },
  { value: "5+", label: "Loan Products" },
  { value: "100%", label: "Transparent Calculations" },
];

export default function HomePage() {
  return (
    <main className="min-h-screen">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-b from-primary-50 via-white to-white py-20 lg:py-32">
        <div className="container-main">
          <div className="mx-auto max-w-3xl text-center">
            <div className="inline-flex items-center gap-2 rounded-full bg-primary-100 px-4 py-1.5 text-sm font-medium text-primary-800 mb-6">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2 w-2 bg-primary-500"></span>
              </span>
              MVP Released - Plan Your US Graduate Education Finances
            </div>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold text-neutral-900 tracking-tight mb-6">
              Plan Your <span className="text-primary-600">Education Finances</span> with Confidence
            </h1>
            <p className="text-lg sm:text-xl text-neutral-600 mb-8 max-w-2xl mx-auto">
              EduFinance AI helps Indian students understand the complete cost of US graduate education,
              compare loan options, and evaluate repayment scenarios before committing to an international degree.
            </p>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-12">
              <Link
                href="/planner"
                className="btn-primary text-base px-8 py-3 gap-2"
              >
                Start Financial Planning
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                href="/calculators/education-cost"
                className="btn-outline text-base px-8 py-3"
              >
                Calculate Education Cost
              </Link>
            </div>
            <div className="flex flex-wrap items-center justify-center gap-8 text-sm text-neutral-500">
              <span className="flex items-center gap-1.5">
                <CheckCircle className="h-4 w-4 text-success-600" />
                No registration required
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle className="h-4 w-4 text-success-600" />
                Verified data sources
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle className="h-4 w-4 text-success-600" />
                Deterministic calculations
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-16 bg-white border-y border-neutral-200">
        <div className="container-main">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
            {stats.map((stat) => (
              <div key={stat.label} className="text-center">
                <div className="text-3xl sm:text-4xl font-bold text-primary-600 mb-2">
                  {stat.value}
                </div>
                <div className="text-neutral-600">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 lg:py-28 bg-neutral-50">
        <div className="container-main">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-neutral-900 mb-4">
              Everything You Need to Plan Your Education Finances
            </h2>
            <p className="text-lg text-neutral-600 max-w-2xl mx-auto">
              From initial cost estimation to final loan repayment simulation,
              our platform covers every step of your financial planning journey.
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <article
                key={feature.title}
                className="card p-6 hover:shadow-md transition-shadow animate-fade-in"
                style={{ animationDelay: `${index * 100}ms` }}
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-100 text-primary-600 mb-4">
                  <feature.icon className="h-6 w-6" />
                </div>
                <h3 className="text-lg font-semibold text-neutral-900 mb-2">
                  {feature.title}
                </h3>
                <p className="text-neutral-600">{feature.description}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 lg:py-28 bg-white">
        <div className="container-main">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-neutral-900 mb-4">
              Your Financial Planning Journey
            </h2>
            <p className="text-lg text-neutral-600 max-w-2xl mx-auto">
              Follow our guided workflow from university selection to final report generation.
            </p>
          </div>
          <div className="grid md:grid-cols-4 gap-6">
            {[
              {
                step: 1,
                icon: GraduationCap,
                title: "Select University & Course",
                description:
                  "Browse verified US universities and graduate programs with official tuition data.",
              },
              {
                step: 2,
                icon: Calculator,
                title: "Calculate Total Costs",
                description:
                  "Input living expenses, travel, insurance, and see the complete cost in INR.",
              },
              {
                step: 3,
                icon: Users,
                title: "Analyze Funding Gap",
                description:
                  "Enter savings, family contributions, and scholarships to find your borrowing need.",
              },
              {
                step: 4,
                icon: Shield,
                title: "Compare & Simulate Loans",
                description:
                  "Compare loan products, simulate repayment, and generate your financial report.",
              },
            ].map((step) => (
              <div
                key={step.step}
                className="relative flex flex-col items-center text-center"
              >
                <div className="relative mb-6">
                  <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary-100 text-primary-600">
                    <step.icon className="h-8 w-8" />
                  </div>
                  <span className="absolute -top-2 -right-2 flex h-8 w-8 items-center justify-center rounded-full bg-primary-600 text-white text-xl font-bold">
                    {step.step}
                  </span>
                </div>
                <h3 className="text-lg font-semibold text-neutral-900 mb-2">
                  {step.title}
                </h3>
                <p className="text-neutral-600">{step.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Trust Indicators */}
      <section className="py-16 bg-neutral-50 border-y border-neutral-200">
        <div className="container-main">
          <div className="grid md:grid-cols-3 gap-8 text-center">
            <div className="p-6">
              <FileText className="h-10 w-10 mx-auto text-primary-600 mb-4" />
              <h3 className="text-lg font-semibold text-neutral-900 mb-2">
                Verified Data Sources
              </h3>
              <p className="text-neutral-600">
                All tuition fees and loan terms sourced from official university
                websites and lender documentation with citations.
              </p>
            </div>
            <div className="p-6">
              <Calculator className="h-10 w-10 mx-auto text-primary-600 mb-4" />
              <h3 className="text-lg font-semibold text-neutral-900 mb-2">
                Deterministic Calculations
              </h3>
              <p className="text-neutral-600">
                Pure Decimal-based financial engine with no floating-point
                arithmetic. Every result is reproducible and auditable.
              </p>
            </div>
            <div className="p-6">
              <Shield className="h-10 w-10 mx-auto text-primary-600 mb-4" />
              <h3 className="text-lg font-semibold text-neutral-900 mb-2">
                Transparent Assumptions
              </h3>
              <p className="text-neutral-600">
                Every calculation shows its assumptions, growth rates, exchange
                rates, and source references. No hidden formulas.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 lg:py-28 bg-primary-600">
        <div className="container-main text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
            Ready to Plan Your Education Finances?
          </h2>
          <p className="text-lg text-primary-100 mb-8 max-w-2xl mx-auto">
            Start your financial planning journey today. No registration required,
            all calculations performed server-side with verified data.
          </p>
          <Link
            href="/planner"
            className="btn bg-white text-primary-600 hover:bg-primary-50 focus:ring-white text-base px-8 py-3 gap-2"
          >
            Start Financial Planning
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-neutral-900 text-neutral-400 py-12">
        <div className="container-main">
          <div className="grid md:grid-cols-4 gap-8 mb-8">
            <div>
              <h3 className="text-white font-semibold mb-4">EduFinance AI</h3>
              <p className="text-sm">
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
          <div className="border-t border-neutral-800 pt-8 text-center text-sm">
            <p>
              © {new Date().getFullYear()} EduFinance AI. All rights reserved.
              <br />
              <span className="text-neutral-500">
                This tool provides estimates for planning purposes only. Not
                financial advice.
              </span>
            </p>
          </div>
        </div>
      </footer>
    </main>
  );
}