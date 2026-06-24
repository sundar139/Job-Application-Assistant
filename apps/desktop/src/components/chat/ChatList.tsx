import type { MouseEvent } from "react";

import type { Chat } from "../../types/chat";
import { ChatListItem } from "./ChatListItem";

type ChatListProps = {
  chats: Chat[];
  selectedChatId: string | null;
  formatTitle: (chat: Chat) => string;
  onSelect: (chatId: string) => void;
  onContextMenu: (chatId: string, event: MouseEvent<HTMLButtonElement>) => void;
};

export function ChatList({
  chats,
  selectedChatId,
  formatTitle,
  onSelect,
  onContextMenu,
}: ChatListProps): JSX.Element {
  if (chats.length === 0) {
    return (
      <p className="px-1 py-6 text-center text-xs text-slate-400">
        No chats yet. Select New Chat to start an application.
      </p>
    );
  }

  return (
    <div className="flex-1 space-y-2 overflow-y-auto pr-1" role="list" aria-label="Chats">
      {chats.map((chat) => (
        <ChatListItem
          key={chat.id}
          chat={chat}
          selected={chat.id === selectedChatId}
          title={formatTitle(chat)}
          onSelect={() => onSelect(chat.id)}
          onContextMenu={(event: MouseEvent<HTMLButtonElement>) => onContextMenu(chat.id, event)}
        />
      ))}
    </div>
  );
}
