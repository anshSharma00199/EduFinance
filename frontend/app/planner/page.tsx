"use client";

import { useState, useEffect, FormEvent } from "react";
import { PageContainer } from "@/components/layout/PageContainer";
import {
  PlannerStepper,
  PLANNER_STEPS,
} from "@/components/layout/PlannerStepper";
import { FinancialDisclaimer } from "@/components/common";
import { api, API_BASE_URL } from "@/lib/api-client";
import { universities, programs } from "@/lib/catalog";
import { formatCurrency } from "@/lib/formatters";
import type {
  University,
  Course,
  EducationCostResponse,
  FundingGapResponse,
  LoanProduct,
  PaginatedResponse,
  LoanCalculationResponse,
  ROICalculationResponse,
  ScenarioSimulationResponse,
  ReportResponse,
} from "@/types/api";

const adjustments = {
  optimistic: {
    tuition_growth_adjustment: "-0.02",
    living_cost_adjustment: "-0.01",
    salary_adjustment: "0.15",
    employment_delay_months: -3,
    fx_rate_adjustment: "-0.05",
    interest_rate_adjustment: "-0.01",
  },
  expected: {
    tuition_growth_adjustment: "0",
    living_cost_adjustment: "0",
    salary_adjustment: "0",
    employment_delay_months: 0,
    fx_rate_adjustment: "0",
    interest_rate_adjustment: "0",
  },
  stress: {
    tuition_growth_adjustment: "0.05",
    living_cost_adjustment: "0.04",
    salary_adjustment: "-0.20",
    employment_delay_months: 6,
    fx_rate_adjustment: "0.10",
    interest_rate_adjustment: "0.02",
  },
};
const actions = [
  "Continue to costs",
  "Calculate education cost",
  "Calculate funding gap",
  "Calculate repayment",
  "Continue to ROI",
  "Calculate ROI and scenarios",
  "Generate PDF report",
];
type Fields = Record<string, string>;
const message = (e: unknown) =>
  e instanceof Error ? e.message : "Request failed. Please retry.";

