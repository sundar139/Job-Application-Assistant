type ErrorBannerProps = {
  message: string;
  onDismiss?: () => void;
};

export function ErrorBanner({ message, onDismiss }: ErrorBannerProps): JSX.Element {
  return (
    <div
      role="alert"
      className="flex items-start justify-between gap-3 rounded-md border border-rose-700/60 bg-rose-950/40 px-3 py-2 text-sm text-rose-100"
    >
      <span>{message}</span>
      {onDismiss ? (
        <button
          type="button"
          onClick={onDismiss}
          aria-label="Dismiss error"
          className="text-rose-300 transition hover:text-rose-100"
        >
          ✕
        </button>
      ) : null}
    </div>
  );
}
