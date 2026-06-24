type LoadingStateProps = {
  label?: string;
};

export function LoadingState({ label = "Loading…" }: LoadingStateProps): JSX.Element {
  return (
    <div className="flex items-center gap-2 p-4 text-sm text-slate-400" role="status">
      <span className="h-3 w-3 animate-pulse rounded-full bg-accent-primary" aria-hidden="true" />
      {label}
    </div>
  );
}
