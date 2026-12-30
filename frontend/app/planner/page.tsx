"use client";

import { useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import { PageContainer } from "@/components/layout/PageContainer";
import { PlannerStepper, PLANNER_STEPS } from "@/components/layout/PlannerStepper";
import { LoadingState, ErrorState } from "@/components/common";
import { api } from "@/lib/api-client";
import { University, Course } from "@/types/api";

const STEP_ORDER = PLANNER_STEPS.map((s) => s.id);

export default function PlannerPage() {
  const searchParams = useSearchParams();
  const initialStep = searchParams.get("step") || "university";
  const [currentStep, setCurrentStep] = useState(initialStep);
  const [completedSteps, setCompletedSteps] = useState<string[]>([]);
  const [data, setData] = useState({
    university: null as University | null,
    course: null as Course | null,
    costs: null as any,
    funding: null as any,
    loan: null as any,
    roi: null as any,
    scenarios: null as any,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const currentStepIndex = STEP_ORDER.indexOf(currentStep);
  const canGoNext = currentStepIndex < STEP_ORDER.length - 1;
  const canGoBack = currentStepIndex > 0;

  const handleNext = () => {
    if (canGoNext) {
      if (!completedSteps.includes(currentStep)) {
        setCompletedSteps([...completedSteps, currentStep]);
      }
      setCurrentStep(STEP_ORDER[currentStepIndex + 1]);
    }
  };

  const handleBack = () => {
    if (canGoBack) {
      setCurrentStep(STEP_ORDER[currentStepIndex - 1]);
    }
  };

  const handleStepClick = (stepId: string) => {
    const stepIndex = STEP_ORDER.indexOf(stepId);
    if (stepIndex <= currentStepIndex || completedSteps.includes(stepId)) {
      setCurrentStep(stepId);
    }
  };

  const renderStep = () => {
    switch (currentStep) {
      case "university":
        return <UniversityStep data={data} setData={setData} onComplete={handleNext} loading={loading} error={error} />;
      case "costs":
        return <CostsStep data={data} setData={setData} onComplete={handleNext} onBack={handleBack} loading={loading} error={error} />;
      case "funding":
        return <FundingStep data={data} setData={setData} onComplete={handleNext} onBack={handleBack} loading={loading} error={error} />;
      case "loans":
        return <LoansStep data={data} setData={setData} onComplete={handleNext} onBack={handleBack} loading={loading} error={error} />;
      case "repayment":
        return <RepaymentStep data={data} setData={setData} onComplete={handleNext} onBack={handleBack} loading={loading} error={error} />;
      case "roi":
        return <ROIStep data={data} setData={setData} onComplete={handleNext} onBack={handleBack} loading={loading} error={error} />;
      case "scenarios":
        return <ScenariosStep data={data} setData={setData} onComplete={handleNext} onBack={handleBack} loading={loading} error={error} />;
      case "report":
        return <ReportStep data={data} loading={loading} error={error} />;
      default:
        return <UniversityStep data={data} setData={setData} onComplete={handleNext} loading={loading} error={error} />;
    }
  };

  return (
    <PageContainer>
      <div className="container-main py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-neutral-900 mb-2">Financial Planner</h1>
          <p className="text-neutral-600">
            Step-by-step financial planning for your US graduate education.
          </p>
        </div>

        <PlannerStepper
          steps={PLANNER_STEPS}
          currentStep={currentStep}
          completedSteps={completedSteps}
        />

        {error && <ErrorState message={error} inline className="mb-6" />}

        <div className="card">
          <div className="card-body">
            {renderStep()}
          </div>
        </div>

        <div className="flex justify-between mt-6">
          <Button variant="outline" onClick={handleBack} disabled={!canGoBack}>
            Back
          </Button>
          {currentStep !== "report" && (
            <Button variant="primary" onClick={handleNext} disabled={loading}>
              {currentStep === "scenarios" ? "Generate Report" : "Next"}
            </Button>
          )}
        </div>
      </div>
    </PageContainer>
  );
}

function UniversityStep({ data, setData, onComplete, loading, error }: any) {
  const [universities, setUniversities] = useState<University[]>([]);
  const [selectedUniversity, setSelectedUniversity] = useState<University | null>(data.university || null);
  const [courses, setCourses] = useState<Course[]>([]);
  const [selectedCourse, setSelectedCourse] = useState<Course | null>(data.course || null);
  const [uniLoading, setUniLoading] = useState(false);

  useEffect(() => {
    fetchUniversities();
  }, []);

  const fetchUniversities = async () => {
    setUniLoading(true);
    try {
      const response = await api.get("/universities?page_size=200");
      setUniversities(response.items);
    } catch {
      setError("Failed to load universities");
    } finally {
      setUniLoading(false);
    }
  };

  const fetchCourses = async (universityId: string) => {
    try {
      const response = await api.get(`/universities/${universityId}`);
      setCourses(response.courses || []);
      setSelectedCourse(null);
    } catch {
      setError("Failed to load courses");
    }
  };

  const handleUniversitySelect = (uni: University) => {
    setSelectedUniversity(uni);
    setData({ ...data, university: uni, course: null });
    fetchCourses(uni.id);
  };

  const handleCourseSelect = (course: Course) => {
    setSelectedCourse(course);
    setData({ ...data, course });
  };

  if (uniLoading) return <LoadingState text="Loading universities..." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Step 1: Select University & Course</h2>
        <p className="text-neutral-600 mb-4">
          Choose your target university and graduate program. Only verified programs with tuition data are shown.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div>
          <h3 className="font-medium text-neutral-900 mb-3">University</h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {universities.map((uni) => (
              <button
                key={uni.id}
                onClick={() => handleUniversitySelect(uni)}
                className={`w-full p-4 text-left rounded-lg border transition-colors ${
                  selectedUniversity?.id === uni.id
                    ? "border-primary-500 bg-primary-50"
                    : "border-neutral-200 hover:border-primary-300"
                }`}
              >
                <p className="font-medium text-neutral-900">{uni.name}</p>
                <p className="text-sm text-neutral-500 mt-1">{uni.city}, {uni.country_id}</p>
              </button>
            ))}
          </div>
        </div>

        <div>
          <h3 className="font-medium text-neutral-900 mb-3">
            Course {selectedUniversity ? `at ${selectedUniversity.name}` : ""}
          </h3>
          {selectedUniversity ? (
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {courses.length > 0 ? (
                courses.map((course) => (
                  <button
                    key={course.id}
                    onClick={() => handleCourseSelect(course)}
                    className={`w-full p-4 text-left rounded-lg border transition-colors ${
                      selectedCourse?.id === course.id
                        ? "border-primary-500 bg-primary-50"
                        : "border-neutral-200 hover:border-primary-300"
                    }`}
                  >
                    <p className="font-medium text-neutral-900">{course.name}</p>
                    <p className="text-sm text-neutral-500 mt-1">
                      {course.degree_type} • {course.field_of_study} • {course.duration_months} months
                    </p>
                  </button>
                ))
              ) : (
                <p className="text-neutral-500 text-center py-8">No courses available for this university</p>
              )}
            </div>
          ) : (
            <div className="text-center py-8 text-neutral-500">
              <p>Select a university first</p>
            </div>
          )}
        </div>
      </div>

      <div className="flex justify-end pt-4 border-t border-neutral-200">
        <button
          onClick={onComplete}
          disabled={!selectedCourse || loading}
          className="btn-primary"
        >
          Continue to Costs
        </button>
      </div>
    </div>
  );
}

function CostsStep({ data, setData, onComplete, onBack, loading, error }: any) {
  const [formData, setFormData] = useState({
    duration_months: data.course?.duration_months || 24,
    tuition_growth_rate: "0.05",
    living_cost_growth_rate: "0.04",
    accommodation_type: "shared",
    display_currency: "INR",
    exchange_rate: "83.00",
    exchange_rate_date: new Date().toISOString().split("T")[0],
    include_emergency_reserve: true,
    emergency_reserve_percent: "0.05",
  });
  const [result, setResult] = useState<any>(data.costs || null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!data.course) return;
    setLoading(true);
    try {
      const response = await api.post("/calculations/education-cost", {
        course_id: data.course.id,
        ...formData,
      });
      setResult(response);
      setData({ ...data, costs: response });
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Step 2: Education Expenses</h2>
        <p className="text-neutral-600 mb-4">
          Enter your cost assumptions. Tuition and living costs are projected with annual growth rates.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label className="label">Study Duration (months)</label>
            <input
              type="number"
              value={formData.duration_months}
              onChange={(e) => setFormData({ ...formData, duration_months: parseInt(e.target.value) })}
              className="input"
              min={1}
              max={120}
            />
          </div>
          <div>
            <label className="label">Accommodation Type</label>
            <select
              value={formData.accommodation_type}
              onChange={(e) => setFormData({ ...formData, accommodation_type: e.target.value })}
              className="input"
            >
              <option value="shared">Shared Accommodation</option>
              <option value="on_campus">On-Campus Housing</option>
              <option value="off_campus_private">Private Off-Campus</option>
            </select>
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label className="label">Annual Tuition Growth Rate</label>
            <input
              type="number"
              step="0.001"
              value={formData.tuition_growth_rate}
              onChange={(e) => setFormData({ ...formData, tuition_growth_rate: e.target.value })}
              className="input"
              placeholder="0.05 for 5%"
            />
            <p className="text-xs text-neutral-500">Enter as decimal (0.05 = 5% annually)</p>
          </div>
          <div>
            <label className="label">Annual Living Cost Inflation</label>
            <input
              type="number"
              step="0.001"
              value={formData.living_cost_growth_rate}
              onChange={(e) => setFormData({ ...formData, living_cost_growth_rate: e.target.value })}
              className="input"
              placeholder="0.04 for 4%"
            />
            <p className="text-xs text-neutral-500">Enter as decimal (0.04 = 4% annually)</p>
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-3">
          <div>
            <label className="label">Display Currency</label>
            <select
              value={formData.display_currency}
              onChange={(e) => setFormData({ ...formData, display_currency: e.target.value })}
              className="input"
            >
              <option value="INR">INR (₹)</option>
              <option value="USD">USD ($)</option>
            </select>
          </div>
          <div>
            <label className="label">Exchange Rate (1 USD = X INR)</label>
            <input
              type="number"
              step="0.01"
              value={formData.exchange_rate}
              onChange={(e) => setFormData({ ...formData, exchange_rate: e.target.value })}
              className="input"
            />
          </div>
          <div>
            <label className="label">Exchange Rate Date</label>
            <input
              type="date"
              value={formData.exchange_rate_date}
              onChange={(e) => setFormData({ ...formData, exchange_rate_date: e.target.value })}
              className="input"
              max={new Date().toISOString().split("T")[0]}
            />
          </div>
        </div>

        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            id="emergency_reserve"
            checked={formData.include_emergency_reserve}
            onChange={(e) => setFormData({ ...formData, include_emergency_reserve: e.target.checked })}
            className="h-4 w-4 rounded border-neutral-300 text-primary-600"
          />
          <label htmlFor="emergency_reserve" className="text-sm text-neutral-700">Include Emergency Reserve</label>
        </div>

        <div>
          <label className="label">Emergency Reserve %</label>
          <input
            type="number"
            step="0.001"
            value={formData.emergency_reserve_percent}
            onChange={(e) => setFormData({ ...formData, emergency_reserve_percent: e.target.value })}
            className="input"
            placeholder="0.05 for 5%"
          />
          <p className="text-xs text-neutral-500">Enter as decimal (0.05 = 5% of subtotal)</p>
        </div>

        {result && (
          <div className="p-4 bg-primary-50 rounded-lg">
            <h4 className="font-medium text-neutral-900 mb-2">Calculated Total Cost</h4>
            <p className="text-2xl font-bold text-primary-600">{result.total_cost} {result.currency}</p>
            <p className="text-sm text-neutral-500 mt-1">
              Breakdown available in the detailed view
            </p>
          </div>
        )}

        <div className="flex gap-3">
          <button type="button" onClick={onBack} className="btn-outline">Back</button>
          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? "Calculating..." : result ? "Recalculate & Continue" : "Calculate & Continue"}
          </button>
        </div>
      </form>
    </div>
  );
}

function FundingStep({ data, setData, onComplete, onBack, loading, error }: any) {
  const [formData, setFormData] = useState({
    savings: "1000000",
    family_contribution: "500000",
    confirmed_scholarship: "200000",
  });
  const [result, setResult] = useState<any>(data.funding || null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!data.costs) return;
    setLoading(true);
    try {
      const response = await api.post("/calculations/funding-gap", {
        total_cost: data.costs.total_cost,
        savings: formData.savings,
        family_contribution: formData.family_contribution,
        confirmed_scholarship: formData.confirmed_scholarship,
        currency: data.costs.currency,
      });
      setResult(response);
      setData({ ...data, funding: response });
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Step 3: Funding Sources</h2>
        <p className="text-neutral-600 mb-4">
          Enter your confirmed funding sources. Only include confirmed scholarships, not potential ones.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid gap-4 md:grid-cols-3">
          <div>
            <label className="label">Personal Savings</label>
            <input
              type="number"
              step="1000"
              value={formData.savings}
              onChange={(e) => setFormData({ ...formData, savings: e.target.value })}
              className="input"
            />
          </div>
          <div>
            <label className="label">Family Contribution</label>
            <input
              type="number"
              step="1000"
              value={formData.family_contribution}
              onChange={(e) => setFormData({ ...formData, family_contribution: e.target.value })}
              className="input"
            />
          </div>
          <div>
            <label className="label">Confirmed Scholarships</label>
            <input
              type="number"
              step="1000"
              value={formData.confirmed_scholarship}
              onChange={(e) => setFormData({ ...formData, confirmed_scholarship: e.target.value })}
              className="input"
            />
          </div>
        </div>

        {result && (
          <div className="p-4 bg-primary-50 rounded-lg">
            <h4 className="font-medium text-neutral-900 mb-2">Funding Gap Analysis</h4>
            <div className="grid gap-2 md:grid-cols-3 text-sm">
              <div><span className="text-neutral-500">Total Cost: </span><span className="font-medium">{result.total_cost} {result.currency}</span></div>
              <div><span className="text-neutral-500">Confirmed Funding: </span><span className="font-medium text-success-600">{result.confirmed_funding} {result.currency}</span></div>
              <div><span className="text-neutral-500">Funding Gap: </span><span className="font-medium text-warning-600">{result.funding_gap} {result.currency}</span></div>
            </div>
          </div>
        )}

        <div className="flex gap-3">
          <button type="button" onClick={onBack} className="btn-outline">Back</button>
          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? "Calculating..." : result ? "Recalculate & Continue" : "Calculate & Continue"}
          </button>
        </div>
      </form>
    </div>
  );
}

