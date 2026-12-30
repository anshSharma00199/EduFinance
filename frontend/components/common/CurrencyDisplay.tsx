import { formatCurrency, CurrencyCode } from "@/lib/formatters";

interface CurrencyDisplayProps {
  amount: string | number;
  currency: CurrencyCode;
  compact?: boolean;
  showSymbol?: boolean;
  decimals?: number;
  className?: string;
  fallback?: string;
}

export function CurrencyDisplay({
  amount,
  currency,
  compact = false,
  showSymbol = true,
  decimals,
  className,
  fallback = "—",
}: CurrencyDisplayProps) {
  const numAmount = typeof amount === "string" ? parseFloat(amount) : amount;

  if (isNaN(numAmount)) {
    return <span className={className}>{fallback}</span>;
  }

  return (
    <span className={className}>
      {formatCurrency(numAmount, currency, { compact, showSymbol, decimals })}
    </span>
  );
}

export function CurrencyInput({
  value,
  onChange,
  currency,
  decimals = 2,
  className,
  disabled,
  required,
  placeholder,
  ...props
}: {
  value: string;
  onChange: (value: string) => void;
  currency: CurrencyCode;
  decimals?: number;
  className?: string;
  disabled?: boolean;
  required?: boolean;
  placeholder?: string;
} & React.InputHTMLAttributes<HTMLInputElement>) {
  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    let val = e.target.value.replace(/[^0-9.]/g, "");
    const parts = val.split(".");
    if (parts.length > 2) {
      val = parts[0] + "." + parts.slice(1).join("");
    }
    if (parts[1] && parts[1].length > decimals) {
      val = parts[0] + "." + parts[1].slice(0, decimals);
    }
    onChange(val);
  };

  return (
    <div className="relative">
      <span className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-500">
        {currency === "INR" ? "₹" : currency === "USD" ? "$" : currency}
      </span>
      <input
        type="text"
        value={value}
        onChange={handleChange}
        disabled={disabled}
        required={required}
        placeholder={placeholder}
        className={`pl-8 pr-4 py-2.5 rounded-lg border border-neutral-300 bg-white text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20 disabled:bg-neutral-100 disabled:text-neutral-500 ${className || ""}`}
        inputMode="decimal"
        {...props}
      />
    </div>
  );
}

export function CurrencySelector({
  value,
  onChange,
  currencies = ["INR", "USD"],
  className,
}: {
  value: CurrencyCode;
  onChange: (value: CurrencyCode) => void;
  currencies?: CurrencyCode[];
  className?: string;
}) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value as CurrencyCode)}
      className={`rounded-lg border border-neutral-300 bg-white px-4 py-2.5 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20 ${className || ""}`}
    >
      {currencies.map((currency) => (
        <option key={currency} value={currency}>
          {currency}
        </option>
      ))}
    </select>
  );
}