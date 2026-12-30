import { describe, it, expect } from "vitest";
import { cn, clamp, slugify, truncate, groupBy, sortBy, uniqueBy, chunk } from "@/lib/utils";

describe("utils", () => {
  describe("cn", () => {
    it("merges class names correctly", () => {
      expect(cn("base", "added")).toBe("base added");
      expect(cn("base", false && "conditional")).toBe("base");
      expect(cn("base", { conditional: true })).toBe("base conditional");
    });

    it("handles tailwind merge conflicts", () => {
      expect(cn("p-2 p-4")).toBe("p-4");
      expect(cn("text-red-500 text-blue-500")).toBe("text-blue-500");
    });
  });

  describe("clamp", () => {
    it("clamps values within range", () => {
      expect(clamp(5, 0, 10)).toBe(5);
      expect(clamp(-5, 0, 10)).toBe(0);
      expect(clamp(15, 0, 10)).toBe(10);
    });
  });

  describe("slugify", () => {
    it("converts text to URL-friendly slugs", () => {
      expect(slugify("Hello World")).toBe("hello-world");
      expect(slugify("Test@#$%^&*()")).toBe("test");
      expect(slugify("Multiple   Spaces")).toBe("multiple-spaces");
      expect(slugify("---leading-and-trailing---")).toBe("leading-and-trailing");
    });
  });

  describe("truncate", () => {
    it("truncates long strings", () => {
      expect(truncate("Hello World", 8)).toBe("Hello Wo...");
      expect(truncate("Short", 10)).toBe("Short");
    });
  });

  describe("groupBy", () => {
    it("groups array by key", () => {
      const data = [
        { category: "A", value: 1 },
        { category: "B", value: 2 },
        { category: "A", value: 3 },
      ];
      const grouped = groupBy(data, "category");
      expect(grouped.A).toHaveLength(2);
      expect(grouped.B).toHaveLength(1);
    });
  });

  describe("sortBy", () => {
    it("sorts array by key", () => {
      const data = [{ value: 3 }, { value: 1 }, { value: 2 }];
      expect(sortBy(data, "value")).toEqual([{ value: 1 }, { value: 2 }, { value: 3 }]);
      expect(sortBy(data, "value", "desc")).toEqual([{ value: 3 }, { value: 2 }, { value: 1 }]);
    });
  });

  describe("uniqueBy", () => {
    it("removes duplicates by key", () => {
      const data = [{ id: 1 }, { id: 2 }, { id: 1 }, { id: 3 }];
      expect(uniqueBy(data, "id")).toHaveLength(3);
    });
  });

  describe("chunk", () => {
    it("splits array into chunks", () => {
      expect(chunk([1, 2, 3, 4, 5], 2)).toEqual([[1, 2], [3, 4], [5]]);
      expect(chunk([1, 2, 3], 3)).toEqual([[1, 2, 3]]);
      expect(chunk([], 2)).toEqual([]);
    });
  });
});