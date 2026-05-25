"use client";

import * as React from "react";

import { cn } from "@/lib/utils";
import styles from "./input.module.css";

const Input = React.forwardRef<HTMLInputElement, React.ComponentProps<"input">>(({ className, ...props }, ref) => {
  return <input className={cn(styles.input, className)} ref={ref} {...props} />;
});

Input.displayName = "Input";

export { Input };
