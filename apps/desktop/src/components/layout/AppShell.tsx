import { useState } from "react";

import { ChatInfoPanel } from "../chat/ChatInfoPanel";
import { Button } from "../common/Button";
import { Modal } from "../common/Modal";
import { useChatStore } from "../../stores/chatStore";
import { ArtifactPanel } from "./ArtifactPanel";
import { MainPanel } from "./MainPanel";
import { SettingsPanel } from "./SettingsPanel";
import { Sidebar } from "./Sidebar";

export function AppShell(): JSX.Element {
  const [settingsOpen, setSettingsOpen] = useState(false);
  const infoPanelOpen = useChatStore((state) => state.infoPanelOpen);
  const setInfoPanelOpen = useChatStore((state) => state.setInfoPanelOpen);

  return (
    <div className="flex h-screen flex-col bg-surface-base text-slate-100">
      <header className="flex items-center justify-between border-b border-surface-border bg-surface-panel px-4 py-3">
        <h1 className="text-base font-semibold tracking-tight">Job Application Assistant</h1>
        <div className="flex items-center gap-3">
          <span className="text-xs text-slate-400">Local-first workspace</span>
          <Button variant="secondary" onClick={() => setSettingsOpen(true)}>
            Settings
          </Button>
        </div>
      </header>

      <div className="grid min-h-0 flex-1 grid-cols-[300px_minmax(0,1fr)_400px]">
        <Sidebar />
        <MainPanel />
        <ArtifactPanel />
      </div>

      <Modal open={settingsOpen} title="Settings" onClose={() => setSettingsOpen(false)}>
        <SettingsPanel />
      </Modal>

      <Modal
        open={infoPanelOpen}
        title="Chat info"
        onClose={() => setInfoPanelOpen(false)}
      >
        <ChatInfoPanel />
      </Modal>
    </div>
  );
}
