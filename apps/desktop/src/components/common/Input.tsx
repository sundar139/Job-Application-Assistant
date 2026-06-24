import type { InputHTMLAttributes } from "react";

export function Input(props: InputHTMLAttributes<HTMLInputElement>): JSX.Element {
  return (
    <input
      {...props}
      className={`w-full rounded-md border border-surface-border bg-surface-muted px-3 py-2 text-sm text-slate-100 outline-none ring-accent-primary/40 placeholder:text-slate-400 focus:ring ${props.className ?? ""}`}
    />
  );
}
