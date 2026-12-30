import { PageContainer } from "@/components/layout/PageContainer";
export default function Page() {
  return (
    <PageContainer>
      <article className="container-main py-12 max-w-3xl">
        <h1 className="text-3xl font-bold mb-6">Terms of use</h1>
        <p className="leading-7">
          Use these estimates for personal budgeting. You are responsible for
          checking current tuition, exchange rates, repayment terms and costs
          before making a commitment. The platform does not issue loans or
          accept applications.
        </p>
      </article>
    </PageContainer>
  );
}
