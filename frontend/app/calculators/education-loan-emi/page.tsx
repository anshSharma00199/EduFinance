"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Calculator, AlertTriangle } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { ErrorState, FinancialDisclaimer } from "@/components/common";
import { api } from "@/lib/api-client";
import { formatCurrency } from "@/lib/formatters";
import { LoanCalculationResponse, AmortizationEntry } from "@/types/api";

const emiSchema = z.object({
  principal: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number").refine((v) => parseFloat(v) > 0, "Principal must be positive"),
  annual_interest_rate: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number").refine((v) => parseFloat(v) >= 0, "Rate cannot be negative"),
  tenure_months: z.coerce.number().min(1, "Tenure must be at least 1 month").max(360, "Tenure cannot exceed 360 months"),
  currency: z.string().min(1),
  moratorium_months: z.coerce.number().min(0).max(60).default(0),
  interest_during_moratorium: z.string().default("capitalized"),
});

type EMIFormData = z.infer<typeof emiSchema>;

export default function EducationLoanEMICalculatorPage() {
  const [result, setResult] = useState<LoanCalculationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showSchedule, setShowSchedule] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<z.input<typeof emiSchema>, unknown, EMIFormData>({
    resolver: zodResolver(emiSchema),
    defaultValues: {
      principal: "4000000",
      annual_interest_rate: "10",
      tenure_months: 120,
      currency: "INR",
      moratorium_months: 0,
      interest_during_moratorium: "capitalized",
    },
  });

  const onSubmit = async (data: EMIFormData) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.post<LoanCalculationResponse>("/calculations/loan", data);
      setResult(response);
      setShowSchedule(false);
    } catch (err) {
      setError(err instanceof Error?err.message: "Calculation failed. Please check your inputs.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <PageContainer>
      <div className="container-main py-8 max-w-4xl">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-neutral-900 mb-2 flex items-center gap-2">
            <Calculator className="h-8 w-8 text-primary-600" />
            Education Loan EMI Calculator
          </h1>
          <p className="text-neutral-600">
            Calculate your monthly EMI, total interest, and view the complete amortization schedule.
          </p>
        </div>

        <FinancialDisclaimer />

        <div className="grid gap-8">
          <div className="card p-6">
            <h2 className="text-lg font-semibold text-neutral-900 mb-6">Loan Parameters</h2>
            <form onChange={()=>{setResult(null);setError(null)}} onSubmit={handleSubmit(onSubmit)} className="space-y-6">
              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label htmlFor="principal" className="label">Loan Principal *</label>
                  <Input
                    id="principal"
                    type="number"
                    step="0.01"
                    {...register("principal")}
                    error={errors.principal?.message}
                    placeholder="e.g., 4000000"
                  />
                </div>
                <div>
                  <label htmlFor="annual_interest_rate" className="label">Annual Interest Rate (%) *</label>
                  <Input
                    id="annual_interest_rate"
                    type="number"
                    step="0.01"
                    {...register("annual_interest_rate")}
                    error={errors.annual_interest_rate?.message}
                    placeholder="e.g., 10.00"
                  />
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-3">
                <div>
                  <label htmlFor="tenure_months" className="label">Tenure (months) *</label>
                  <Input
                    id="tenure_months"
                    type="number"
                    {...register("tenure_months")}
                    error={errors.tenure_months?.message}
                    min={1}
                    max={360}
                  />
                </div>
                <div>
                  <label htmlFor="currency" className="label">Currency *</label>
                  <Select
                    id="currency"
                    {...register("currency")}
                    options={[
                      { value: "INR", label: "INR (₹)" },
                      { value: "USD", label: "USD ($)" },
                    ]}
                  />
                </div>
                <div>
                  <label htmlFor="moratorium_months" className="label">Moratorium Period (months)</label>
                  <Input
                    id="moratorium_months"
                    type="number"
                    {...register("moratorium_months")}
                    min={0}
                    max={60}
                  />
                </div>
              </div>

              <div>
                <label htmlFor="interest_during_moratorium" className="label">Interest During Moratorium</label>
                <Select
                  id="interest_during_moratorium"
                  {...register("interest_during_moratorium")}
                  options={[
                    { value: "capitalized", label: "Capitalized (added to principal)" },
                    { value: "simple", label: "Simple interest (paid separately)" },
                    { value: "paid", label: "Paid during study" },
                  ]}
                />
                <p className="text-xs text-neutral-500 mt-1">
                  Capitalized interest is added to principal at moratorium end. Simple interest accrues but is not capitalized.
                </p>
              </div>

              {error && <ErrorState message={error} />}

              <Button type="submit" className="w-full" disabled={loading} isLoading={loading}>
                <Calculator className="h-4 w-4 mr-2" />
                Calculate EMI
              </Button>
            </form>
          </div>

          {result && (
            <div className="card p-6 animate-fade-in">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-lg font-semibold text-neutral-900">EMI Calculation Result</h2>
                <span className="badge-primary">v{result.calculation_version}</span>
              </div>

              <div className="grid gap-4 md:grid-cols-3 mb-6">
                <div className="p-4 bg-primary-50 rounded-xl text-center">
                  <p className="text-sm text-primary-700 mb-1">Monthly EMI</p>
                  <p className="text-2xl font-bold text-primary-600">{formatCurrency(result.monthly_emi, result.currency)}</p>
                </div>
                <div className="p-4 bg-warning-50 rounded-xl text-center">
                  <p className="text-sm text-warning-700 mb-1">Total Interest</p>
                  <p className="text-2xl font-bold text-warning-600">{formatCurrency(result.total_interest, result.currency)}</p>
                </div>
                <div className="p-4 bg-neutral-50 rounded-xl text-center">
                  <p className="text-sm text-neutral-700 mb-1">Total Repayment</p>
                  <p className="text-2xl font-bold text-neutral-900">{formatCurrency(result.total_repayment, result.currency)}</p>
                </div>
              </div>

              <div className="mb-6 p-4 bg-neutral-50 rounded-lg">
                <h4 className="font-medium text-neutral-900 mb-2">Loan Summary</h4>
                <div className="grid gap-2 md:grid-cols-2 text-sm">
                  <div><span className="text-neutral-500">Principal: </span><span className="font-medium">{formatCurrency(result.principal, result.currency)}</span></div>
                  <div><span className="text-neutral-500">Annual Rate: </span><span className="font-medium">{parseFloat(result.annual_interest_rate).toFixed(2)}%</span></div>
                  <div><span className="text-neutral-500">Tenure: </span><span className="font-medium">{result.tenure_months} months</span></div>
                  <div><span className="text-neutral-500">Interest % of Principal: </span><span className="font-medium">{(parseFloat(result.total_interest) / parseFloat(result.principal) * 100).toFixed(1)}%</span></div>
                </div>
              </div>

              {result.warnings.length > 0 && (
                <div className="mb-4 p-4 bg-warning-50 border border-warning-200 rounded-lg">
                  <h4 className="font-medium text-warning-800 mb-2 flex items-center gap-1">
                    <AlertTriangle className="h-4 w-4" />
                    Important Notes
                  </h4>
                  <ul className="text-sm text-warning-700 space-y-1">
                    {result.warnings.map((w, i) => (
                      <li key={i} className="flex items-start gap-1">
                        <span className="flex-shrink-0">•</span>
                        {w}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="mb-4 flex items-center justify-between">
                <h3 className="font-medium text-neutral-900">Amortization Schedule</h3>
                <Button variant="outline" size="sm" onClick={() => setShowSchedule(!showSchedule)}>
                  {showSchedule ? "Hide Schedule" : "Show Full Schedule"}
                </Button>
              </div>

              {showSchedule && (
                <div className="overflow-x-auto max-h-96">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="bg-neutral-50">
                        <th className="px-3 py-2 text-left font-medium text-neutral-600">Month</th>
                        <th className="px-3 py-2 text-left font-medium text-neutral-600">Date</th>
                        <th className="px-3 py-2 text-right font-medium text-neutral-600">Opening Balance</th>
                        <th className="px-3 py-2 text-right font-medium text-neutral-600">Interest</th>
                        <th className="px-3 py-2 text-right font-medium text-neutral-600">Principal</th>
                        <th className="px-3 py-2 text-right font-medium text-neutral-600">EMI</th>
                        <th className="px-3 py-2 text-right font-medium text-neutral-600">Closing Balance</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.amortization_schedule.map((entry: AmortizationEntry, idx: number) => (
                        <tr key={idx} className={idx % 2 === 0 ? "bg-white" : "bg-neutral-50"}>
                          <td className="px-3 py-1.5 text-center">{entry.period}</td>
                          <td className="px-3 py-1.5 text-center">{entry.payment_date.split("T")[0]}</td>
                          <td className="px-3 py-1.5 text-right">{formatCurrency(entry.opening_balance, result.currency)}</td>
                          <td className="px-3 py-1.5 text-right">{formatCurrency(entry.interest_component, result.currency)}</td>
                          <td className="px-3 py-1.5 text-right">{formatCurrency(entry.principal_component, result.currency)}</td>
                          <td className="px-3 py-1.5 text-right">{formatCurrency(entry.emi, result.currency)}</td>
                          <td className="px-3 py-1.5 text-right">{formatCurrency(entry.closing_balance, result.currency)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              <div className="mt-6 flex gap-3">
                <Button variant="outline" onClick={() => setResult(null)}>
                  New Calculation
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>
    </PageContainer>
  );
}