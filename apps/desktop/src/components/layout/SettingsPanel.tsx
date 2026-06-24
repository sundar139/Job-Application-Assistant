import { useSettings } from "../../hooks/useSettings";
import { ErrorBanner } from "../common/ErrorBanner";
import { ModelSettingsSection } from "../settings/ModelSettingsSection";
import { NotesSection } from "../settings/NotesSection";
import { PdfSettingsSection } from "../settings/PdfSettingsSection";
import { ReferencesSection } from "../settings/ReferencesSection";
import { SavedMemoriesSection } from "../settings/SavedMemoriesSection";

const SAVE_LABEL: Record<string, string> = {
  idle: "",
  saving: "Saving…",
  saved: "All changes saved",
  error: "Save failed",
};

export function SettingsPanel(): JSX.Element {
  const settings = useSettings();

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <p className="text-xs text-slate-400">
          Settings are stored on the local backend and cached for offline use.
        </p>
        <span
          role="status"
          className={`text-xs ${settings.saveState === "error" ? "text-rose-300" : "text-slate-400"}`}
        >
          {SAVE_LABEL[settings.saveState]}
        </span>
      </div>

      {settings.error ? <ErrorBanner message={settings.error} /> : null}

      <SavedMemoriesSection
        value={settings.settings.saved_memories}
        onChange={settings.updateSavedMemories}
        memories={settings.memories}
        onAddMemory={settings.addMemory}
        onRemoveMemory={settings.removeMemory}
      />
      <NotesSection notes={settings.notes} onAdd={settings.addNote} onRemove={settings.removeNote} />
      <ReferencesSection
        references={settings.references}
        onAdd={settings.addReference}
        onRemove={settings.removeReference}
      />
      <ModelSettingsSection value={settings.settings.model} onChange={settings.updateModel} />
      <PdfSettingsSection value={settings.settings.pdf} onChange={settings.updatePdf} />
    </div>
  );
}
