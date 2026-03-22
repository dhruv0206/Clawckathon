import { cn } from "@/lib/utils";

/**
 * ClawForge logo mark (compact version).
 */
export function ArkenosLogoMark({ className }: { className?: string }) {
  return (
    <span className={cn("shrink-0 font-bold tracking-tight text-current", className)}>
      CF
    </span>
  );
}

/**
 * Full ClawForge logo (wordmark).
 */
export function ArkenosLogo({ className }: { className?: string }) {
  return (
    <span className={cn("shrink-0 font-bold tracking-tight text-current", className)}>
      ClawForge
    </span>
  );
}
