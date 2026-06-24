import type { ButtonHTMLAttributes } from "react";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "danger";
};

const variantClass: Record<NonNullable<ButtonProps["variant"]>, string> = {
  primary: "bg-accent-primary hover:bg-accent-subtle text-white",
  secondary: "bg-surface-muted hover:bg-surface-border text-slate-100",
  danger: "bg-rose-700 hover:bg-rose-600 text-white",
};

export function Button({ variant = "primary", className = "", ...props }: ButtonProps): JSX.Element {
  return (
    <button
      className={`rounded-md px-3 py-2 text-sm font-medium transition disabled:opacity-50 ${variantClass[variant]} ${className}`}
      {...props}
    />
  );
}
