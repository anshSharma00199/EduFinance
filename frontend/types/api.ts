export interface PaginationParams {
  page?: number;
  page_size?: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  pagination: {
    page: number;
    page_size: number;
    total: number;
    total_pages: number;
  };
}

export interface University {
  id: string;
  country_id: string;
  name: string;
  slug: string;
  city: string;
  website_url: string;
  description: string | null;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface Country {
  id: string;
  name: string;
  iso_code: string;
  currency_code: string;
  created_at: string;
  updated_at: string;
}

export interface Course {
  id: string;
  university_id: string;
  name: string;
  slug: string;
  degree_type: string;
  field_of_study: string;
  duration_months: number;
  study_mode: string;
  currency_code: string;
  status: string;
  created_at: string;
  updated_at: string;
  university?: University;
}

export interface TuitionRecord {
  id: string;
  course_id: string;
  academic_year: string;
  fee_category: string;
  amount: string;
  currency: string;
  billing_period: string;
  effective_from: string;
  effective_until: string | null;
  source_record_id: string | null;
  verification_status: string;
  created_at: string;
}

export interface LivingCostRecord {
  id: string;
  country_id: string;
  city: string;
  expense_category: string;
  accommodation_type: string;
  amount: string;
  currency: string;
  billing_period: string;
  effective_from: string;
  effective_until: string | null;
  source_record_id: string | null;
  verification_status: string;
}

export interface LoanProduct {
  id: string;
  lender_id: string;
  product_name: string;
  currency: string;
  min_loan_amount: string;
  max_loan_amount: string;
  status: string;
  created_at: string;
  updated_at: string;
  lender: Lender;
  latest_term?: LoanTermVersion;
}

export interface Lender {
  id: string;
  name: string;
  country: string;
  website_url: string;
  status: string;
  created_at: string;
}

export interface LoanTermVersion {
  id: string;
  loan_product_id: string;
  interest_rate_min: string;
  interest_rate_max: string;
  interest_type: string;
  fixed_or_floating: string;
  processing_fee: string;
  collateral_requirement: string | null;
  moratorium_months: number;
  repayment_tenure_months: number;
  interest_accrual_method: string;
  capitalization_method: string;
  effective_from: string;
  effective_until: string | null;
  source_record_id: string | null;
  verification_status: string;
}

export interface SourceRecord {
  id: string;
  data_source_id: string;
  entity_type: string;
  entity_id: string;
  retrieved_at: string;
  published_at: string | null;
  verified_at: string | null;
  valid_from: string | null;
  valid_until: string | null;
  verification_status: string;
  evidence_reference: string | null;
  data_source?: DataSource;
}

export interface DataSource {
  id: string;
  source_name: string;
  source_type: string;
  source_url: string;
  publisher: string;
  trust_level: string;
  created_at: string;
}

export interface ExchangeRateSnapshot {
  id: string;
  base_currency: string;
  quote_currency: string;
  exchange_rate: string;
  provider: string;
  observed_at: string;
  fetched_at: string;
}

export interface EducationCostRequest {
  course_id: string;
  duration_months: number;
  tuition_growth_rate: string;
  living_cost_growth_rate: string;
  accommodation_type: string;
  display_currency: string;
  exchange_rate: string;
  exchange_rate_date: string;
  include_emergency_reserve: boolean;
  emergency_reserve_percent: string;
}

export interface CostBreakdownItem {
  category: string;
  original_amount: string;
  original_currency: string;
  converted_amount: string;
  display_currency: string;
  frequency: string;
  study_period: string;
  projected_amount: string;
  exchange_rate: string;
  exchange_rate_date: string;
  source_reference: string | null;
  is_estimated: boolean;
}

export interface EducationCostResponse {
  request_inputs: EducationCostRequest & {annual_tuition?:string;monthly_living_cost?:string};
  base_tuition: string; monthly_living_cost: string; duration_months: number; course_id: string;
  calculation_id: string;
  currency: string;
  destination_currency: string;
  total_cost: string;
  cost_breakdown: CostBreakdownItem[];
  exchange_rate: {
    base_currency: string;
    quote_currency: string;
    rate: string;
    observed_at: string;
  };
  assumptions: string[];
  sources: SourceRecord[];
  warnings: string[];
  calculation_version: string;
}

export interface FundingGapRequest {
  total_cost: string;
  savings: string;
  family_contribution: string;
  confirmed_scholarship: string;
  currency: string;
}

export interface FundingGapResponse {
  breakdown: Record<string,string>;
  total_cost: string;
  confirmed_funding: string;
  funding_gap: string;
  surplus: string;
  currency: string;
}

export interface LoanCalculationRequest {
  principal: string;
  annual_interest_rate: string;
  tenure_months: number;
  currency: string;
  moratorium_months?: number;
  interest_during_moratorium?: "simple" | "capitalized" | "paid";
  disbursement_schedule?: Array<{
    amount: string;
    date: string;
  }>;
}

export interface AmortizationEntry {
  period: number;
  payment_date: string;
  opening_balance: string;
  interest_component: string;
  principal_component: string;
  emi: string;
  closing_balance: string;
}

export interface LoanCalculationResponse {
  calculation_id: string;
  principal: string;
  annual_interest_rate: string;
  tenure_months: number;
  monthly_emi: string;
  total_interest: string;
  total_repayment: string;
  currency: string;
  amortization_schedule: AmortizationEntry[];
  assumptions: string[];
  warnings: string[];
  calculation_version: string;
}

export interface ROICalculationRequest {
  education_cost: string;
  loan_amount: string;
  annual_interest_rate: string;
  tenure_months: number;
  estimated_take_home_monthly_income: string;
  monthly_living_expenses: string;
  employment_delay_months: number;
  currency: string;
}

export interface CashFlowEntry {
  period: number;
  period_label: string;
  income: string;
  living_expenses: string;
  loan_emi: string;
  net_cash_flow: string;
  cumulative_cash_flow: string;
}

export interface ROICalculationResponse {
  calculation_id: string;
  monthly_emi: string;
  estimated_monthly_surplus: string;
  total_repayment: string;
  total_interest: string;
  cash_flow_projection: CashFlowEntry[];
  break_even_month: number | null;
  assumptions: string[];
  warnings: string[];
  calculation_version: string;
}

export interface ScenarioAdjustments {
  tuition_growth_adjustment: string;
  living_cost_adjustment: string;
  salary_adjustment: string;
  employment_delay_months: number;
  fx_rate_adjustment: string;
  interest_rate_adjustment: string;
}

export interface ScenarioSimulationRequest {
  base_inputs: EducationCostRequest & FundingGapRequest & LoanCalculationRequest & ROICalculationRequest;
  scenario_adjustments: {
    optimistic: ScenarioAdjustments;
    expected: ScenarioAdjustments;
    stress: ScenarioAdjustments;
  };
}

export interface ScenarioResult {
  scenario_name: string;
  total_cost: string;
  funding_gap: string;
  monthly_emi: string;
  total_repayment: string;
  monthly_surplus: string;
  break_even_month: number | null;
  assumptions: string[];
  warnings: string[];
}

export interface ScenarioSimulationResponse {
  calculation_id: string;
  scenarios: {
    optimistic: ScenarioResult;
    expected: ScenarioResult;
    stress: ScenarioResult;
  };
  comparison: {
    cost_range: { min: string; max: string };
    emi_range: { min: string; max: string };
    surplus_range: { min: string; max: string };
  };
  calculation_version: string;
}

export interface ReportGenerationRequest {
  cost_calculation: EducationCostResponse;
  funding_gap: FundingGapResponse;
  loan_calculation: LoanCalculationResponse | null;
  roi_calculation: ROICalculationResponse | null;
  scenario_simulation: ScenarioSimulationResponse | null;
  selected_loan_product_id: string | null;
  manual_loan_assumptions: LoanCalculationRequest | null;
}

export interface ReportResponse {
  access_token: string;
  report_id: string;
  status: "generating" | "completed" | "failed";
  download_url: string | null;
  created_at: string;
}

export interface ApiErrorResponse {
  error: {
    code: string;
    message: string;
    details: Record<string, unknown>;
    request_id: string;
  };
}