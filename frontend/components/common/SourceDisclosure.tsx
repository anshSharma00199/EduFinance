import { cn } from "@/lib/utils";
import { ExternalLink, Info, Shield } from "lucide-react";
import { SourceRecord } from "@/types/api";

interface SourceDisclosureProps {
  sources: SourceRecord[];
  className?: string;
  title?: string;
  compact?: boolean;
}

export function SourceDisclosure({
  sources,
  className,
  title = "Data Sources",
  compact = false,
}: SourceDisclosureProps) {
  if (!sources.length) return null;

  const uniqueSources = sources.reduce((acc, source) => {
    const key = source.data_source?.source_url || source.evidence_reference || source.id;
    if (!acc[key]) {
      acc[key] = source;
    }
    return acc;
  }, {} as Record<string, SourceRecord>);

  const sourceList = Object.values(uniqueSources);

  if (compact) {
    return (
      <div className={cn("text-sm text-neutral-600", className)}>
        <span className="font-medium text-neutral-900">Sources: </span>
        {sourceList.map((source, index) => (
          <span key={source.id} className="flex items-center gap-1">
            {source.data_source && (
              <a
                href={source.data_source.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-1 text-primary-600 hover:underline"
              >
                {source.data_source.source_name}
                <ExternalLink className="h-3 w-3" />
              </a>
            )}
            {source.evidence_reference && !source.data_source && (
              <span className="text-neutral-700">{source.evidence_reference}</span>
            )}
            {index < sourceList.length - 1 && <span className="text-neutral-400">, </span>}
          </span>
        ))}
      </div>
    );
  }

  return (
    <details className={cn("group", className)}>
      <summary className="flex items-center gap-2 cursor-pointer p-3 bg-neutral-50 rounded-lg">
        <Info className="h-5 w-5 text-neutral-500" />
        <span className="font-medium text-neutral-900">{title}</span>
        <span className="ml-auto text-sm text-neutral-500">{sourceList.length} source(s)</span>
      </summary>
      <div className="mt-3 space-y-2">
        {sourceList.map((source) => (
          <div
            key={source.id}
            className="p-3 bg-white border border-neutral-200 rounded-lg"
          >
            <div className="flex items-start gap-3">
              <Shield
                className={cn(
                  "h-5 w-5 flex-shrink-0 mt-0.5",
                  source.verification_status === "verified" && "text-success-600",
                  source.verification_status === "estimated" && "text-warning-600",
                  source.verification_status === "outdated" && "text-danger-600",
                  source.verification_status === "unverified" && "text-neutral-500"
                )}
              />
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  {source.data_source ? (
                    <a
                      href={source.data_source.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="font-medium text-primary-600 hover:underline flex items-center gap-1"
                    >
                      {source.data_source.source_name}
                      <ExternalLink className="h-3 w-3" />
                    </a>
                  ) : (
                    <span className="font-medium text-neutral-900">
                      {source.evidence_reference || "Internal source"}
                    </span>
                  )}
                  <span
                    className={cn(
                      "text-xs px-2 py-0.5 rounded-full",
                      source.verification_status === "verified" && "bg-success-100 text-success-700",
                      source.verification_status === "estimated" && "bg-warning-100 text-warning-700",
                      source.verification_status === "outdated" && "bg-danger-100 text-danger-700",
                      source.verification_status === "unverified" && "bg-neutral-100 text-neutral-700"
                    )}
                  >
                    {source.verification_status}
                  </span>
                </div>
                {source.data_source && (
                  <p className="mt-1 text-sm text-neutral-600 truncate">
                    {source.data_source.source_url}
                  </p>
                )}
                {(source.retrieved_at || source.verified_at) && (
                  <p className="mt-1 text-xs text-neutral-500">
                    {source.verified_at
                      ? `Verified: ${new Date(source.verified_at).toLocaleDateString()}`
                      : `Retrieved: ${new Date(source.retrieved_at).toLocaleDateString()}`}
                    {source.valid_until && ` • Valid until ${new Date(source.valid_until).toLocaleDateString()}`}
                  </p>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </details>
  );
}

export function VerificationBadge({ status }: { status: string }) {
  const config = {
    verified: { label: "Verified", className: "bg-success-100 text-success-700" },
    estimated: { label: "Estimated", className: "bg-warning-100 text-warning-700" },
    outdated: { label: "Outdated", className: "bg-danger-100 text-danger-700" },
    unverified: { label: "Unverified", className: "bg-neutral-100 text-neutral-700" },
  }[status] || { label: status, className: "bg-neutral-100 text-neutral-700" };

  return (
    <span className={cn("inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium", config.className)}>
      {config.label}
    </span>
  );
}