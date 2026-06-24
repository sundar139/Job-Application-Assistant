import { useRef, useState, type ChangeEvent, type DragEvent } from "react";

import type { DocumentKind } from "../../types/workflow";

const KIND_OPTIONS: Array<{ value: DocumentKind; label: string }> = [
  { value: "job_description", label: "Job description" },
  { value: "resume", label: "Base résumé / profile" },
  { value: "projects", label: "Projects.md" },
  { value: "experience", label: "Experience.md" },
  { value: "resume_template", label: "Résumé LaTeX template" },
  { value: "cover_letter_template", label: "Cover letter LaTeX template" },
  { value: "other", label: "Other" },
];

const SUPPORTED_EXTENSIONS = [".pdf", ".md", ".txt", ".docx", ".tex"];

function isSupported(file: File): boolean {
  const lower = file.name.toLowerCase();
  return SUPPORTED_EXTENSIONS.some((ext) => lower.endsWith(ext));
}

type FileDropzoneProps = {
  disabled?: boolean;
  onFiles: (files: File[], kind: DocumentKind) => void;
  onValidationError: (message: string) => void;
};

export function FileDropzone({ disabled, onFiles, onValidationError }: FileDropzoneProps): JSX.Element {
  const [kind, setKind] = useState<DocumentKind>("job_description");
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFiles = (fileList: FileList | null) => {
    if (!fileList || fileList.length === 0) {
      return;
    }
    const incoming = Array.from(fileList);
    const supported = incoming.filter(isSupported);
    const rejected = incoming.filter((file) => !isSupported(file));
    if (rejected.length > 0) {
      onValidationError(
        `Unsupported file type: ${rejected.map((file) => file.name).join(", ")}. Allowed: ${SUPPORTED_EXTENSIONS.join(", ")}.`,
      );
    }
    if (supported.length > 0) {
      onFiles(supported, kind);
    }
  };

  const onDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setDragging(false);
    if (disabled) {
      return;
    }
    handleFiles(event.dataTransfer.files);
  };

  const onChange = (event: ChangeEvent<HTMLInputElement>) => {
    handleFiles(event.target.files);
    event.target.value = "";
  };

  return (
    <div className="space-y-2">
      <label className="block text-xs uppercase tracking-wide text-slate-400" htmlFor="file-kind">
        File type
      </label>
      <select
        id="file-kind"
        value={kind}
        disabled={disabled}
        onChange={(event) => setKind(event.target.value as DocumentKind)}
        className="w-full rounded-md border border-surface-border bg-surface-muted px-3 py-2 text-sm text-slate-100 outline-none focus:ring focus:ring-accent-primary/40 disabled:opacity-50"
      >
        {KIND_OPTIONS.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>

      <div
        role="button"
        tabIndex={0}
        aria-disabled={disabled}
        onClick={() => !disabled && inputRef.current?.click()}
        onKeyDown={(event) => {
          if (!disabled && (event.key === "Enter" || event.key === " ")) {
            event.preventDefault();
            inputRef.current?.click();
          }
        }}
        onDragOver={(event) => {
          event.preventDefault();
          if (!disabled) {
            setDragging(true);
          }
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        className={`flex cursor-pointer flex-col items-center justify-center rounded-md border border-dashed px-4 py-6 text-center text-xs transition ${
          dragging ? "border-accent-primary bg-surface-muted" : "border-surface-border bg-surface-base"
        } ${disabled ? "cursor-not-allowed opacity-50" : "hover:border-accent-primary"}`}
      >
        <span className="text-slate-200">Drop files here or click to browse</span>
        <span className="mt-1 text-slate-500">{SUPPORTED_EXTENSIONS.join("  ·  ")}</span>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept={SUPPORTED_EXTENSIONS.join(",")}
          onChange={onChange}
          disabled={disabled}
          className="hidden"
          aria-label="Upload supporting files"
        />
      </div>
    </div>
  );
}
