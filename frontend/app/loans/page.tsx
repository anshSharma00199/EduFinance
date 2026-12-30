"use client";

import { useState, useEffect } from "react";
import { Search, Filter, ChevronRight, Building2, Percent, CreditCard, Calendar, Shield } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { LoadingState, ErrorState, EmptyState, SourceDisclosure } from "@/components/common";
import { api } from "@/lib/api-client";
import { formatCurrency, formatNumber } from "@/lib/formatters";
import { LoanProduct } from "@/types/api";

export default function LoansPage() {
  const [loans, setLoans] = useState<LoanProduct[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [amount, setAmount] = useState("");
  const [currency, setCurrency] = useState("INR");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  const fetchLoans = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({
        page: page.toString(),
        page_size: "20",
      });
      if (amount) params.append("amount", amount);
      if (currency) params.append("currency", currency);

      const response = await api.get(`/loans/products?${params}`);
      setLoans(response.items);
      setTotalPages(response.pagination.total_pages);
    } catch (err) {
      setError("Failed to load loan products. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLoans();
  }, [page, amount, currency]);

  const handleFilter = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    fetchLoans();
  };

  if (loading && loans.length === 0) {
    return (
      <PageContainer>
        <div className="container-main py-12">
          <LoadingState text="Loading loan products..." />
        </div>
      </PageContainer>
    );
  }

  if (error) {
    return (
      <PageContainer>
        <div className="container-main py-12">
          <ErrorState message={error} onRetry={fetchLoans} />
        </div>
      </PageContainer>
    );
  }

  if (loans.length === 0) {
    return (
      <PageContainer>
        <div className="container-main py-12">
          <EmptyState
            title="No loan products found"
            description="Try adjusting your filters or search criteria."
            action={{ label: "Clear filters", onClick: () => { setAmount(""); setCurrency("INR"); fetchLoans(); }}}
          />
        </div>
      </PageContainer>
    );
  }

  return (
    <PageContainer>
      <div className="container-main py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-neutral-900 mb-2 flex items-center gap-2">
            <Building2 className="h-8 w-8 text-primary-600" />
            Education Loan Comparison
          </h1>
          <p className="text-neutral-600">
            Compare verified Indian education loan products side-by-side. All terms sourced from official lender documentation.
          </p>
        </div>

        <form onSubmit={handleFilter} className="card p-4 mb-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <label className="label">Loan Amount</label>
              <Input
                type="number"
                placeholder="e.g., 1000000"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
              />
            </div>
            <div>
              <label className="label">Currency</label>
              <Select
                value={currency}
                onChange={(e) => setCurrency(e.target.value)}
                options={[
                  { value: "INR", label: "INR (₹)" },
                  { value: "USD", label: "USD ($)" },
                ]}
              />
            </div>
            <div className="flex items-end gap-2">
              <Button type="submit">Filter</Button>
              {(amount || currency !== "INR") && (
                <Button type="button" variant="outline" onClick={() => { setAmount(""); setCurrency("INR"); fetchLoans(); }}>
                  Clear
                </Button>
              )}
            </div>
          </div>
        </form>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-neutral-50">
                <th className="px-4 py-3 text-left font-medium text-neutral-600">Lender</th>
                <th className="px-4 py-3 text-left font-medium text-neutral-600">Product</th>
                <th className="px-4 py-3 text-center font-medium text-neutral-600">Interest Rate</th>
                <th className="px-4 py-3 text-center font-medium text-neutral-600">Type</th>
                <th className="px-4 py-3 text-center font-medium text-neutral-600">Processing Fee</th>
                <th className="px-4 py-3 text-center font-medium text-neutral-600">Collateral</th>
                <th className="px-4 py-3 text-center font-medium text-neutral-600">Moratorium</th>
                <th className="px-4 py-3 text-center font-medium text-neutral-600">Tenure</th>
                <th className="px-4 py-3 text-center font-medium text-neutral-600">Verified</th>
                <th className="px-4 py-3 text-center font-medium text-neutral-600">Details</th>
              </tr>
            </thead>
            <tbody>
              {loans.map((loan) => (
                <tr key={loan.id} className="border-b border-neutral-100 hover:bg-neutral-50">
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <Building2 className="h-5 w-5 text-primary-600" />
                      <span className="font-medium">{loan.lender.name}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3">{loan.product_name}</td>
                  <td className="px-4 py-3 text-center">
                    {loan.latest_term && (
                      <span className="font-mono text-sm">
                        {parseFloat(loan.latest_term.interest_rate_min).toFixed(2)}% - {parseFloat(loan.latest_term.interest_rate_max).toFixed(2)}%
                      </span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-center">
                    {loan.latest_term && (
                      <span className="badge-primary capitalize">{loan.latest_term.fixed_or_floating}</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-center">
                    {loan.latest_term && formatCurrency(loan.latest_term.processing_fee, loan.currency)}
                  </td>
                  <td className="px-4 py-3 text-center">
                    {loan.latest_term?.collateral_requirement ? (
                      <Shield className="h-5 w-5 text-warning-600 mx-auto" title={loan.latest_term.collateral_requirement} />
                    ) : (
                      <span className="text-neutral-400">—</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-center">
                    {loan.latest_term && (
                      <span className="font-mono">{loan.latest_term.moratorium_months} months</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-center">
                    {loan.latest_term && (
                      <span className="font-mono">{loan.latest_term.repayment_tenure_months} months</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-center">
                    {loan.latest_term && loan.latest_term.verification_status === "verified" ? (
                      <span className="badge-success">Yes</span>
                    ) : (
                      <span className="badge-warning">No</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-center">
                    <a
                      href={`/loans/${loan.id}`}
                      className="text-primary-600 hover:text-primary-700 font-medium flex items-center justify-center gap-1"
                    >
                      View
                      <ChevronRight className="h-4 w-4" />
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {totalPages > 1 && (
          <div className="flex items-center justify-center gap-2 mt-6">
            <Button variant="outline" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page === 1}>
              Previous
            </Button>
            <span className="text-sm text-neutral-600">Page {page} of {totalPages}</span>
            <Button variant="outline" onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page === totalPages}>
              Next
            </Button>
          </div>
        )}

        <div className="mt-8 p-4 bg-neutral-50 rounded-lg">
          <h3 className="font-medium text-neutral-900 mb-2">Important Notes</h3>
          <ul className="text-sm text-neutral-600 space-y-1">
            <li>• All loan terms sourced from official lender websites and documentation as of verification date.</li>
            <li>• Interest rates are floating and linked to MCLR/RLLR. Actual rates may vary.</li>
            <li>• Processing fees include applicable taxes (GST).</li>
            <li>• Collateral requirements vary by loan amount and co-applicant profile.</li>
            <li>• Moratorium typically includes course period plus 6-12 months.</li>
            <li>• EduFinance AI is not a lender. Contact lenders directly for current terms and applications.</li>
          </ul>
        </div>
      </div>
    </PageContainer>
  );
}