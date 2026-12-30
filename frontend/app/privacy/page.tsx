import { PageContainer } from "@/components/layout/PageContainer";
export default function Page() {
  return (
    <PageContainer>
      <article className="container-main py-12 max-w-3xl">
        <h1 className="text-3xl font-bold mb-6">Privacy</h1>
        <p className="leading-7">
          The calculators send your inputs to the API. Continuing from a
          calculator temporarily transfers results via tab storage. Generating a
          report stores an anonymous plan and PDF. Your access token stays on
          the report screen and downloads expire after one hour. Delete the
          report and plan before leaving that screen to remove them early. An
          hourly cleanup removes reports older than seven days and plans older
          than thirty days. Do not enter names, bank details or identification
          numbers.
        </p>
      </article>
    </PageContainer>
  );
}
