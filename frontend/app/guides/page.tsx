import { PageContainer } from "@/components/layout/PageContainer";
import { FinancialDisclaimer } from "@/components/common";
import { GraduationCap, DollarSign, Shield, BookOpen, Calculator, TrendingUp, AlertTriangle } from "lucide-react";

const guides = [
  {
    icon: GraduationCap,
    title: "Choosing the Right US Graduate Program",
    description: "Learn how to evaluate universities, programs, and locations based on your career goals and budget.",
    topics: ["University rankings vs. program fit", "Location and cost of living", "Research vs. coursework focus", "STEM OPT eligibility"],
    readTime: "8 min",
  },
  {
    icon: DollarSign,
    title: "Understanding Education Loan Terms",
    description: "Decode the fine print of Indian education loans including interest rates, moratorium, and collateral requirements.",
    topics: ["Fixed vs. floating interest rates", "Moratorium period explained", "Collateral requirements", "Processing fees and hidden charges"],
    readTime: "10 min",
  },
  {
    icon: Calculator,
    title: "Calculating Your True Education Cost",
    description: "Beyond tuition: understand living expenses, insurance, travel, and hidden costs of studying in the US.",
    topics: ["Tuition fee structure", "Living cost breakdown by city", "Health insurance requirements", "One-time expenses (visa, travel, setup)"],
    readTime: "7 min",
  },
  {
    icon: Shield,
    title: "Financial Risk Management for Students",
    description: "Identify and mitigate key financial risks: currency fluctuations, interest rate changes, and employment uncertainty.",
    topics: ["USD/INR exchange rate risk", "Floating rate loan exposure", "Employment timeline uncertainty", "Building emergency buffers"],
    readTime: "9 min",
  },
  {
    icon: BookOpen,
    title: "Scholarship & Funding Strategies",
    description: "Maximize your funding with university scholarships, external grants, assistantships, and employer sponsorship.",
    topics: ["University-specific scholarships", "External Indian scholarships", "Research/teaching assistantships", "Employer sponsorship programs"],
    readTime: "8 min",
  },
  {
    icon: TrendingUp,
    title: "Post-Graduation Financial Planning",
    description: "Plan your loan repayment, salary negotiation, and early career financial decisions for long-term success.",
    topics: ["Loan repayment strategies", "Salary negotiation for international students", "Tax implications", "Building credit history"],
    readTime: "10 min",
  },
  {
    icon: AlertTriangle,
    title: "Common Financial Mistakes to Avoid",
    description: "Learn from common pitfalls that Indian students face when financing US graduate education.",
    topics: ["Underestimating living costs", "Ignoring currency risk", "Overborrowing", "Not reading loan terms carefully"],
    readTime: "6 min",
  },
];

export default function GuidesPage() {
  return (
    <PageContainer>
      <div className="container-main py-12">
        <div className="mb-12 text-center">
          <h1 className="text-4xl font-bold text-neutral-900 mb-4">Financial Guides</h1>
          <p className="text-lg text-neutral-600 max-w-2xl mx-auto">
            Comprehensive guides to help you make informed financial decisions for your US graduate education.
          </p>
        </div>

        <FinancialDisclaimer />

        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {guides.map((guide) => (
            <article key={guide.title} className="card p-6 hover:shadow-lg transition-shadow">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-100 text-primary-600 mb-4">
                <guide.icon className="h-6 w-6" />
              </div>
              <h3 className="text-lg font-semibold text-neutral-900 mb-2">{guide.title}</h3>
              <p className="text-neutral-600 mb-4">{guide.description}</p>
              <div className="mb-4">
                <h4 className="text-sm font-medium text-neutral-900 mb-2">Topics Covered:</h4>
                <ul className="text-sm text-neutral-600 space-y-1">
                  {guide.topics.map((topic) => (
                    <li key={topic} className="flex items-center gap-1">
                      <span className="text-primary-600">•</span>
                      {topic}
                    </li>
                  ))}
                </ul>
              </div>
              <div className="flex items-center justify-between pt-4 border-t border-neutral-200">
                <span className="text-sm text-neutral-500 flex items-center gap-1">
                  <span className="h-4 w-4" style={{ backgroundImage: 'url("data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 fill=%22none%22 viewBox=%220 0 24 24%22 stroke=%22%239ca3af%22 stroke-width=%222%22%3E%3Cpath stroke-linecap=%22round%22 stroke-linejoin=%22round%22 d=%22M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z%22/%3E%3C/svg%3E") }}></span>
                  {guide.readTime}
                </span>
                <a href="#" className="text-primary-600 hover:text-primary-700 font-medium text-sm">
                  Read Guide
                </a>
              </div>
            </article>
          ))}
        </div>

        <div className="mt-12 p-6 bg-neutral-50 rounded-xl text-center">
          <h3 className="text-xl font-semibold text-neutral-900 mb-2">Want Personalized Calculations?</h3>
          <p className="text-neutral-600 mb-4 max-w-md mx-auto">
            Use our calculators to get personalized cost estimates, loan comparisons, and repayment schedules based on your specific situation.
          </p>
          <a href="/planner" className="btn-primary inline-flex">
            Start Financial Planning
          </a>
        </div>
      </div>
    </PageContainer>
  );
}