import { describe, it, expect } from "vitest";
import { formatCurrency, formatNumber, formatPercentage, formatDate, parseDecimalString, toDecimalString } from "@/lib/formatters";

describe("formatters", () => {
  describe("formatCurrency", () => {
    it("formats INR with rupee symbol", () => {
      expect(formatCurrency("1000000", "INR")).toBe("₹10,00,000.00");
      expect(formatCurrency(5000000, "INR")).toBe("₹50,00,000.00");
    });

    it("formats USD with dollar symbol", () => {
      expect(formatCurrency("10000", "USD")).toBe("$10,000.00");
      expect(formatCurrency(50000, "USD")).toBe("$50,000.00");
    });

    it("handles compact notation for large numbers", () => {
      expect(formatCurrency("10000000", "INR", { compact: true })).toBe("₹1.00 Cr");
      expect(formatCurrency("5000000", "INR", { compact: true })).toBe("₹50.00 L");
      expect(formatCurrency("1000000", "USD", { compact: true })).toBe("$1.00 M");
    });

    it("handles zero and negative values", () => {
      expect(formatCurrency("0", "INR")).toBe("₹0.00");
      expect(formatCurrency("-50000", "INR")).toBe("₹-50,000.00");
    });

    it("respects custom decimals", () => {
      expect(formatCurrency("1000.5", "INR", { decimals: 0 })).toBe("₹1,001");
      expect(formatCurrency("1000.555", "INR", { decimals: 3 })).toBe("₹1,000.555");
    });

    it("can hide symbol", () => {
      expect(formatCurrency("1000", "INR", { showSymbol: false })).toBe("1,000.00");
    });
  });

  describe("formatNumber", () => {
    it("formats numbers with Indian numbering system", () => {
      expect(formatNumber("1000000")).toBe("10,00,000");
      expect(formatNumber(5000000)).toBe("50,00,000");
    });

    it("handles decimals", () => {
      expect(formatNumber("1000.55", 2)).toBe("1,000.55");
    });
  });

  describe("formatPercentage", () => {
    it("formats decimal as percentage", () => {
      expect(formatPercentage("0.05")).toBe("5.00%");
      expect(formatPercentage(0.1)).toBe("10.00%");
      expect(formatPercentage("0.0555", 1)).toBe("5.6%");
    });
  });

  describe("formatDate", () => {
    it("formats ISO date strings", () => {
      expect(formatDate("2024-01-15")).toContain("Jan");
      expect(formatDate("2024-01-15")).toContain("15");
      expect(formatDate("2024-01-15")).toContain("2024");
    });

    it("handles Date objects", () => {
      const date = new Date("2024-06-20");
      expect(formatDate(date)).toContain("Jun");
      expect(formatDate(date)).toContain("20");
    });
  });

  describe("parseDecimalString", () => {
    it("parses valid decimal strings", () => {
      expect(parseDecimalString("1000")).toBe(1000);
      expect(parseDecimalString("1000.50")).toBe(1000.5);
      expect(parseDecimalString("0.05")).toBe(0.05);
    });

    it("returns 0 for invalid strings", () => {
      expect(parseDecimalString("abc")).toBe(0);
      expect(parseDecimalString("")).toBe(0);
    });
  });

  describe("toDecimalString", () => {
    it("converts numbers to fixed decimal strings", () => {
      expect(toDecimalString(1000, 4)).toBe("1000.0000");
      expect(toDecimalString("500.5", 4)).toBe("500.5000");
      expect(toDecimalString(0.05, 6)).toBe("0.050000");
    });
  });
});