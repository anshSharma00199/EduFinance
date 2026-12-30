import { CURRENCIES, CurrencyCode } from "./constants";

export function formatCurrency(
  amount: string | number,
  currency: string = "INR",
  options: {
    compact?: boolean;
    showSymbol?: boolean;
    decimals?: number;
  } = {}
): string {
  const { compact = false, showSymbol = true, decimals } = options;
  const currencyInfo = CURRENCIES[currency as CurrencyCode] ?? {symbol: currency+" ", decimals: 2};
  const numAmount = typeof amount === "string" ? parseFloat(amount) : amount;

  if (isNaN(numAmount)) {
    return showSymbol ? `${currencyInfo.symbol}0` : "0";
  }

  const displayDecimals = decimals ?? currencyInfo.decimals;

  if (compact && Math.abs(numAmount) >= 100000) {
    return formatCompactCurrency(numAmount, currency, showSymbol);
  }

  const formatted = new Intl.NumberFormat("en-IN", {
    minimumFractionDigits: displayDecimals,
    maximumFractionDigits: displayDecimals,
  }).format(numAmount);

  return showSymbol ? `${currencyInfo.symbol}${formatted}` : formatted;
}

function formatCompactCurrency(
  amount: number,
  currency: string,
  showSymbol: boolean
): string {
  const currencyInfo = CURRENCIES[currency as CurrencyCode] ?? {symbol: currency+" ", decimals: 2};
  const absAmount = Math.abs(amount);
  let formatted: string;
  let suffix = "";

  if (currency !== "INR" && absAmount >= 1000000) {formatted=(absAmount/1000000).toFixed(2);suffix=" M";} else if (absAmount >= 10000000) {
    formatted = (absAmount / 10000000).toFixed(2);
    suffix = " Cr";
  } else if (currency === "INR" && absAmount >= 100000) {
    formatted = (absAmount / 100000).toFixed(2);
    suffix = " L";
  } else if (absAmount >= 1000) {
    formatted = (absAmount / 1000).toFixed(1);
    suffix = " K";
  } else {
    formatted = absAmount.toFixed(currencyInfo.decimals);
  }

  const sign = amount < 0 ? "-" : "";
  return showSymbol ? `${sign}${currencyInfo.symbol}${formatted}${suffix}` : `${sign}${formatted}${suffix}`;
}

export function formatNumber(
  value: string | number,
  decimals = 0
): string {
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num)) return "0";

  return new Intl.NumberFormat("en-IN", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(num);
}

export function formatPercentage(
  value: string | number,
  decimals = 2
): string {
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num)) return "0%";

  return `${new Intl.NumberFormat("en-IN", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(num * 100)}%`;
}

export function formatDate(
  date: string | Date,
  options: Intl.DateTimeFormatOptions = {
    year: "numeric",
    month: "short",
    day: "numeric",
  }
): string {
  const d = typeof date === "string" ? new Date(date) : date;
  if (isNaN(d.getTime())) return "Invalid date";

  return new Intl.DateTimeFormat("en-IN", options).format(d);
}

export function formatDateTime(
  date: string | Date,
  options: Intl.DateTimeFormatOptions = {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }
): string {
  return formatDate(date, options);
}

export function parseDecimalString(value: string): number {
  return parseFloat(value) || 0;
}

export function toDecimalString(value: number | string, decimals = 4): string {
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num)) return "0".padEnd(decimals + 2, "0");
  return num.toFixed(decimals);
}export type {CurrencyCode} from "./constants";
