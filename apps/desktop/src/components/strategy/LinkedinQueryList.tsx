import { useState } from "react";

import { copyToClipboard } from "../../lib/clipboard";
import type { LinkedinQuery } from "../../types/networking";
import { Button } from "../common/Button";

type LinkedinQueryListProps = {
  queries: LinkedinQuery[];
};

function QueryRow({ query }: { query: LinkedinQuery }): JSX.Element {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    const ok = await copyToClipboard(query.query);
    setCopied(ok);
  };

  return (
    <li className="space-y-1 rounded-md border border-surface-border bg-surface-base p-2">
      <div className="flex items-start justify-between gap-2">
        <code className="break-all text-xs text-slate-100">{query.query}</code>
        <Button type="button" variant="secondary" onClick={handleCopy}>
          {copied ? "Copied" : "Copy"}
        </Button>
      </div>
      <p className="text-[11px] text-slate-400">{query.rationale}</p>
    </li>
  );
}

export function LinkedinQueryList({ queries }: LinkedinQueryListProps): JSX.Element {
  return (
    <section className="space-y-2" aria-label="LinkedIn search queries">
      <h3 className="text-sm font-semibold text-slate-100">Manual LinkedIn search queries</h3>
      <p className="rounded-md border border-surface-border bg-surface-muted px-3 py-2 text-[11px] text-slate-300">
        Manual search only. Paste each query into a search engine yourself. This app never
        scrapes, automates, or connects to LinkedIn.
      </p>
      {queries.length === 0 ? (
        <p className="text-xs text-slate-400">No search queries generated yet.</p>
      ) : (
        <ul className="space-y-2">
          {queries.map((query, index) => (
            <QueryRow key={`${query.category}-${index}`} query={query} />
          ))}
        </ul>
      )}
    </section>
  );
}
