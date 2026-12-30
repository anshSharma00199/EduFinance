"use client";

import { useEffect, useState } from "react";
import { notFound } from "next/navigation";
import { MapPin, Globe, GraduationCap, Calendar, DollarSign, ExternalLink } from "lucide-react";
import { api } from "@/lib/api-client";
import { formatCurrency } from "@/lib/formatters";
import { University, Course } from "@/types/api";
import { LoadingState, ErrorState, EmptyState, SourceDisclosure } from "@/components/common";
import { Button } from "@/components/ui/Button";
import { SourceRecordSchema } from "@/types/api";

interface UniversityDetailProps {
  slug: string;
}

export function UniversityDetail({ slug }: UniversityDetailProps) {
  const [university, setUniversity] = useState<University | null>(null);
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchUniversity();
  }, [slug]);

  const fetchUniversity = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.get(`/universities?search=${slug}&page_size=1`);
      const uni = response.items.find((u: University) => u.slug === slug);
      if (!uni) {
        throw new Error("University not found");
      }
      setUniversity(uni);
      const detailResponse = await api.get(`/universities/${uni.id}`);
      setCourses(detailResponse.courses || []);
    } catch (err: any) {
      setError(err.message || "University not found");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <LoadingState text="Loading university details..." />;
  }

  if (error) {
    return <ErrorState message={error} />;
  }

  if (!university) {
    return <EmptyState title="University not found" description="The university you're looking for doesn't exist or has been removed." />;
  }

  return (
    <div className="container-main py-8">
      <div className="mb-8">
        <nav className="flex items-center gap-2 text-sm text-neutral-500 mb-4">
          <a href="/universities" className="hover:text-primary-600">Universities</a>
          <span>/</span>
          <span className="text-neutral-900">{university.name}</span>
        </nav>
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-neutral-900 mb-2">{university.name}</h1>
            <div className="flex flex-wrap items-center gap-4 text-neutral-600">
              <span className="flex items-center gap-1">
                <MapPin className="h-4 w-4" />
                {university.city}
              </span>
              <span className="flex items-center gap-1">
                <Globe className="h-4 w-4" />
                <a href={university.website_url} target="_blank" rel="noopener noreferrer" className="hover:text-primary-600">
                  Official Website
                  <ExternalLink className="h-3.5 w-3.5 ml-1" />
                </a>
              </span>
            </div>
          </div>
        </div>
      </div>

      {university.description && (
        <div className="card p-6 mb-8">
          <h2 className="text-lg font-semibold text-neutral-900 mb-3">About</h2>
          <p className="text-neutral-600">{university.description}</p>
        </div>
      )}

      <div className="mb-8">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-neutral-900">Graduate Programs</h2>
          <span className="badge-primary">{courses.length} programs</span>
        </div>

        {courses.length > 0 ? (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {courses.map((course) => (
              <CourseCard key={course.id} course={course} />
            ))}
          </div>
        ) : (
          <EmptyState
            title="No programs available"
            description="This university doesn't have verified graduate programs in our database yet."
          />
        )}
      </div>

      <div className="card p-6">
        <h2 className="text-lg font-semibold text-neutral-900 mb-4">Data Sources</h2>
        <SourceDisclosure
          sources={[]}
          compact
        />
      </div>
    </div>
  );
}

function CourseCard({ course }: { course: Course }) {
  return (
    <div className="card p-5 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1">
          <h3 className="font-semibold text-neutral-900 mb-1">{course.name}</h3>
          <div className="flex flex-wrap items-center gap-3 text-sm text-neutral-500">
            <span className="flex items-center gap-1">
              <GraduationCap className="h-3.5 w-3.5" />
              {course.degree_type}
            </span>
            <span className="flex items-center gap-1">
              <BookOpen className="h-3.5 w-3.5" />
              {course.field_of_study}
            </span>
            <span className="flex items-center gap-1">
              <Calendar className="h-3.5 w-3.5" />
              {course.duration_months} months
            </span>
            <span className="flex items-center gap-1">
              <DollarSign className="h-3.5 w-3.5" />
              {course.currency_code}
            </span>
          </div>
        </div>
      </div>
      <a
        href={`/planner?university=${course.university_id}&course=${course.id}`}
        className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-primary-600 hover:text-primary-700"
      >
        Plan with this program
        <ChevronRight className="h-4 w-4" />
      </a>
    </div>
  );
}

import { BookOpen, ChevronRight } from "lucide-react";