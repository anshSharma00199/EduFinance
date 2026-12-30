"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import { ChevronRight, Building2, Shield } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { LoadingState, ErrorState, EmptyState } from "@/components/common";
import { api } from "@/lib/api-client";
import { formatCurrency } from "@/lib/formatters";
import { LoanProduct } from "@/types/api";

export default function LoansPage() {
  const [loans, setLoans] = useState<LoanProduct[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [amount, setAmount] = useState("");
  const [currency, setCurrency] = useState("INR");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  useEffect(()=>{
   if(new URLSearchParams(location.search).get("resume")!=="gap")return;
   const stored=sessionStorage.getItem("loan-gap");
   if(stored){
     const gap=JSON.parse(stored);
     setAmount(gap.amount);setCurrency(gap.currency);sessionStorage.removeItem("loan-gap");
   }
  },[]);
  const serial=useRef(0);
  const fetchLoans = useCallback(async () => {
    const current=++serial.current;
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({
        page: page.toString(),
        page_size: "20",
      });
      if (amount) params.append("amount", amount);
      if (currency) params.append("currency", currency);

      const response = await api.get<import("@/types/api").PaginatedResponse<LoanProduct>>(`/loans/products?${params}`);
      if(current!==serial.current)return;
      setLoans(response.items);
      setTotalPages(response.pagination.total_pages);
    } catch {
      if(current!==serial.current)return;
      setError("Failed to load loan products. Please try again.");
    } finally {
      if(current===serial.current)setLoading(false);
    }
  },[page, amount, currency]);

  useEffect(() => {
    fetchLoans();
  }, [fetchLoans]);

  const handleFilter = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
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

  return (
    <PageContainer>
      <div className="container-main py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-neutral-900 mb-2 flex items-center gap-2">
            <Building2 className="h-8 w-8 text-primary-600" />
            Education Loan Comparison
          </h1>
          <p className="text-neutral-600">
            Indicative terms from sample data. Confirm current rates and conditions with the lender.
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
                step="any" min="0" onChange={(e) => {setAmount(e.target.value);setPage(1)}}
              />
            </div>
            <div>
              <label className="label">Currency</label>
              <Select
                value={currency}
                onChange={(e) => {setCurrency(e.target.value);setPage(1)}}
                options={[
                  { value: "INR", label: "INR (₹)" },
                  { value: "USD", label: "USD ($)" },
                ]}
              />
            </div>
            <div className="flex items-end gap-2">
              <Button type="submit">Filter</Button>
              {(amount || currency !== "INR") && (
                <Button type="button" variant="outline" onClick={() => { setAmount(""); setCurrency("INR");setPage(1); }}>
                  Clear
                </Button>
              )}
            </div>
          </div>
        </form>

        {!loans.length && <EmptyState title="No matching loans" description="Change the currency or amount to try again."/>}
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
                      <Shield className="h-5 w-5 text-warning-600 mx-auto" aria-label={loan.latest_term.collateral_requirement} />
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
            <li>• Check the lender’s current fee schedule before applying.</li>
            <li>• Interest rates are floating and linked to MCLR/RLLR. Actual rates may vary.</li>
            <li>• Ask whether the quoted fee includes taxes.</li>
            <li>• Collateral requirements vary by loan amount and co-applicant profile.</li>
            <li>• Moratorium typically includes course period plus 6-12 months.</li>
            <li>• EduFinance AI is not a lender. Contact lenders directly for current terms and applications.</li>
          </ul>
        </div>
      </div>
    </PageContainer>
  );
}