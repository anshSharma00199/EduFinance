import { notFound } from "next/navigation";
import { PageContainer } from "@/components/layout/PageContainer";
import { UniversityDetail } from "@/components/university/UniversityDetail";

export async function generateStaticParams() {
  return [];
}

export default async function UniversityDetailPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  
  return (
    <PageContainer>
      <UniversityDetail slug={slug} />
    </PageContainer>
  );
}