"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Calculator, PiggyBank, Users, Award } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { ErrorState, FinancialDisclaimer } from "@/components/common";
import { api } from "@/lib/api-client";
import { formatCurrency } from "@/lib/formatters";
import { FundingGapResponse } from "@/types/api";

const fundingGapSchema = z.object({
  total_cost: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number").refine((v) => parseFloat(v) >= 0, "Total cost cannot be negative"),
  savings: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number").refine((v) => parseFloat(v) >= 0, "Savings cannot be negative"),
  family_contribution: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number").refine((v) => parseFloat(v) >= 0, "Family contribution cannot be negative"),
  confirmed_scholarship: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number").refine((v) => parseFloat(v) >= 0, "Scholarship cannot be negative"),
  currency: z.string().min(1),
});

type FundingGapFormData = z.infer<typeof fundingGapSchema>;

export default function FundingGapCalculatorPage() {
  const [result, setResult] = useState<FundingGapResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<FundingGapFormData>({
    resolver: zodResolver(fundingGapSchema),
    defaultValues: {
      total_cost: "5000000",
      savings: "1000000",
      family_contribution: "500000",
      confirmed_scholarship: "200000",
      currency: "INR",
    },
  });

  const totalCost = watch("total_cost");
  const savings = watch("savings");
  const family = watch("family_contribution");
  const scholarship = watch("confirmed_scholarship");

  const totalFunding = (parseFloat(totalCost || "0") - parseFloat(savings || "0") - parseFloat(family || "0") - parseFloat(scholarship || "0"));

  const onSubmit = async (data: FundingGapFormData) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.post<FundingGapResponse>("/calculations/funding-gap", data);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error?err.message: "Calculation failed. Please check your inputs.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <PageContainer>
      <div className="container-main py-8 max-w-2xl">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-neutral-900 mb-2 flex items-center gap-2">
            <Calculator className="h-8 w-8 text-primary-600" />
            Funding Gap Calculator
          </h1>
          <p className="text-neutral-600">
            Determine how much you need to borrow after accounting for your savings,
            family contributions, and confirmed scholarships.
          </p>
        </div>

        <FinancialDisclaimer />

        <div className="card p-6">
          <h2 className="text-lg font-semibold text-neutral-900 mb-6">Funding Inputs</h2>
          <form onChange={()=>{setResult(null);setError(null)}} onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            <div>
              <label htmlFor="total_cost" className="label">Total Education Cost *</label>
              <Input
                id="total_cost"
                type="number"
                step="0.01"
                {...register("total_cost")}
                error={errors.total_cost?.message}
                placeholder="e.g., 5000000"
              />
            </div>

            <div className="grid gap-4 md:grid-cols-3">
              <div>
                <label htmlFor="savings" className="label flex items-center gap-1">
                  <PiggyBank className="h-4 w-4" />
                  Personal Savings *
                </label>
                <Input
                  id="savings"
                  type="number"
                  step="0.01"
                  {...register("savings")}
                  error={errors.savings?.message}
                  placeholder="e.g., 1000000"
                />
              </div>
              <div>
                <label htmlFor="family_contribution" className="label flex items-center gap-1">
                  <Users className="h-4 w-4" />
                  Family Contribution *
                </label>
                <Input
                  id="family_contribution"
                  type="number"
                  step="0.01"
                  {...register("family_contribution")}
                  error={errors.family_contribution?.message}
                  placeholder="e.g., 500000"
                />
              </div>
              <div>
                <label htmlFor="confirmed_scholarship" className="label flex items-center gap-1">
                  <Award className="h-4 w-4" />
                  Confirmed Scholarships *
                </label>
                <Input
                  id="confirmed_scholarship"
                  type="number"
                  step="0.01"
                  {...register("confirmed_scholarship")}
                  error={errors.confirmed_scholarship?.message}
                  placeholder="e.g., 200000"
                />
              </div>
            </div>

            <div>
              <label htmlFor="currency" className="label">Currency</label>
              <select
                id="currency"
                {...register("currency")}
                className="rounded-lg border border-neutral-300 bg-white px-4 py-2.5 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
              >
                <option value="INR">INR (₹)</option>
                <option value="USD">USD ($)</option>
              </select>
            </div>

            <div className="bg-neutral-50 p-4 rounded-lg">
              <h4 className="font-medium text-neutral-900 mb-3">Live Preview</h4>
              <div className="grid gap-2 md:grid-cols-4 text-sm">
                <div><span className="text-neutral-500">Total Cost: </span><span className="font-medium">{formatCurrency(totalCost, watch("currency"))}</span></div>
                <div><span className="text-neutral-500">Total Funding: </span><span className="font-medium text-success-600">{formatCurrency(parseFloat(savings || "0") + parseFloat(family || "0") + parseFloat(scholarship || "0"), watch("currency"))}</span></div>
                <div><span className="text-neutral-500">Funding Gap: </span><span className="font-medium text-warning-600">{formatCurrency(Math.max(0, totalFunding), watch("currency"))}</span></div>
                <div><span className="text-neutral-500">Surplus: </span><span className="font-medium text-success-600">{formatCurrency(Math.max(0, -totalFunding), watch("currency"))}</span></div>
              </div>
            </div>

            {error && <ErrorState message={error} />}

            <Button type="submit" className="w-full" disabled={loading} isLoading={loading}>
              <Calculator className="h-4 w-4 mr-2" />
              Calculate Funding Gap
            </Button>
          </form>
        </div>

        {result && (
          <div className="card p-6 animate-fade-in mt-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-lg font-semibold text-neutral-900">Funding Gap Result</h2>
            </div>

            <div className="grid gap-4 md:grid-cols-2 mb-6">
              <div className="p-4 bg-primary-50 rounded-xl text-center">
                <p className="text-sm text-primary-700 mb-1">Total Education Cost</p>
                <p className="text-2xl font-bold text-primary-600">{formatCurrency(result.total_cost, result.currency)}</p>
              </div>
              <div className="p-4 bg-success-50 rounded-xl text-center">
                <p className="text-sm text-success-700 mb-1">Confirmed Funding</p>
                <p className="text-2xl font-bold text-success-600">{formatCurrency(result.confirmed_funding, result.currency)}</p>
              </div>
            </div>

            <div className="grid gap-4 md:grid-cols-2 mb-6">
              <div className="p-4 bg-warning-50 rounded-xl text-center border border-warning-200">
                <p className="text-sm text-warning-700 mb-1">Funding Gap (Loan Required)</p>
                <p className="text-2xl font-bold text-warning-600">{formatCurrency(result.funding_gap, result.currency)}</p>
              </div>
              {result.surplus !== "0.0000" && (
                <div className="p-4 bg-success-50 rounded-xl text-center border border-success-200">
                  <p className="text-sm text-success-700 mb-1">Surplus Funds</p>
                  <p className="text-2xl font-bold text-success-600">{formatCurrency(result.surplus, result.currency)}</p>
                </div>
              )}
            </div>

            <div className="border-t border-neutral-200 pt-4">
              <h4 className="font-medium text-neutral-900 mb-3">Funding Breakdown</h4>
              <div className="space-y-2">
                {result.breakdown && Object.entries(result.breakdown).map(([key, value]) => (
                  <div key={key} className="flex justify-between py-2 border-b border-neutral-100 last:border-0">
                    <span className="text-neutral-600 capitalize">{key.replace(/_/g, " ")}</span>
                    <span className="font-medium text-neutral-900">{formatCurrency(value, result.currency)}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="mt-6">
              {Number(result.funding_gap)>0&&<a className="btn-outline mr-2" href="/loans?resume=gap" onClick={()=>sessionStorage.setItem("loan-gap",JSON.stringify({amount:result.funding_gap,currency:result.currency}))}>Compare loan options</a>}
              <Button variant="primary" asChild>
                <a href="/planner?resume=funding" onClick={()=>sessionStorage.setItem("edu-funding", JSON.stringify(result))}>
                  Use funding sources in planner
                </a>
              </Button>
            </div>
          </div>
        )}
      </div>
    </PageContainer>
  );
}