export default function PlannerPage() {
  const [step, move] = useState(0);
  const [fields, set] = useState<Fields>({
    display_currency: "INR",
    tuition_growth_rate: "0.05",
    living_cost_growth_rate: "0.04",
    emergency_reserve_percent: "0.05",
    accommodation_type: "off_campus_shared",
    exchange_rate_date: new Date().toISOString().slice(0, 10),
    savings: "0",
    family_contribution: "0",
    confirmed_scholarship: "0",
    tenure_months: "120",
    moratorium_months: "0",
    interest_during_moratorium: "capitalized",
    employment_delay_months: "0",
  });
  const [catalog, setCatalog] = useState<University[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [cost, setCost] = useState<EducationCostResponse>();
  const [funding, setFunding] = useState<FundingGapResponse>();
  const [products, setProducts] = useState<LoanProduct[]>([]);
  const [loan, setLoan] = useState<LoanCalculationResponse>();
  const [roi, setROI] = useState<ROICalculationResponse>();
  const [scenarios, setScenarios] = useState<ScenarioSimulationResponse>();
  const [report, setReport] = useState<ReportResponse>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const currency = cost?.currency || fields.display_currency;
  const money = (n: string) => formatCurrency(n, currency);
  const debt = Number(funding?.funding_gap) > 0;
  const update = (values: Fields) => set((prev) => ({ ...prev, ...values }));

  useEffect(() => {
    let active = true;
    const params = new URLSearchParams(location.search);
    async function initialize() {
      const rows = await universities();
      if (!active) return;
      setCatalog(rows);
      const resume = params.get("resume");
      if (resume === "cost" && sessionStorage.getItem("edu-cost")) {
        const result: EducationCostResponse = JSON.parse(
          sessionStorage.getItem("edu-cost")!,
        );
        const inputs = result.request_inputs;
        const uni = await api.get<{ university_id: string }>(
          "/courses/" + result.course_id,
        );
        if (!active) return;
        update({
          ...Object.fromEntries(
            Object.entries(inputs).map(([k, v]) => [k, String(v ?? "")]),
          ),
          university: uni.university_id,
          emergency_reserve_percent: inputs.include_emergency_reserve
            ? inputs.emergency_reserve_percent
            : "0",
        });
        setCost(result);
        move(2);
        sessionStorage.removeItem("edu-cost");
      } else if (
        resume === "funding" &&
        sessionStorage.getItem("edu-funding")
      ) {
        const result: FundingGapResponse = JSON.parse(
          sessionStorage.getItem("edu-funding")!,
        );
        const b = result.breakdown;
        update({
          savings: b.savings,
          family_contribution: b.family_contribution,
          confirmed_scholarship: b.confirmed_scholarships,
          display_currency: result.currency,
        });
        sessionStorage.removeItem("edu-funding");
      } else if (params.has("university")) {
        update({
          university: params.get("university") || "",
          course_id: params.get("course") || "",
        });
      }
    }
    initialize().catch((e) => {
      if (active) setError(message(e));
    });
    return () => {
      active = false;
    };
  }, []);
  useEffect(() => {
    let active = true;
    setCourses([]);
    if (fields.university)
      programs(fields.university)
        .then((res) => {
          if (active) setCourses(res.courses);
        })
        .catch((e) => {
          if (active) setError(message(e));
        });
    return () => {
      active = false;
    };
  }, [fields.university]);

  function go(index: number) {
    setError("");
    move(index);
    window.scrollTo(0, 0);
  }
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (busy) return;
    setBusy(true);
    setError("");
    const f = fields;
    try {
      if (step === 0) {
        const course = courses.find((c) => c.id === f.course_id);
        if (!course) throw Error("Choose an available course.");
        update({
          duration_months: f.duration_months || String(course.duration_months),
        });
        setCost(undefined);
      } else if (step === 1) {
        const result = await api.post<EducationCostResponse>(
          "/calculations/education-cost",
          {
            course_id: f.course_id,
            duration_months: Number(f.duration_months),
            annual_tuition: f.annual_tuition || undefined,
            monthly_living_cost: f.monthly_living_cost || undefined,
            accommodation_type: f.accommodation_type,
            tuition_growth_rate: f.tuition_growth_rate,
            living_cost_growth_rate: f.living_cost_growth_rate,
            display_currency: f.display_currency,
            exchange_rate: f.display_currency === "USD" ? "1" : f.exchange_rate,
            exchange_rate_date: f.exchange_rate_date,
            emergency_reserve_percent: f.emergency_reserve_percent,
          },
        );
        setCost(result);
        setFunding(undefined);
      } else if (step === 2 && cost) {
        const result = await api.post<FundingGapResponse>(
          "/calculations/funding-gap",
          {
            total_cost: cost.total_cost,
            currency,
            savings: f.savings,
            family_contribution: f.family_contribution,
            confirmed_scholarship: f.confirmed_scholarship,
          },
        );
        setFunding(result);
        setLoan(undefined);
        if (!Number(result.funding_gap)) {
          update({ product: "" });
          go(5);
          return;
        }
        const list = await api.get<PaginatedResponse<LoanProduct>>(
          "/loans/products?amount=" +
            result.funding_gap +
            "&currency=" +
            currency,
        );
        setProducts(list.items);
        if (!list.items.some((p) => p.id === f.product))
          update({ product: "" });
      } else if (step === 3 && funding) {
        setLoan(
          await api.post<LoanCalculationResponse>("/calculations/loan", {
            principal: funding.funding_gap,
            annual_interest_rate: f.annual_interest_rate,
            tenure_months: Number(f.tenure_months),
            currency,
            moratorium_months: Number(f.moratorium_months),
            interest_during_moratorium: f.interest_during_moratorium,
          }),
        );
      } else if (step === 5 && cost && funding) {
        const inputs = {
          education_cost: cost.total_cost,
          loan_amount: funding.funding_gap,
          annual_interest_rate: loan?.annual_interest_rate || "0",
          tenure_months: loan?.tenure_months || 120,
          estimated_take_home_monthly_income: f.income,
          monthly_living_expenses: f.expenses,
          employment_delay_months: Number(f.employment_delay_months),
          currency,
          study_duration_months: cost.duration_months,
          moratorium_months: loan ? Number(f.moratorium_months) : 0,
          interest_during_moratorium: f.interest_during_moratorium,
        };
        const [out, simulation] = await Promise.all([
          api.post<ROICalculationResponse>("/calculations/roi", inputs),
          api.post<ScenarioSimulationResponse>("/calculations/scenarios", {
            base_inputs: {
              ...cost.request_inputs,
              ...inputs,
              base_currency: cost.destination_currency,
              base_tuition: cost.base_tuition,
              monthly_living_cost: cost.monthly_living_cost,
              exchange_rate: cost.exchange_rate.rate,
              ...funding.breakdown,
              annual_interest_rate: (
                Number(inputs.annual_interest_rate) / 100
              ).toFixed(8),
            },
            scenario_adjustments: adjustments,
          }),
        ]);
        setROI(out);
        setScenarios(simulation);
      } else if (step === 6) {
        setReport(
          await api.post<ReportResponse>("/reports", {
            cost_calculation: cost,
            funding_gap: funding,
            loan_calculation: loan,
            roi_calculation: roi,
            scenario_simulation: scenarios,
            selected_loan_product_id: f.product || null,
          }),
        );
      }
      go(step + 1);
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  }
  async function manage(remove: boolean) {
    if (!report) return;
    setBusy(true);
    setError("");
    try {
      const response = await fetch(
        API_BASE_URL +
          "/reports/" +
          report.report_id +
          (remove ? "" : "/download"),
        {
          method: remove ? "DELETE" : "GET",
          headers: { Authorization: "Bearer " + report.access_token },
        },
      );
      if (!response.ok)
        throw Error(
          response.status === 410
            ? "Download expired. Delete the report to generate another."
            : "Report unavailable. Please retry.",
        );
      if (remove) {
        setReport(undefined);
        go(6);
        return;
      }
      const url = URL.createObjectURL(await response.blob());
      const a = document.createElement("a");
      a.href = url;
      a.download = "EduFinance.pdf";
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 30000);
    } catch (e) {
      setError(message(e));
    } finally {
      setBusy(false);
    }
  }
  function number(
    name: string,
    label: string,
    max = 1e12,
    step = "0.01",
    min = 0,
    required = true,
  ) {
    return (
      <label className="block text-sm font-medium">
        {label}
        <input
          className="input mt-1"
          name={name}
          required={required}
          type="number"
          min={min}
          max={max}
          step={step}
          value={fields[name] ?? ""}
          onChange={(e) => update({ [name]: e.target.value })}
        />
      </label>
    );
  }
  const rows = scenarios ? Object.values(scenarios.scenarios) : [];
  return (
    <PageContainer>
      <div className="container-main max-w-4xl py-8 space-y-6">
        <h1 className="text-3xl font-bold">Education finance planner</h1>
        <PlannerStepper
          steps={PLANNER_STEPS.map((s, i) => ({
            ...s,
            disabled:
              busy || i >= step || !!report || (!debt && (i === 3 || i === 4)),
          }))}
          currentStep={PLANNER_STEPS[step].id}
          completedSteps={PLANNER_STEPS.slice(0, step).map((s) => s.id)}
          onSelect={go}
        />
        <form onSubmit={submit} className="card p-5 sm:p-8 space-y-5">
          <h2 className="text-xl font-semibold">
            Step {step + 1} · {PLANNER_STEPS[step].label}
          </h2>
          <fieldset disabled={busy} key={step} className="space-y-4 min-w-0">
            {step === 0 && (
              <>
                <label className="block">
                  University
                  <select
                    required
                    className="input"
                    value={fields.university || ""}
                    onChange={(e) =>
                      update({
                        university: e.target.value,
                        course_id: "",
                        duration_months: "",
                        annual_tuition: "",
                        monthly_living_cost: "",
                      })
                    }
                  >
                    <option value="">Select a university</option>
                    {catalog.map((u) => (
                      <option key={u.id} value={u.id}>
                        {u.name}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="block">
                  Course
                  <select
                    className="input"
                    required
                    value={fields.course_id || ""}
                    onChange={(e) =>
                      update({
                        course_id: e.target.value,
                        duration_months: "",
                        annual_tuition: "",
                      })
                    }
                  >
                    <option value="">Select a program</option>
                    {courses.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.name}
                      </option>
                    ))}
                  </select>
                </label>
                {fields.university && !courses.length && (
                  <p>
                    No courses loaded for this university. Try another
                    selection.
                  </p>
                )}
              </>
            )}
            {step === 1 && (
              <>
                <p>
                  Enter annual tuition and monthly expenses in USD unless
                  current figures are available. Include housing, food, fees,
                  insurance and travel in your estimates.
                </p>
                <div className="grid sm:grid-cols-2 gap-4">
                  {number(
                    "annual_tuition",
                    "Annual tuition (USD)",
                    1e8,
                    "0.01",
                    0.01,
                    false,
                  )}
                  {number(
                    "monthly_living_cost",
                    "Monthly living expenses (USD)",
                    1e7,
                    "0.01",
                    0.01,
                    false,
                  )}
                  {number("duration_months", "Duration in months", 120, "1", 1)}
                  <label>
                    Housing
                    <select
                      className="input"
                      value={fields.accommodation_type}
                      onChange={(e) =>
                        update({ accommodation_type: e.target.value })
                      }
                    >
                      <option value="off_campus_shared">Shared</option>
                      <option value="on_campus">On campus</option>
                      <option value="off_campus_private">Private</option>
                    </select>
                  </label>
                  {number(
                    "tuition_growth_rate",
                    "Tuition growth (0.05 = 5%)",
                    1,
                    "0.000001",
                  )}
                  {number(
                    "living_cost_growth_rate",
                    "Living cost growth (0.04 = 4%)",
                    1,
                    "0.000001",
                  )}
                  {number(
                    "emergency_reserve_percent",
                    "Reserve (0.05 = 5%)",
                    1,
                    "0.000001",
                  )}
                  <label>
                    Plan currency
                    <select
                      className="input"
                      value={fields.display_currency}
                      onChange={(e) =>
                        update({ display_currency: e.target.value })
                      }
                    >
                      <option>INR</option>
                      <option>USD</option>
                    </select>
                  </label>
                  {fields.display_currency === "INR" &&
                    number(
                      "exchange_rate",
                      "INR per USD",
                      1e6,
                      "any",
                      0.000001,
                    )}
                  <label>
                    Rate date
                    <input
                      type="date"
                      className="input"
                      required
                      value={fields.exchange_rate_date}
                      onChange={(e) =>
                        update({ exchange_rate_date: e.target.value })
                      }
                    />
                  </label>
                </div>
              </>
            )}
            {step === 2 && cost && (
              <>
                <p className="text-xl font-semibold">
                  Total cost {money(cost.total_cost)}
                </p>
                <details>
                  <summary>Cost breakdown</summary>
                  {cost.cost_breakdown.map((item, i) => (
                    <p key={i}>
                      {item.study_period} · {item.category.replaceAll("_", " ")}{" "}
                      · {money(item.converted_amount)}
                    </p>
                  ))}
                </details>
                {cost.warnings.map((w) => (
                  <p className="text-sm" key={w}>
                    {w}
                  </p>
                ))}
                {number("savings", "Savings (" + currency + ")")}
                {number(
                  "family_contribution",
                  "Family contribution (" + currency + ")",
                )}
                {number(
                  "confirmed_scholarship",
                  "Confirmed scholarship (" + currency + ")",
                )}
              </>
            )}
            {step === 3 && funding && (
              <>
                <p className="font-semibold">
                  Funding gap {money(funding.funding_gap)}
                </p>
                <label className="block">
                  Loan product
                  <select
                    className="input"
                    value={fields.product || ""}
                    onChange={(e) => {
                      const product = e.target.value;
                      const t = products.find(
                        (p) => p.id === product,
                      )?.latest_term;
                      update(
                        t
                          ? {
                              product,
                              annual_interest_rate: t.interest_rate_min,
                              tenure_months: String(t.repayment_tenure_months),
                              moratorium_months: String(t.moratorium_months),
                            }
                          : { product },
                      );
                    }}
                  >
                    <option value="">Manual loan terms</option>
                    {products
                      .filter((p) => p.latest_term)
                      .map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.product_name} · {p.latest_term?.interest_rate_min}
                          %–{p.latest_term?.interest_rate_max}%
                        </option>
                      ))}
                  </select>
                </label>
                <p className="text-sm">
                  Product terms are indicative. Confirm your rate and enter the
                  actual terms. Fees are excluded.
                </p>
                {number(
                  "annual_interest_rate",
                  "Annual interest (%)",
                  100,
                  "0.000001",
                )}
                {number("tenure_months", "Repayment months", 360, "1", 1)}
                {number("moratorium_months", "Moratorium months", 60, "1")}
                <label className="block">
                  Moratorium interest
                  <select
                    className="input"
                    value={fields.interest_during_moratorium}
                    onChange={(e) =>
                      update({ interest_during_moratorium: e.target.value })
                    }
                  >
                    <option value="capitalized">Add to principal</option>
                    <option value="paid">Pay separately</option>
                  </select>
                </label>
              </>
            )}
            {step === 4 && loan && (
              <>
                <p>Monthly EMI {money(loan.monthly_emi)}</p>
                <p>Total interest {money(loan.total_interest)}</p>
                <p>Total repayment {money(loan.total_repayment)}</p>
                {loan.assumptions.map((a) => (
                  <p key={a}>{a}</p>
                ))}
                <details>
                  <summary>Payment schedule</summary>
                  <div className="max-h-72 overflow-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr>
                          {[
                            "Date",
                            "Payment",
                            "Interest",
                            "Principal",
                            "Balance",
                          ].map((h) => (
                            <th key={h}>{h}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {loan.amortization_schedule.map((a) => (
                          <tr key={a.period}>
                            {[
                              a.payment_date,
                              a.emi,
                              a.interest_component,
                              a.principal_component,
                              a.closing_balance,
                            ].map((v, i) => (
                              <td className="p-2" key={i}>
                                {v}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </details>
              </>
            )}
            {step === 5 && (
              <>
                {!debt && <p>Fully funded. No loan is needed.</p>}
                {number(
                  "income",
                  "Monthly take-home income (" + currency + ")",
                )}
                {number(
                  "expenses",
                  "Post-graduation monthly expenses (" + currency + ")",
                )}
                {number(
                  "employment_delay_months",
                  "Months to employment",
                  60,
                  "1",
                )}
              </>
            )}
            {step === 6 && roi && (
              <>
                <p>Monthly surplus {money(roi.estimated_monthly_surplus)}</p>
                <p>
                  Break-even{" "}
                  {roi.break_even_month
                    ? roi.break_even_month + " months after graduation"
                    : "outside the projection period"}
                </p>
                <p className="text-sm">
                  Optimistic assumes 15% more pay and up to three fewer months
                  of job search. Stress assumes 20% less pay and six extra
                  months. The bars compare education costs.
                </p>
                {rows.map((s) => (
                  <div key={s.scenario_name} className="rounded-xl border p-3">
                    <h3 className="font-semibold capitalize">
                      {s.scenario_name}
                    </h3>
                    <div
                      className="h-2 my-2 rounded bg-primary-500"
                      style={{
                        width:
                          (100 * Number(s.total_cost)) /
                            Math.max(
                              1,
                              ...rows.map((r) => Number(r.total_cost)),
                            ) +
                          "%",
                      }}
                    />
                    <p>
                      Cost {money(s.total_cost)} · Funding gap{" "}
                      {money(s.funding_gap)}
                    </p>
                    <p>
                      EMI {money(s.monthly_emi)} · Surplus{" "}
                      {money(s.monthly_surplus)}
                    </p>
                  </div>
                ))}
                <p className="text-sm">
                  Generating a PDF stores the plan and report. Download within
                  one hour. Delete here before leaving or allow automatic
                  expiry.
                </p>
              </>
            )}
            {step === 7 && report && (
              <>
                <p>
                  Report generated successfully. Download access expires in one
                  hour. Leaving this page discards your access token.
                </p>
                <div className="flex flex-wrap gap-3">
                  <button
                    className="btn-primary"
                    type="button"
                    onClick={() => manage(false)}
                  >
                    Download PDF report
                  </button>
                  <button
                    className="btn-outline"
                    type="button"
                    onClick={() => manage(true)}
                  >
                    Delete report and plan
                  </button>
                </div>
              </>
            )}
          </fieldset>
          {error && (
            <p role="alert" className="text-danger-700">
              {error}
            </p>
          )}
          {step < 7 && (
            <div className="flex gap-3 flex-wrap">
              {step > 0 && (
                <button
                  type="button"
                  disabled={busy}
                  className="btn-outline"
                  onClick={() => go(step === 5 && !debt ? 2 : step - 1)}
                >
                  Back
                </button>
              )}
              <button className="btn-primary" type="submit" disabled={busy}>
                {busy ? "Working…" : actions[step]}
              </button>
            </div>
          )}
        </form>
        <FinancialDisclaimer />
      </div>
    </PageContainer>
  );
}
