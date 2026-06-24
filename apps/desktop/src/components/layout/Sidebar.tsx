import { useMemo, useState, type MouseEvent } from "react";

import { useChats } from "../../hooks/useChats";
import { useChatStore } from "../../stores/chatStore";
import { ChatContextMenu } from "../chat/ChatContextMenu";
import { ChatList } from "../chat/ChatList";
import { Button } from "../common/Button";
import { Input } from "../common/Input";

type ContextState = {
  open: boolean;
  x: number;
  y: number;
  chatId: string | null;
};

const CLOSED_CONTEXT: ContextState = { open: false, x: 0, y: 0, chatId: null };

export function Sidebar(): JSX.Element {
  const {
    chats,
    query,
    selectedChatId,
    setQuery,
    setSelectedChatId,
    createNewChat,
    renameChat,
    removeExistingChat,
    formatTitle,
  } = useChats();

  const setInfoPanelOpen = useChatStore((state) => state.setInfoPanelOpen);

  const [context, setContext] = useState<ContextState>(CLOSED_CONTEXT);

  const contextChat = useMemo(
    () => chats.find((chat) => chat.id === context.chatId) ?? null,
    [chats, context.chatId],
  );

  const closeContext = () => setContext(CLOSED_CONTEXT);

  const handleRename = async () => {
    if (!contextChat) {
      return;
    }
    const nextCompany = window.prompt("Company name", contextChat.company_name ?? "") ?? "";
    const nextTitle = window.prompt("Job title", contextChat.job_title ?? "") ?? "";
    await renameChat(contextChat.id, nextCompany, nextTitle);
    closeContext();
  };

  const handleDelete = async () => {
    if (!contextChat) {
      return;
    }
    await removeExistingChat(contextChat.id);
    closeContext();
  };

  const handleShare = async () => {
    if (!contextChat) {
      return;
    }
    const summary = `${formatTitle(contextChat)}\nStatus: ${contextChat.status}`;
    await navigator.clipboard.writeText(summary);
    closeContext();
  };

  const handleInfo = () => {
    if (context.chatId) {
      setSelectedChatId(context.chatId);
    }
    setInfoPanelOpen(true);
    closeContext();
  };

  return (
    <div className="flex h-full flex-col gap-3 border-r border-surface-border bg-surface-panel p-3">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300">Chats</h2>
        <Button
          variant="primary"
          onClick={() => {
            void createNewChat();
          }}
        >
          New Chat
        </Button>
      </div>

      <Input
        aria-label="Search chats"
        placeholder="Search company, title, status, fit score, notes"
        value={query}
        onChange={(event) => setQuery(event.currentTarget.value)}
      />

      <ChatList
        chats={chats}
        selectedChatId={selectedChatId}
        formatTitle={formatTitle}
        onSelect={setSelectedChatId}
        onContextMenu={(chatId, event: MouseEvent<HTMLButtonElement>) => {
          event.preventDefault();
          setContext({ open: true, x: event.clientX, y: event.clientY, chatId });
        }}
      />

      <ChatContextMenu
        open={context.open}
        x={context.x}
        y={context.y}
        onClose={closeContext}
        onRename={() => {
          void handleRename();
        }}
        onDelete={() => {
          void handleDelete();
        }}
        onShare={() => {
          void handleShare();
        }}
        onInfo={handleInfo}
      />
    </div>
  );
}
