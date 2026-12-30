import { cn } from "@/lib/utils";
import { AlertTriangle, Info } from "lucide-react";

interface DisclaimerProps {
  children?: React.ReactNode;
  className?: string;
  variant?: "default" | "financial" | "calculation" | "loan" | "report";
}

const disclaimers = {
  default: (
    <p className="text-sm text-neutral-600">
      This tool provides estimates for planning purposes only and does not
      constitute financial advice. Please consult with a qualified financial
      advisor before making any financial decisions.
    </p>
  ),
  financial: (
    <div className="space-y-2 text-sm text-neutral-600">
      <p>
        <strong>Important:</strong> All calculations are estimates based on the
        assumptions and data you provide. Actual costs, loan terms, and
        repayment amounts may differ significantly.
      </p>
      <p>
        Exchange rates, tuition fees, living costs, and loan interest rates are
        subject to change. EduFinance AI does not guarantee the accuracy of
        third-party data or future projections.
      </p>
    </div>
  ),
  calculation: (
    <div className="space-y-2 text-sm text-neutral-600">
      <p>
        Calculations use deterministic formulas with Decimal arithmetic for
        precision. Results depend entirely on input assumptions including growth
        rates, exchange rates, and duration.
      </p>
      <p>
        Tuition and living cost projections apply compound growth assumptions
        which may not reflect actual institutional policies or economic
        conditions.
      </p>
    </div>
  ),
  loan: (
    <div className="space-y-2 text-sm text-neutral-600">
      <p>
        <strong>Loan Disclaimer:</strong> Loan terms shown are based on publicly
        available information from lender websites and documentation as of the
        verification date. Terms may have changed.
      </p>
      <p>
        EduFinance AI is not a lender, broker, or financial advisor. We do not
        guarantee loan approval, interest rates, or eligibility. Contact lenders
        directly for current terms and application processes.
      </p>
      <p>
        Interest during moratorium periods may be capitalized differently by
        each lender. Verify the exact capitalization method with your lender.
      </p>
    </div>
  ),
  report: (
    <div className="space-y-2 text-sm text-neutral-600">
      <p>
        This report is generated for informational and planning purposes only.
        It does not constitute a loan offer, financial advice, or guarantee of
        any financial outcome.
      </p>
      <p>
        All figures are based on the assumptions documented in this report.
        Changes to any assumption will affect the results. Verify all data with
        official sources before making financial commitments.
      </p>
    </div>
  ),
};

export function Disclaimer({
  children,
  className,
  variant = "default",
}: DisclaimerProps) {
  return (
    <div
      className={cn(
        "flex gap-3 p-4 bg-neutral-50 border border-neutral-200 rounded-lg",
        className
      )}
      role="note"
    >
      <Info className="h-5 w-5 text-neutral-500 flex-shrink-0 mt-0.5" />
      <div className="flex-1">
        {children || disclaimers[variant]}
      </div>
    </div>
  );
}

export function FinancialDisclaimer({ className }: { className?: string }) {
  return (
    <Disclaimer variant="financial" className={className} />
  );
}

export function CalculationDisclaimer({ className }: { className?: string }) {
  return (
    <Disclaimer variant="calculation" className={className} />
  );
}

export function LoanDisclaimer({ className }: { className?: string }) {
  return (
    <Disclaimer variant="loan" className={className} />
  );
}

export function ReportDisclaimer({ className }: { className?: string }) {
  return (
    <Disclaimer variant="report" className={className} />
  );
}