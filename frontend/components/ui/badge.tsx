import { cn } from "@/lib/utils";
import styles from "./badge.module.css";

export function Badge({
  className,
  children,
}: {
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <span
      className={cn(
        styles.badge,
        className,
      )}
    >
      {children}
    </span>
  );
}
