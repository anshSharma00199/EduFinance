"use client";

import { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Calculator, ArrowRight, AlertTriangle } from "lucide-react";
import { PageContainer } from "@/components/layout/PageContainer";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { ErrorState, FinancialDisclaimer } from "@/components/common";

import { api } from "@/lib/api-client";
import { formatCurrency } from "@/lib/formatters";
import { EducationCostResponse } from "@/types/api";

const educationCostSchema = z.object({
  course_id: z.string().min(1,"Please select a course"),
  annual_tuition:z.string().optional(),
  monthly_living_cost:z.string().optional(),
  duration_months: z.coerce.number().min(1, "Duration must be at least 1 month").max(120, "Duration cannot exceed 120 months"),
  tuition_growth_rate: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number"),
  living_cost_growth_rate: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number"),
  accommodation_type: z.string().min(1, "Please select accommodation type"),
  display_currency: z.string().min(1),
  exchange_rate: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number"),
  exchange_rate_date: z.string().min(1, "Date is required"),
  include_emergency_reserve: z.boolean(),
  emergency_reserve_percent: z.string().regex(/^\d+(\.\d+)?$/, "Must be a valid number"),
});

type EducationCostFormData = z.infer<typeof educationCostSchema>;

export default function EducationCostCalculatorPage() {
  const [courses, setCourses] = useState<Array<{id: string; name: string; university: string;duration_months:number}>>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<EducationCostResponse | null>(null);

  const {
    register, watch,setValue,
    handleSubmit,
    formState: { errors },
  } = useForm<z.input<typeof educationCostSchema>, unknown, EducationCostFormData>({
    resolver: zodResolver(educationCostSchema),
    defaultValues: {
      duration_months: 24,
      tuition_growth_rate: "0.05",
      living_cost_growth_rate: "0.04",
      accommodation_type: "off_campus_shared",
      display_currency: "INR",
      exchange_rate: "",
      exchange_rate_date: new Date().toISOString().split("T")[0],
      include_emergency_reserve: true,
      emergency_reserve_percent: "0.05",
    },
  });

  useEffect(() => {
    let active = true;
    api.get<Array<{id:string; name:string; university:string; duration_months:number}>>("/courses")
      .then(rows => { if(active) setCourses(rows) })
      .catch(() => { if(active) setError("Failed to load courses") });
    return () => { active=false };
  }, []);

  const onSubmit = async (data: EducationCostFormData) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.post<EducationCostResponse>("/calculations/education-cost", {...data, annual_tuition:data.annual_tuition||undefined,monthly_living_cost:data.monthly_living_cost||undefined});
      setResult(response);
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
            Education Cost Calculator
          </h1>
          <p className="text-neutral-600">
            Calculate the complete cost of your US graduate education including tuition,
            living expenses, insurance, travel, and emergency reserves.
          </p>
        </div>

        <FinancialDisclaimer />

        <div className="grid gap-8">
          <div className="card p-6">
            <h2 className="text-lg font-semibold text-neutral-900 mb-6">Input Parameters</h2>
            <form onChange={()=>{setResult(null);setError(null)}} onSubmit={handleSubmit(onSubmit)} className="space-y-6">
              <div>
                <label htmlFor="course_id" className="label">Course *</label>
                <Select
                  id="course_id"
                  {...register("course_id",{onChange:e=>{
                    const selected=courses.find(c=>c.id===e.target.value);
                    if(selected)setValue("duration_months",selected.duration_months);
                    setValue("annual_tuition","");setValue("monthly_living_cost","");
                  }})}
                  placeholder="Select a course"
                  options={courses.map((c) => ({ value: c.id, label: c.name }))}
                  error={errors.course_id?.message}
                />
              </div>

              <Input type="number" min="0.01" step="0.01" label="Annual tuition (USD)" hint="Required without current verified tuition." {...register("annual_tuition")}/>
              <Input type="number" min="0.01" step="0.01" label="Monthly living expenses (USD)" hint="Include rent and other living costs. Required without a current estimate." {...register("monthly_living_cost")}/>
              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label htmlFor="duration_months" className="label">Study Duration (months) *</label>
                  <Input
                    id="duration_months"
                    type="number"
                    {...register("duration_months")}
                    error={errors.duration_months?.message}
                    min={1}
                    max={120}
                  />
                </div>
                <div>
                  <label htmlFor="accommodation_type" className="label">Accommodation Type *</label>
                  <Select
                    id="accommodation_type"
                    {...register("accommodation_type")}
                    placeholder="Select accommodation type"
                    options={[
                      { value: "on_campus", label: "On-Campus Housing" },
                      { value: "off_campus_shared", label: "Off-Campus Shared" },
                      { value: "off_campus_private", label: "Off-Campus Private" },
                      { value: "homestay", label: "Homestay" },
                    ]}
                    error={errors.accommodation_type?.message}
                  />
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label htmlFor="tuition_growth_rate" className="label">Annual Tuition Growth Rate *</label>
                  <div className="relative">
                    <span className="absolute right-3 top-1/2 -translate-y-1/2 text-neutral-400">× 100%</span>
                    <Input
                      id="tuition_growth_rate"
                      type="number"
                      step="0.001"
                      {...register("tuition_growth_rate")}
                      placeholder="e.g., 0.05 for 5%"
                      error={errors.tuition_growth_rate?.message}
                    />
                  </div>
                  <p className="text-xs text-neutral-500 mt-1">Enter as decimal (0.05 = 5% annually)</p>
                </div>
                <div>
                  <label htmlFor="living_cost_growth_rate" className="label">Annual Living Cost Inflation *</label>
                  <div className="relative">
                    <span className="absolute right-3 top-1/2 -translate-y-1/2 text-neutral-400">× 100%</span>
                    <Input
                      id="living_cost_growth_rate"
                      type="number"
                      step="0.001"
                      {...register("living_cost_growth_rate")}
                      placeholder="e.g., 0.04 for 4%"
                      error={errors.living_cost_growth_rate?.message}
                    />
                  </div>
                  <p className="text-xs text-neutral-500 mt-1">Enter as decimal (0.04 = 4% annually)</p>
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label htmlFor="display_currency" className="label">Display Currency *</label>
                  <Select
                    id="display_currency"
                    {...register("display_currency",{onChange:e=>setValue("exchange_rate",e.target.value==="USD"?"1":"")})}
                    options={[
                      { value: "INR", label: "INR (₹)" },
                      { value: "USD", label: "USD ($)" },
                    ]}
                  />
                </div>
                <div>
                  <label htmlFor="exchange_rate" className="label">{watch("display_currency")==="USD"?"USD to USD":"INR per USD *"}</label>
                  <Input
                    id="exchange_rate" readOnly={watch("display_currency")==="USD"}
                    type="number"
                    step="0.01"
                    {...register("exchange_rate")}
                    error={errors.exchange_rate?.message}
                    placeholder="e.g., 83.00"
                  />
                </div>
              </div>

              <div>
                <label htmlFor="exchange_rate_date" className="label">Exchange Rate Date *</label>
                <Input
                  id="exchange_rate_date"
                  type="date"
                  {...register("exchange_rate_date")}
                  error={errors.exchange_rate_date?.message}
                  max={new Date().toISOString().split("T")[0]}
                />
              </div>

              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="include_emergency_reserve"
                  {...register("include_emergency_reserve")}
                  className="h-4 w-4 rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
                />
                <label htmlFor="include_emergency_reserve" className="text-sm text-neutral-700 cursor-pointer">
                  Include Emergency Reserve
                </label>
              </div>

              <div>
                <label htmlFor="emergency_reserve_percent" className="label">Emergency Reserve %</label>
                <div className="relative">
                  <span className="absolute right-3 top-1/2 -translate-y-1/2 text-neutral-400">%</span>
                  <Input
                    id="emergency_reserve_percent"
                    type="number"
                    step="0.001"
                    {...register("emergency_reserve_percent")}
                    placeholder="e.g., 0.05 for 5%"
                    error={errors.emergency_reserve_percent?.message}
                  />
                </div>
                <p className="text-xs text-neutral-500 mt-1">Enter as decimal (0.05 = 5% of subtotal)</p>
              </div>

              {error && <ErrorState message={error} />}
              
              <Button type="submit" className="w-full" disabled={loading} isLoading={loading}>
                <Calculator className="h-4 w-4 mr-2" />
                Calculate Total Cost
              </Button>
            </form>
          </div>

          {result && (
            <div className="card p-6 animate-fade-in">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-lg font-semibold text-neutral-900">Calculation Result</h2>
                <span className="badge-primary">v{result.calculation_version}</span>
              </div>

              <div className="text-center py-6 bg-neutral-50 rounded-xl mb-6">
                <p className="text-sm text-neutral-500 mb-1">Total Estimated Cost</p>
                <p className="text-4xl font-bold text-primary-600">
                  {formatCurrency(result.total_cost, result.currency)}
                </p>
                <p className="text-sm text-neutral-500 mt-1">
                  ({result.destination_currency} at 1 {result.destination_currency} = {result.exchange_rate.rate} {result.currency})
                </p>
              </div>

              <div className="mb-6">
                <h3 className="font-medium text-neutral-900 mb-3">Cost Breakdown</h3>
                <div className="space-y-2 max-h-64 overflow-y-auto">
                  {result.cost_breakdown.map((item, idx) => (
                    <div key={idx} className="flex justify-between py-2 border-b border-neutral-100 last:border-0">
                      <span className="text-neutral-600 capitalize">{item.category.replace(/_/g, " ")}</span>
                      <span className="font-medium text-neutral-900">
                        {formatCurrency(item.converted_amount, result.currency)}
                      </span>
                    </div>
                  ))}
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

              <div className="border-t border-neutral-200 pt-4">
                <h4 className="font-medium text-neutral-900 mb-2">Key Assumptions</h4>
                <ul className="text-sm text-neutral-600 space-y-1">
                  {result.assumptions.map((a, i) => (
                    <li key={i} className="flex items-start gap-1">
                      <span className="flex-shrink-0">•</span>
                      {a}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="mt-6 flex gap-3">
                <Button variant="primary" asChild>
                  <a href="/planner?resume=cost" onClick={()=>sessionStorage.setItem("edu-cost", JSON.stringify(result))}>
                    Continue to Funding Analysis
                    <ArrowRight className="h-4 w-4 ml-2" />
                  </a>
                </Button>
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