function LoansStep({ data, setData, onComplete, onBack, loading, error }: any) {
  const [loans, setLoans] = useState<any[]>([]);
  const [selectedLoan, setSelectedLoan] = useState<string | null>(data.loan?.selected_loan_product_id || null);
  const [customLoan, setCustomLoan] = useState(data.loan?.manual_loan_assumptions || null);

  useEffect(() => {
    if (data.funding) {
      fetchLoans();
    }
  }, [data.funding]);

  const fetchLoans = async () => {
    try {
      const response = await api.get(`/loans/products?amount=${data.funding.funding_gap}&currency=${data.funding.currency}`);
      setLoans(response.items);
    } catch {
      // Ignore
    }
  };

  const handleLoanSelect = (loanId: string) => {
    setSelectedLoan(loanId);
    setCustomLoan(null);
    setData({ ...data, loan: { selected_loan_product_id: loanId, manual_loan_assumptions: null } });
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Step 4: Loan Comparison</h2>
        <p className="text-neutral-600 mb-4">
          Select a loan product or enter custom loan terms. Your funding gap is {data.funding?.funding_gap} {data.funding?.currency}.
        </p>
      </div>

      {loans.length > 0 ? (
        <div className="space-y-3">
          {loans.map((loan) => (
            <button
              key={loan.id}
              onClick={() => handleLoanSelect(loan.id)}
              className={`w-full p-4 text-left rounded-lg border transition-colors ${
                selectedLoan === loan.id
                  ? "border-primary-500 bg-primary-50"
                  : "border-neutral-200 hover:border-primary-300"
              }`}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-neutral-900">{loan.lender.name} - {loan.product_name}</p>
                  <p className="text-sm text-neutral-500 mt-1">
                    {loan.latest_term && `${parseFloat(loan.latest_term.interest_rate_min).toFixed(2)}% - ${parseFloat(loan.latest_term.interest_rate_max).toFixed(2)}% ${loan.latest_term.fixed_or_floating}`}
                  </p>
                </div>
                {selectedLoan === loan.id && <span className="badge-primary">Selected</span>}
              </div>
            </button>
          ))}
        </div>
      ) : (
        <p className="text-neutral-500">No loan products available for this amount</p>
      )}

      <div className="border-t border-neutral-200 pt-4">
        <h4 className="font-medium text-neutral-900 mb-3">Or Enter Custom Loan Terms</h4>
        <div className="grid gap-4 md:grid-cols-4">
          <input
            type="number"
            step="0.01"
            placeholder="Annual Interest Rate %"
            value={customLoan?.annual_interest_rate || ""}
            onChange={(e) => setCustomLoan({ ...customLoan, annual_interest_rate: e.target.value })}
            className="input"
          />
          <input
            type="number"
            placeholder="Tenure (months)"
            value={customLoan?.tenure_months || ""}
            onChange={(e) => setCustomLoan({ ...customLoan, tenure_months: parseInt(e.target.value) })}
            className="input"
          />
          <input
            type="number"
            placeholder="Moratorium (months)"
            value={customLoan?.moratorium_months || "0"}
            onChange={(e) => setCustomLoan({ ...customLoan, moratorium_months: parseInt(e.target.value) })}
            className="input"
          />
          <select
            value={customLoan?.interest_during_moratorium || "capitalized"}
            onChange={(e) => setCustomLoan({ ...customLoan, interest_during_moratorium: e.target.value })}
            className="input"
          >
            <option value="capitalized">Capitalized</option>
            <option value="simple">Simple Interest</option>
            <option value="paid">Paid During Study</option>
          </select>
        </div>
        {customLoan && (
          <button
            onClick={() => setData({ ...data, loan: { selected_loan_product_id: null, manual_loan_assumptions: customLoan } })}
            className="btn-primary mt-2"
          >
            Use Custom Terms
          </button>
        )}
      </div>

      <div className="flex gap-3">
        <button onClick={onBack} className="btn-outline">Back</button>
        <button onClick={onComplete} disabled={!selectedLoan && !customLoan || loading} className="btn-primary">
          Continue to Repayment
        </button>
      </div>
    </div>
  );
}

