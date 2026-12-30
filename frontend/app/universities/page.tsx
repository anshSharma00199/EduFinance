import { Suspense } from "react";
import { PageContainer } from "@/components/layout/PageContainer";
import { UniversityList } from "@/components/university/UniversityList";

export default function UniversitiesPage() {
  return (
    <PageContainer>
      <Suspense fallback={<div className="py-12 text-center">Loading universities...</div>}>
        <UniversityList />
      </Suspense>
    </PageContainer>
  );
}