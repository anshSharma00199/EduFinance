import { MetadataRoute } from "next";

export default function robots(): MetadataRoute.Robots {
  const baseUrl = "https://edufinance.ai";

  return {
    rules: {
      userAgent: "*",
      allow: [
        "/",
        "/universities",
        "/calculators/education-cost",
        "/calculators/education-loan-emi",
        "/calculators/funding-gap",
        "/loans",
        "/guides",
      ],
      disallow: [
        "/planner/",
        "/api/",
        "/_next/",
        "/static/",
      ],
    },
    sitemap: `${baseUrl}/sitemap.xml`,
  };
}