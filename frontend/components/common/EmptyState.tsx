import { cn } from "@/lib/utils";
import { Search, Plus, FileText } from "lucide-react";
import { Button } from "@/components/ui/Button";
import Link from "next/link";

interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description: string;
  action?: {
    label: string;
    href?: string;
    onClick?: () => void;
    variant?: "primary" | "secondary" | "outline";
  };
  secondaryAction?: {
    label: string;
    href?: string;
    onClick?: () => void;
  };
  className?: string;
}

export function EmptyState({
  icon,
  title,
  description,
  action,
  secondaryAction,
  className,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center py-12 px-4 text-center",
        className
      )}
    >
      {icon ? (
        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-neutral-100 mb-6 text-neutral-400">
          {icon}
        </div>
      ) : (
        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-neutral-100 mb-6 text-neutral-400">
          <FileText className="h-8 w-8" />
        </div>
      )}
      <h3 className="text-lg font-medium text-neutral-900 mb-2">{title}</h3>
      <p className="text-neutral-600 mb-6 max-w-sm">{description}</p>
      <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
        {action && (
          <Button
            variant={action.variant || "primary"}
            onClick={action.onClick}
            asChild={!!action.href}
          >
            {action.href ? (
              <Link href={action.href}>{action.label}</Link>
            ) : (
              action.label
            )}
          </Button>
        )}
        {secondaryAction && (
          <Button variant="ghost" onClick={secondaryAction.onClick} asChild={!!secondaryAction.href}>
            {secondaryAction.href ? (
              <Link href={secondaryAction.href}>{secondaryAction.label}</Link>
            ) : (
              secondaryAction.label
            )}
          </Button>
        )}
      </div>
    </div>
  );
}

export function NoResultsFound({
  searchTerm,
  onClear,
}: {
  searchTerm?: string;
  onClear?: () => void;
}) {
  return (
    <EmptyState
      icon={<Search className="h-8 w-8" />}
      title="No results found"
      description={
        searchTerm
          ? `No matches for "${searchTerm}". Try adjusting your search or filters.`
          : "No items match your current filters. Try adjusting your search criteria."
      }
      action={onClear ? { label: "Clear filters", onClick: onClear, variant: "outline" } : undefined}
    />
  );
}