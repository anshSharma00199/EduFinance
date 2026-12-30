export const CURRENCIES = {
  USD: { code: "USD", symbol: "$", name: "US Dollar", decimals: 2 },
  INR: { code: "INR", symbol: "₹", name: "Indian Rupee", decimals: 2 },
  EUR: { code: "EUR", symbol: "€", name: "Euro", decimals: 2 },
  GBP: { code: "GBP", symbol: "£", name: "British Pound", decimals: 2 },
} as const;

export type CurrencyCode = keyof typeof CURRENCIES;

export const DEGREE_TYPES = [
  "Master of Science (MS)",
  "Master of Engineering (MEng)",
  "Master of Business Administration (MBA)",
  "Master of Arts (MA)",
  "Master of Public Health (MPH)",
  "Master of Computer Science (MCS)",
  "Other Master's",
] as const;

export const FIELD_OF_STUDY = [
  "Computer Science",
  "Electrical Engineering",
  "Mechanical Engineering",
  "Civil Engineering",
  "Chemical Engineering",
  "Business Administration",
  "Data Science",
  "Artificial Intelligence",
  "Public Health",
  "Economics",
  "Finance",
  "Other",
] as const;

export const ACCOMMODATION_TYPES = [
  { value: "on_campus", label: "On-Campus Housing" },
  { value: "off_campus_shared", label: "Off-Campus Shared" },
  { value: "off_campus_private", label: "Off-Campus Private" },
  { value: "homestay", label: "Homestay" },
] as const;

export const EXPENSE_CATEGORIES = [
  { value: "tuition", label: "Tuition Fees" },
  { value: "living_expenses", label: "Living Expenses" },
  { value: "insurance", label: "Health Insurance" },
  { value: "travel", label: "Travel" },
  { value: "visa_fees", label: "Visa Fees" },
  { value: "books_supplies", label: "Books & Supplies" },
  { value: "emergency_reserve", label: "Emergency Reserve" },
  { value: "one_time_fees", label: "One-Time Fees" },
] as const;

export const VERIFICATION_STATUS = [
  { value: "verified", label: "Verified", color: "success" },
  { value: "unverified", label: "Unverified", color: "warning" },
  { value: "outdated", label: "Outdated", color: "danger" },
  { value: "estimated", label: "Estimated", color: "neutral" },
] as const;

export const SCENARIOS = [
  { value: "optimistic", label: "Optimistic", color: "success" },
  { value: "expected", label: "Expected", color: "primary" },
  { value: "stress", label: "Stress", color: "danger" },
] as const;

export const CALCULATION_VERSION = "1.0.0";

export const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB

export const API_TIMEOUT = 30000; // 30 seconds