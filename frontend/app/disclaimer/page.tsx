import { PageContainer } from "@/components/layout/PageContainer";
export default function Page() {
  return (
    <PageContainer>
      <article className="container-main py-12 max-w-3xl">
        <h1 className="text-3xl font-bold mb-6">Financial disclaimer</h1>
        <p className="leading-7">
          Projections depend on your inputs and are not investment advice or a
          lending offer. Sample products may be outdated. Confirm eligibility,
          collateral, fees and rate changes with your lender. Outcomes including
          employment and salary cannot be guaranteed.
        </p>
      </article>
    </PageContainer>
  );
}
