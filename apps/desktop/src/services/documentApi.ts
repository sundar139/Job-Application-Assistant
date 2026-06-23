import { requestUpload } from "./apiClient";
import type { DocumentMetadata } from "../types/workflow";

export function uploadDocument(
  chatId: string,
  file: File,
  documentKind?: string,
  signal?: AbortSignal,
): Promise<DocumentMetadata> {
  return requestUpload<DocumentMetadata>(
    `/api/chats/${chatId}/documents`,
    {
      file,
      fields: {
        document_kind: documentKind,
      },
    },
    signal,
  );
}
