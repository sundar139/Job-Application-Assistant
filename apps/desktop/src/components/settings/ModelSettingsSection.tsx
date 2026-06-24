import type { ModelSettings } from "../../types/settings";
import { TextSettingField } from "./SettingField";

type ModelSettingsSectionProps = {
  value: ModelSettings;
  onChange: (changes: Partial<ModelSettings>) => void;
};

export function ModelSettingsSection({ value, onChange }: ModelSettingsSectionProps): JSX.Element {
  return (
    <section aria-label="Model settings" className="space-y-3">
      <h3 className="text-sm font-semibold text-slate-200">Model Settings</h3>
      <TextSettingField
        label="JD parser model"
        value={value.jd_parser_model}
        onCommit={(next) => onChange({ jd_parser_model: next })}
      />
      <TextSettingField
        label="Fit scorer model"
        value={value.fit_scorer_model}
        onCommit={(next) => onChange({ fit_scorer_model: next })}
      />
      <TextSettingField
        label="Résumé generator model"
        value={value.resume_generator_model}
        onCommit={(next) => onChange({ resume_generator_model: next })}
      />
      <TextSettingField
        label="Cover letter generator model"
        value={value.cover_letter_generator_model}
        onCommit={(next) => onChange({ cover_letter_generator_model: next })}
      />
      <TextSettingField
        label="Embedding model"
        value={value.embedding_model}
        onCommit={(next) => onChange({ embedding_model: next })}
      />
    </section>
  );
}
