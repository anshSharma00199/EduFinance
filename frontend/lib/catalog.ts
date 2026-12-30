import { api } from "./api-client";
import type { University, Course, PaginatedResponse } from "@/types/api";

export async function universities() {
  const rows: University[] = [];
  for (let page = 1; ; page++) {
    const result = await api.get<PaginatedResponse<University>>(
      "/universities?page_size=100&page=" + page,
    );
    rows.push(...result.items);
    if (page >= result.pagination.total_pages) return rows;
  }
}
export function programs(id: string) {
  return api.get<{ university: University; courses: Course[] }>(
    "/universities/" + encodeURIComponent(id),
  );
}
