import { cn } from "@/lib/utils";
import { Check } from "lucide-react";

interface Step {
  id: string;
  label: string;
  href?: string;
  disabled?: boolean;
}

interface PlannerStepperProps {
  steps: Step[];
  currentStep: string;
  completedSteps: string[];
  onSelect?: (index:number)=>void;
  className?: string;
}

export function PlannerStepper({
  steps,
  currentStep,
  onSelect,
  completedSteps,
  className,
}: PlannerStepperProps) {
  return (
    <nav className={cn("w-full", className)} aria-label="Planner progress">
      <ol className="stepper" role="list">
        {steps.map((step, index) => {
          const isCompleted = completedSteps.includes(step.id);
          const isActive = step.id === currentStep;
          const isLast = index === steps.length - 1;

          return (
            <li key={step.id} className="stepper-step flex-1">
              <div className="relative">
                {!isLast && (
                  <div
                    className={cn(
                      "absolute top-3 left-1/2 w-full h-0.5 -translate-x-1/2 -z-10",
                      isCompleted ? "bg-success-500" : "bg-neutral-200"
                    )}
                  />
                )}
                <button
                  type="button"
                  className={cn(
                    "stepper-circle flex h-6 w-6 items-center justify-center rounded-full border-2 text-sm font-medium transition-all",
                    isCompleted
                      ? "bg-success-600 border-success-600 text-white"
                      : isActive
                      ? "bg-primary-600 border-primary-600 text-white"
                      : "bg-white border-neutral-300 text-neutral-600",
                    step.disabled && "opacity-50 cursor-not-allowed"
                  )}
                  disabled={step.disabled}
                  aria-label={"Go to "+step.label} onClick={()=>onSelect?.(index)}
                  aria-current={isActive ? "step" : undefined}
                >
                  {isCompleted ? <Check className="h-4 w-4" /> : index + 1}
                </button>
              </div>
              <span className={cn("stepper-label hidden md:block", isActive && "font-medium text-primary-700", isCompleted && "text-success-700")}>
                {step.label}
              </span>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}

export const PLANNER_STEPS: Step[] = [
  { id: "university", label: "University" },
  { id: "costs", label: "Costs" },
  { id: "funding", label: "Funding" },
  { id: "loans", label: "Loans" },
  { id: "repayment", label: "Repayment" },
  { id: "roi", label: "ROI" },
  { id: "scenarios", label: "Scenarios" },
  { id: "report", label: "Report" },
];