import type { UploadedFile } from "../../types/workflow";

const UPLOAD_LABELS: Record<UploadedFile["uploadStatus"], string> = {
  pending: "Pending",
  uploading: "Uploading…",
  uploaded: "Uploaded",
  failed: "Failed",
};

const STATUS_TONE: Record<UploadedFile["uploadStatus"], string> = {
  pending: "text-slate-400",
  uploading: "text-amber-300",
  uploaded: "text-emerald-300",
  failed: "text-rose-300",
};

type UploadedFileListProps = {
  files: UploadedFile[];
  onRemove: (localId: string) => void;
};

export function UploadedFileList({ files, onRemove }: UploadedFileListProps): JSX.Element | null {
  if (files.length === 0) {
    return null;
  }

  return (
    <ul className="space-y-2" aria-label="Uploaded files">
      {files.map((file) => (
        <li
          key={file.localId}
          className="rounded-md border border-surface-border bg-surface-base px-3 py-2 text-xs"
        >
          <div className="flex items-center justify-between gap-2">
            <span className="truncate font-medium text-slate-100">{file.filename}</span>
            <button
              type="button"
              onClick={() => onRemove(file.localId)}
              aria-label={`Remove ${file.filename}`}
              className="text-slate-400 transition hover:text-rose-300"
            >
              Remove
            </button>
          </div>
          <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-slate-400">
            <span className="rounded bg-surface-muted px-1.5 py-0.5 text-[11px] uppercase tracking-wide">
              {file.kind.replace(/_/g, " ")}
            </span>
            <span className={STATUS_TONE[file.uploadStatus]}>{UPLOAD_LABELS[file.uploadStatus]}</span>
            {file.extractionStatus === "success" ? (
              <span className="text-emerald-300">Extracted</span>
            ) : null}
          </div>
          {file.error ? <p className="mt-1 text-rose-300">{file.error}</p> : null}
          {file.textPreview ? (
            <p className="mt-1 line-clamp-2 text-slate-500">{file.textPreview}</p>
          ) : null}
        </li>
      ))}
    </ul>
  );
}
