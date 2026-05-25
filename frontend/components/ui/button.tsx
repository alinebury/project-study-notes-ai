"use client";

import * as React from "react";

import { cn } from "@/lib/utils";
import styles from "./button.module.css";

type ButtonVariant = "default" | "secondary" | "ghost";
type ButtonSize = "default" | "lg" | "icon";

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    Partial<{
      variant: ButtonVariant;
      size: ButtonSize;
    }> {}

const variantClassMap: Record<ButtonVariant, string> = {
  default: styles.variantDefault,
  secondary: styles.variantSecondary,
  ghost: styles.variantGhost,
};

const sizeClassMap: Record<ButtonSize, string> = {
  default: styles.sizeDefault,
  lg: styles.sizeLg,
  icon: styles.sizeIcon,
};

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "default", size = "default", ...props }, ref) => {
    return (
      <button
        className={cn(styles.button, variantClassMap[variant], sizeClassMap[size], className)}
        ref={ref}
        {...props}
      />
    );
  },
);
Button.displayName = "Button";

export { Button };
