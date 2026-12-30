"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { api } from "@/lib/api-client";
import type { LoanProduct } from "@/types/api";
import { PageContainer } from "@/components/layout/PageContainer";
import { formatCurrency } from "@/lib/formatters";
export default function Product() {
  const { id } = useParams<{ id: string }>();
  const [product, load] = useState<LoanProduct>();
  const [error, fail] = useState("");
  useEffect(() => {
    let current = true;
    api
      .get<LoanProduct>("/loans/products/" + encodeURIComponent(id))
      .then((p) => {
        if (current) load(p);
      })
      .catch((e) => {
        if (current) fail(e.message);
      });
    return () => {
      current = false;
    };
  }, [id]);
  const t = product?.latest_term;
  return (
    <PageContainer>
      <div className="container-main py-10">
        <article className="card p-6 space-y-4">
          {error ? (
            <p role="alert">{error}</p>
          ) : product ? (
            <>
              <h1 className="text-2xl font-bold">{product.product_name}</h1>
              <p>{product.lender.name}</p>
              <p>
                Loan range{" "}
                {formatCurrency(product.min_loan_amount, product.currency)} –{" "}
                {formatCurrency(product.max_loan_amount, product.currency)}
              </p>
              {t ? (
                <>
                  <p>
                    {t.interest_rate_min}% to {t.interest_rate_max}% ·{" "}
                    {t.interest_type}
                  </p>
                  <p>
                    Processing fee{" "}
                    {formatCurrency(t.processing_fee, product.currency)}
                  </p>
                  <p>
                    {t.repayment_tenure_months} repayment months ·{" "}
                    {t.moratorium_months} moratorium months
                  </p>
                  <p>
                    Collateral —{" "}
                    {t.collateral_requirement || "Confirm with lender"}
                  </p>
                  <p>
                    Terms dated {t.effective_from} · {t.verification_status}.
                    Confirm your offer with the lender.
                  </p>
                </>
              ) : (
                <p>No current terms available.</p>
              )}
              <a className="btn-outline" href={product.lender.website_url}>
                Visit lender
              </a>
            </>
          ) : (
            <p>Loading loan…</p>
          )}
          <div>
            <a className="btn-primary" href="/loans">
              Compare loans
            </a>
          </div>
        </article>
      </div>
    </PageContainer>
  );
}
