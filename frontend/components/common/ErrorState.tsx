import { cn } from "@/lib/utils";
import { AlertTriangle, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/Button";

interface ErrorStateProps {
  message?: string;
  onRetry?: () => void;
  className?: string;
  dismissible?: boolean;
  onDismiss?: () => void;
}

export function ErrorState({
  message = "Something went wrong. Please try again.",
  onRetry,
  className,
  dismissible = false,
  onDismiss,
}: ErrorStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center p-6 bg-danger-50 border border-danger-200 rounded-xl",
        className
      )}
      role="alert"
    >
      <div className="flex h-12 w-12 items-center justify-center rounded-full bg-danger-100 mb-4">
        <AlertTriangle className="h-6 w-6 text-danger-600" />
      </div>
      <p className="text-center text-danger-800 mb-4">{message}</p>
      <div className="flex gap-3">
        {onRetry && (
          <Button variant="primary" onClick={onRetry} className="gap-2">
            <RefreshCw className="h-4 w-4" />
            Try Again
          </Button>
        )}
        {dismissible && onDismiss && (
          <Button variant="ghost" onClick={onDismiss}>
            Dismiss
          </Button>
        )}
      </div>
    </div>
  );
}

export function InlineError({ message, className }: { message: string; className?: string }) {
  return (
    <div
      className={cn(
        "flex items-center gap-2 p-3 bg-danger-50 border border-danger-200 rounded-lg text-danger-800 text-sm",
        className
      )}
      role="alert"
    >
      <AlertTriangle className="h-4 w-4 flex-shrink-0" />
      <span>{message}</span>
    </div>
  );
}

export function FieldError({ message }: { message: string }) {
  return (
    <p className="text-sm text-danger-600 mt-1 flex items-center gap-1">
      <AlertTriangle className="h-3 w-3" />
      {message}
    </p>
  );
}