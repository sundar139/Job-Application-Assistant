import type { PdfSettings } from "../../types/settings";
import { TextSettingField } from "./SettingField";

type PdfSettingsSectionProps = {
  value: PdfSettings;
  onChange: (changes: Partial<PdfSettings>) => void;
};

const selectClass =
  "w-full rounded-md border border-surface-border bg-surface-muted px-3 py-2 text-sm text-slate-100 outline-none focus:ring focus:ring-accent-primary/40";

export function PdfSettingsSection({ value, onChange }: PdfSettingsSectionProps): JSX.Element {
  return (
    <section aria-label="PDF settings" className="space-y-3">
      <h3 className="text-sm font-semibold text-slate-200">PDF Settings</h3>
      <TextSettingField
        label="Résumé template"
        value={value.resume_template}
        onCommit={(next) => onChange({ resume_template: next })}
      />
      <TextSettingField
        label="Cover letter template"
        value={value.cover_letter_template}
        onCommit={(next) => onChange({ cover_letter_template: next })}
      />

      <label className="flex items-center gap-2 text-sm text-slate-200">
        <input
          type="checkbox"
          checked={value.enforce_one_page}
          onChange={(event) => onChange({ enforce_one_page: event.currentTarget.checked })}
        />
        Enforce one page
      </label>

      <label className="block space-y-1">
        <span className="text-xs uppercase tracking-wide text-slate-400">Compile engine</span>
        <select
          className={selectClass}
          value={value.compile_engine}
          onChange={(event) => onChange({ compile_engine: event.currentTarget.value })}
        >
          <option value="tectonic">tectonic</option>
          <option value="pdflatex">pdflatex</option>
          <option value="xelatex">xelatex</option>
        </select>
      </label>

      <label className="block space-y-1">
        <span className="text-xs uppercase tracking-wide text-slate-400">Font size mode</span>
        <select
          className={selectClass}
          value={value.font_size_mode}
          onChange={(event) => onChange({ font_size_mode: event.currentTarget.value })}
        >
          <option value="compact">compact</option>
          <option value="standard">standard</option>
          <option value="relaxed">relaxed</option>
        </select>
      </label>

      <label className="block space-y-1">
        <span className="text-xs uppercase tracking-wide text-slate-400">Margin mode</span>
        <select
          className={selectClass}
          value={value.margin_mode}
          onChange={(event) => onChange({ margin_mode: event.currentTarget.value })}
        >
          <option value="tight">tight</option>
          <option value="standard">standard</option>
          <option value="wide">wide</option>
        </select>
      </label>
    </section>
  );
}