function RepaymentStep({ data, setData, onComplete, onBack, loading, error }: any) {
  const [result, setResult] = useState<any>(data.loan?.calculation || null);

  const calculate = async () => {
    if (!data.funding || !data.loan) return;
    setLoading(true);
    try {
      const loanAmount = data.loan.manual_loan_assumptions?.principal || data.funding.funding_gap;
      const interestRate = data.loan.manual_loan_assumptions?.annual_interest_rate || 
        data.loan.selected_loan_product_id ? loans.find(l => l.id === data.loan.selected_loan_product_id)?.latest_term?.interest_rate_min : "10";
      const tenure = data.loan.manual_loan_assumptions?.tenure_months || 120;
      
      const response = await api.post("/calculations/loan", {
        principal: loanAmount,
        annual_interest_rate: interestRate,
        tenure_months: tenure,
        currency: data.funding.currency,
        moratorium_months: data.loan.manual_loan_assumptions?.moratorium_months || 0,
      });
      setResult(response);
      setData({ ...data, loan: { ...data.loan, calculation: response } });
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const [loans, setLoans] = useState<any[]>([]);
  useEffect(() => {
    if (data.funding) {
      api.get(`/loans/products?amount=${data.funding.funding_gap}&currency=${data.funding.currency}`)
        .then(r => setLoans(r.items));
    }
  }, [data.funding]);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Step 5: Repayment Schedule</h2>
        <p className="text-neutral-600 mb-4">Calculate your monthly EMI and view the complete amortization schedule.</p>
      </div>

      {result ? (
        <div className="space-y-4">
          <div className="grid gap-4 md:grid-cols-3">
            <div className="p-4 bg-primary-50 rounded-xl text-center">
              <p className="text-sm text-primary-700">Monthly EMI</p>
              <p className="text-2xl font-bold text-primary-600">{result.monthly_emi} {result.currency}</p>
            </div>
            <div className="p-4 bg-warning-50 rounded-xl text-center">
              <p className="text-sm text-warning-700">Total Interest</p>
              <p className="text-2xl font-bold text-warning-600">{result.total_interest} {result.currency}</p>
            </div>
            <div className="p-4 bg-neutral-50 rounded-xl text-center">
              <p className="text-sm text-neutral-700">Total Repayment</p>
              <p className="text-2xl font-bold text-neutral-900">{result.total_repayment} {result.currency}</p>
            </div>
          </div>

          <div className="overflow-x-auto max-h-64">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-neutral-50">
                  <th className="px-3 py-2 text-left font-medium">Month</th>
                  <th className="px-3 py-2 text-left font-medium">Date</th>
                  <th className="px-3 py-2 text-right font-medium">Opening Balance</th>
                  <th className="px-3 py-2 text-right font-medium">Interest</th>
                  <th className="px-3 py-2 text-right font-medium">Principal</th>
                  <th className="px-3 py-2 text-right font-medium">EMI</th>
                  <th className="px-3 py-2 text-right font-medium">Closing Balance</th>
                </tr>
              </thead>
              <tbody>
                {result.amortization_schedule.slice(0, 24).map((entry: any, idx: number) => (
                  <tr key={idx} className={idx % 2 === 0 ? "bg-white" : "bg-neutral-50"}>
                    <td className="px-3 py-1.5 text-center">{entry.period}</td>
                    <td className="px-3 py-1.5 text-center">{entry.payment_date.split("T")[0]}</td>
                    <td className="px-3 py-1.5 text-right">{entry.opening_balance}</td>
                    <td className="px-3 py-1.5 text-right">{entry.interest_component}</td>
                    <td className="px-3 py-1.5 text-right">{entry.principal_component}</td>
                    <td className="px-3 py-1.5 text-right">{entry.emi}</td>
                    <td className="px-3 py-1.5 text-right">{entry.closing_balance}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <button onClick={onComplete} className="btn-primary w-full">Continue to ROI Analysis</button>
        </div>
      ) : (
        <button onClick={calculate} disabled={loading} className="btn-primary w-full">
          {loading ? "Calculating..." : "Calculate Repayment Schedule"}
        </button>
      )}

      <div className="flex gap-3 pt-4 border-t border-neutral-200">
        <button onClick={onBack} className="btn-outline">Back</button>
        {result && <button onClick={onComplete} className="btn-primary">Continue to ROI</button>}
      </div>
    </div>
  );
}

function ROIStep({ data, setData, onComplete, onBack, loading, error }: any) {
  const [formData, setFormData] = useState({
    estimated_take_home_monthly_income: "100000",
    monthly_living_expenses: "30000",
    employment_delay_months: 3,
  });
  const [result, setResult] = useState<any>(data.roi || null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!data.costs || !data.loan?.calculation) return;
    setLoading(true);
    try {
      const response = await api.post("/calculations/roi", {
        education_cost: data.costs.total_cost,
        loan_amount: data.loan.calculation.principal,
        annual_interest_rate: data.loan.calculation.annual_interest_rate,
        tenure_months: data.loan.calculation.tenure_months,
        estimated_take_home_monthly_income: formData.estimated_take_home_monthly_income,
        monthly_living_expenses: formData.monthly_living_expenses,
        employment_delay_months: parseInt(formData.employment_delay_months),
        currency: data.costs.currency,
      });
      setResult(response);
      setData({ ...data, roi: response });
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Step 6: ROI Analysis</h2>
        <p className="text-neutral-600 mb-4">Enter your post-graduation income expectations to analyze financial viability.</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid gap-4 md:grid-cols-3">
          <div>
            <label className="label">Estimated Monthly Take-Home Income</label>
            <input
              type="number"
              step="1000"
              value={formData.estimated_take_home_monthly_income}
              onChange={(e) => setFormData({ ...formData, estimated_take_home_monthly_income: e.target.value })}
              className="input"
            />
            <p className="text-xs text-neutral-500">After tax, in your home currency</p>
          </div>
          <div>
            <label className="label">Monthly Living Expenses (Post-Graduation)</label>
            <input
              type="number"
              step="1000"
              value={formData.monthly_living_expenses}
              onChange={(e) => setFormData({ ...formData, monthly_living_expenses: e.target.value })}
              className="input"
            />
          </div>
          <div>
            <label className="label">Employment Delay (months)</label>
            <input
              type="number"
              value={formData.employment_delay_months}
              onChange={(e) => setFormData({ ...formData, employment_delay_months: e.target.value })}
              className="input"
              min={0}
              max={60}
            />
            <p className="text-xs text-neutral-500">Months after graduation before starting job</p>
          </div>
        </div>

        {result && (
          <div className="p-4 bg-primary-50 rounded-lg">
            <h4 className="font-medium text-neutral-900 mb-2">ROI Analysis Result</h4>
            <div className="grid gap-2 md:grid-cols-4 text-sm">
              <div><span className="text-neutral-500">Monthly EMI: </span><span className="font-medium">{result.monthly_emi} {result.currency}</span></div>
              <div><span className="text-neutral-500">Monthly Surplus: </span><span className={`font-medium ${parseFloat(result.estimated_monthly_surplus) >= 0 ? 'text-success-600' : 'text-danger-600'}`}>{result.estimated_monthly_surplus} {result.currency}</span></div>
              <div><span className="text-neutral-500">Break-even: </span><span className="font-medium">{result.break_even_month || 'N/A'} months</span></div>
              <div><span className="text-neutral-500">Total Repayment: </span><span className="font-medium">{result.total_repayment} {result.currency}</span></div>
            </div>
          </div>
        )}

        <div className="flex gap-3">
          <button type="button" onClick={onBack} className="btn-outline">Back</button>
          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? "Calculating..." : result ? "Recalculate & Continue" : "Calculate & Continue"}
          </button>
        </div>
      </form>
    </div>
  );
}

function ScenariosStep({ data, setData, onComplete, onBack, loading, error }: any) {
  const [result, setResult] = useState<any>(data.scenarios || null);

  const runScenarios = async () => {
    if (!data.costs || !data.funding || !data.loan?.calculation || !data.roi) return;
    setLoading(true);
    try {
      const response = await api.post("/calculations/scenarios", {
        base_inputs: {
          base_tuition: "50000",
          duration_months: data.costs.duration_months || 24,
          tuition_growth_rate: "0.05",
          living_cost_growth_rate: "0.04",
          monthly_living_cost: "1500",
          accommodation_type: "shared",
          display_currency: data.costs.currency,
          exchange_rate: "83",
          exchange_rate_date: "2024-01-01",
          include_emergency_reserve: true,
          emergency_reserve_percent: "0.05",
          insurance_annual: "1000",
          travel_one_time: "100000",
          visa_fees_one_time: "15000",
          books_supplies_annual: "500",
          one_time_fees: "0",
          savings: data.funding.breakdown?.savings || "0",
          family_contribution: data.funding.breakdown?.family_contribution || "0",
          confirmed_scholarships: data.funding.breakdown?.confirmed_scholarships || "0",
          annual_interest_rate: data.loan.calculation.annual_interest_rate,
          tenure_months: data.loan.calculation.tenure_months,
          estimated_take_home_monthly_income: data.roi.estimated_monthly_surplus + data.loan.calculation.monthly_emi + data.roi.monthly_living_expenses,
          monthly_living_expenses: data.roi.monthly_living_expenses,
          employment_delay_months: data.roi.employment_delay_months || 3,
        },
        scenario_adjustments: {
          optimistic: { tuition_growth_adjustment: "-0.02", living_cost_adjustment: "-0.01", salary_adjustment: "0.15", employment_delay_months: -3, fx_rate_adjustment: "-0.05", interest_rate_adjustment: "-0.01" },
          expected: { tuition_growth_adjustment: "0", living_cost_adjustment: "0", salary_adjustment: "0", employment_delay_months: 0, fx_rate_adjustment: "0", interest_rate_adjustment: "0" },
          stress: { tuition_growth_adjustment: "0.05", living_cost_adjustment: "0.04", salary_adjustment: "-0.20", employment_delay_months: 6, fx_rate_adjustment: "0.10", interest_rate_adjustment: "0.02" },
        },
      });
      setResult(response);
      setData({ ...data, scenarios: response });
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Step 7: Scenario Simulation</h2>
        <p className="text-neutral-600 mb-4">Run optimistic, expected, and stress scenarios to understand financial risks.</p>
      </div>

      {result ? (
        <div className="space-y-4">
          <div className="grid gap-4 md:grid-cols-3">
            {["optimistic", "expected", "stress"].map((scenario) => {
              const sc = result.scenarios[scenario];
              const colors = {
                optimistic: "bg-success-50 border-success-200",
                expected: "bg-primary-50 border-primary-200",
                stress: "bg-danger-50 border-danger-200",
              };
              return (
                <div key={scenario} className={`p-4 rounded-xl border ${colors[scenario]}`}>
                  <h4 className="font-medium capitalize mb-2">{scenario}</h4>
                  <div className="space-y-1 text-sm">
                    <div><span className="text-neutral-500">Total Cost: </span><span className="font-medium">{sc.total_cost}</span></div>
                    <div><span className="text-neutral-500">Monthly EMI: </span><span className="font-medium">{sc.monthly_emi}</span></div>
                    <div><span className="text-neutral-500">Monthly Surplus: </span><span className="font-medium">{sc.monthly_surplus}</span></div>
                    <div><span className="text-neutral-500">Break-even: </span><span className="font-medium">{sc.break_even_month || 'N/A'} months</span></div>
                  </div>
                </div>
              );
            })}
          </div>

          <button onClick={onComplete} className="btn-primary w-full">Generate Final Report</button>
        </div>
      ) : (
        <button onClick={runScenarios} disabled={loading} className="btn-primary w-full">
          {loading ? "Running Scenarios..." : "Run Scenario Simulation"}
        </button>
      )}

      <div className="flex gap-3 pt-4 border-t border-neutral-200">
        <button onClick={onBack} className="btn-outline">Back</button>
        {result && <button onClick={onComplete} className="btn-primary">Generate Report</button>}
      </div>
    </div>
  );
}

function ReportStep({ data, loading, error }: any) {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Step 8: Financial Report</h2>
        <p className="text-neutral-600 mb-4">Your comprehensive financial assessment report is ready.</p>
      </div>

      <div className="card p-6">
        <div className="text-center py-8">
          <h3 className="text-xl font-bold text-neutral-900 mb-2">Report Generated Successfully</h3>
          <p className="text-neutral-600 mb-6">Your complete financial assessment is ready for download.</p>
          <div className="flex gap-3 justify-center">
            <button className="btn-primary">Download PDF Report</button>
            <button className="btn-outline">View Summary</button>
          </div>
        </div>
      </div>
    </div>
  );
}