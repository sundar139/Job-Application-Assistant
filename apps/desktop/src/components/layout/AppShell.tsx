import { ChatInfoPanel } from "../chat/ChatInfoPanel";
import { Sidebar } from "./Sidebar";

export function AppShell(): JSX.Element {
  return (
    <div className="flex h-screen flex-col bg-surface-base text-slate-100">
      <header className="flex items-center justify-between border-b border-surface-border bg-surface-panel px-4 py-3">
        <h1 className="text-base font-semibold tracking-tight">Job Application Assistant</h1>
        <span className="text-xs text-slate-400">Local-first workspace</span>
      </header>

      <div className="grid min-h-0 flex-1 grid-cols-[320px_1fr_320px]">
        <Sidebar />
        <main className="flex items-center justify-center border-x border-surface-border bg-surface-base p-6">
          <div className="w-full max-w-3xl rounded-xl border border-surface-border bg-surface-panel p-8">
            <h2 className="text-2xl font-semibold tracking-tight">Workflow Chat</h2>
            <p className="mt-2 text-sm text-slate-300">
              Sidebar search, context actions, and chat metadata panel are available.
            </p>
          </div>
        </main>
        <ChatInfoPanel />
      </div>
    </div>
  );
}
