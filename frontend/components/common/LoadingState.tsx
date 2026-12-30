import { cn } from "@/lib/utils";

interface LoadingStateProps {
  size?: "sm" | "md" | "lg";
  className?: string;
  text?: string;
}

export function LoadingState({ size = "md", className, text }: LoadingStateProps) {
  const sizeClasses = {
    sm: "h-6 w-6",
    md: "h-10 w-10",
    lg: "h-12 w-12",
  };

  return (
    <div className={cn("flex flex-col items-center justify-center py-8", className)}>
      <div
        className={cn(
          "animate-spin rounded-full border-3 border-primary-600 border-t-transparent",
          sizeClasses[size]
        )}
      />
      {text && <p className="mt-3 text-sm text-neutral-600">{text}</p>}
    </div>
  );
}

export function LoadingSpinner({ size = "md", className }: { size?: "sm" | "md" | "lg"; className?: string }) {
  const sizeClasses = {
    sm: "h-4 w-4 border-2",
    md: "h-6 w-6 border-2",
    lg: "h-8 w-8 border-3",
  };

  return (
    <div
      className={cn(
        "animate-spin rounded-full border-primary-600 border-t-transparent",
        sizeClasses[size],
        className
      )}
    />
  );
}

export function LoadingOverlay({ isLoading, children, text }: { isLoading: boolean; children: React.ReactNode; text?: string }) {
  return (
    <div className="relative">
      {children}
      {isLoading && (
        <div className="absolute inset-0 bg-white/80 flex items-center justify-center z-10">
          <LoadingState size="lg" text={text} />
        </div>
      )}
    </div>
  );
}