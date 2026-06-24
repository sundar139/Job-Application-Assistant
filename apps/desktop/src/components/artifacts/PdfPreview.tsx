import { backendUrl } from "../../services/apiClient";
import type { RenderingArtifact } from "../../types/artifacts";

type PdfPreviewProps = {
  artifact: RenderingArtifact | null;
};

export function PdfPreview({ artifact }: PdfPreviewProps): JSX.Element {
  if (!artifact) {
    return (
      <div className="rounded-md border border-surface-border bg-surface-base p-4 text-xs text-slate-400">
        No rendered PDF yet. Run “Render documents” after generating a résumé to preview it here.
      </div>
    );
  }

  const { artifact: meta, compile_result: compile } = artifact;
  const pdfAvailable = meta.compile_success && Boolean(meta.pdf_path);

  if (!pdfAvailable) {
    return (
      <div
        role="status"
        className="space-y-1 rounded-md border border-amber-700/50 bg-amber-950/20 p-4 text-xs text-amber-100"
      >
        <p className="font-medium">PDF preview unavailable.</p>
        <p>
          The LaTeX source was generated, but no PDF was produced. A LaTeX compiler
          {compile.compiler ? ` (${compile.compiler})` : " (tectonic or pdflatex)"} may not be
          installed on this machine.
        </p>
        {compile.errors.length > 0 ? (
          <p className="text-amber-200">First error: {compile.errors[0].message}</p>
        ) : null}
      </div>
    );
  }

  const src = `${backendUrl()}/api/artifacts/${meta.artifact_id}/download`;

  return (
    <object
      data={src}
      type="application/pdf"
      aria-label={`${meta.artifact_type} PDF preview`}
      className="h-[28rem] w-full rounded-md border border-surface-border bg-white"
    >
      <p className="p-4 text-xs text-slate-400">
        Unable to display the PDF inline.{" "}
        <a href={src} className="text-accent-primary underline">
          Open it in a new window
        </a>
        .
      </p>
    </object>
  );
}
