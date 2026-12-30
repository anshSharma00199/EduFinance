"use client";

import { useEffect } from "react";
import Link from "next/link";
import { Home, RefreshCw, AlertTriangle } from "lucide-react";

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("Application error:", error);
  }, [error]);

  return (
    <div className="min-h-[60vh] flex items-center justify-center px-4">
      <div className="text-center">
        <div className="flex h-16 w-16 items-center justify-center rounded-full bg-danger-100 mx-auto mb-6">
          <AlertTriangle className="h-8 w-8 text-danger-600" />
        </div>
        <h1 className="text-2xl font-bold text-neutral-900 mb-4">Something went wrong</h1>
        <p className="text-neutral-600 mb-8 max-w-md mx-auto">
          We encountered an unexpected error. Please try refreshing the page or
          navigate back to the homepage.
        </p>
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <button
            onClick={reset}
            className="btn-primary"
          >
            <RefreshCw className="h-4 w-4 mr-2" />
            Try Again
          </button>
          <Link href="/" className="btn-outline">
            <Home className="h-4 w-4 mr-2" />
            Go Home
          </Link>
        </div>
      </div>
    </div>
  );
}