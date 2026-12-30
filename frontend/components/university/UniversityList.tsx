"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import { Search, ChevronDown, MapPin, GraduationCap } from "lucide-react";
import {universities as allUniversities} from "@/lib/catalog";
import { api } from "@/lib/api-client";
import { University, PaginatedResponse } from "@/types/api";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { LoadingState, ErrorState, EmptyState } from "@/components/common";


export function UniversityList() {
  const [universities, setUniversities] = useState<University[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [city, setCity] = useState("");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [cities, setCities] = useState<string[]>([]);

  const serial=useRef(0);
  const fetchUniversities = useCallback(async () => {
    const current=++serial.current;
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({
        page: page.toString(),
        page_size: "20",
      });
      if (search) params.append("search", search);
      if (city) params.append("city", city);

      const response = await api.get<PaginatedResponse<University>>(`/universities?${params}`);
      if(current!==serial.current)return;
      setUniversities(response.items);
      setTotalPages(response.pagination.total_pages);
      setTotal(response.pagination.total);
    } catch {
      if(current!==serial.current)return;
      setError("Failed to load universities. Please try again.");
    } finally {
      if(current===serial.current)setLoading(false);
    }
  },[page, search, city]);

  const fetchCities = async () => {
    try {
      const response = {items:await allUniversities()};
      const uniqueCities = [...new Set(response.items.map((u) => u.city))].sort();
      setCities(uniqueCities);
    } catch {
      setError("Unable to load city filters.")
    }
  };

  useEffect(() => {
    fetchUniversities();

  }, [fetchUniversities]);

  useEffect(()=>{fetchCities()},[]);
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
  };

  const clearFilters = () => {
    setSearch("");
    setCity("");
    setPage(1);
  };

  if (loading && universities.length === 0) {
    return <LoadingState text="Loading universities..." />;
  }

  if (error) {
    return <ErrorState message={error} onRetry={fetchUniversities} />;
  }

  return (
    <div className="container-main py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-neutral-900 mb-2">University Directory</h1>
        <p className="text-neutral-600">
          Browse US universities offering graduate programs for Indian students.
        </p>
      </div>

      <form onSubmit={handleSearch} className="card p-4 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="md:col-span-2 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400 h-5 w-5" />
            <Input
              placeholder="Search by name or city..."
              value={search}
              onChange={(e) => {setSearch(e.target.value);setPage(1)}}
              className="pl-10"
            />
          </div>
          <div>
            <Select
              value={city}
              onChange={(e) => {setCity(e.target.value);setPage(1)}}
              placeholder="Filter by city"
              options={[{ value: "", label: "All Cities" }, ...cities.map((c) => ({ value: c, label: c }))]}
            />
          </div>
          <div className="flex gap-2">
            <Button type="submit" variant="primary">
              Search
            </Button>
            {(search || city) && (
              <Button type="button" variant="outline" onClick={clearFilters}>
                Clear
              </Button>
            )}
          </div>
        </div>
      </form>

      {!universities.length && <EmptyState title="No universities found" description="Try a different name or city."/>}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {universities.map((uni) => (
          <UniversityCard key={uni.id} university={uni} />
        ))}
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 mt-8">
          <Button
            variant="outline"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
          >
            Previous
          </Button>
          <span className="text-sm text-neutral-600">
            Page {page} of {totalPages} ({total} total)
          </span>
          <Button
            variant="outline"
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            disabled={page === totalPages}
          >
            Next
          </Button>
        </div>
      )}
    </div>
  );
}

function UniversityCard({ university }: { university: University }) {
  return (
    <article data-testid="university-card" className="card p-5 hover:shadow-md transition-shadow group">
      <div className="flex items-start gap-3">
        <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-100 text-primary-600 flex-shrink-0">
          <GraduationCap className="h-6 w-6" />
        </div>
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-neutral-900 group-hover:text-primary-600 transition-colors">
            {university.name}
          </h3>
          <div className="flex flex-wrap items-center gap-3 mt-2 text-sm text-neutral-500">
            <span className="flex items-center gap-1">
              <MapPin className="h-3.5 w-3.5" />
              {university.city}
            </span>
          </div>
        </div>
      </div>
      <a
        href={`/universities/${university.slug}`}
        className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-primary-600 hover:text-primary-700"
      >
        View Details
        <ChevronDown className="h-4 w-4" />
      </a>
    </article>
  );
}