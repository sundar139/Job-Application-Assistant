import type { MouseEvent } from "react";

import type { Chat } from "../../types/chat";

type ChatListItemProps = {
  chat: Chat;
  selected: boolean;
  title: string;
  onSelect: () => void;
  onContextMenu: (event: MouseEvent<HTMLButtonElement>) => void;
};

export function ChatListItem({ chat, selected, title, onSelect, onContextMenu }: ChatListItemProps): JSX.Element {
  return (
    <button
      type="button"
      onClick={onSelect}
      onContextMenu={onContextMenu}
      className={`w-full rounded-md border px-3 py-2 text-left transition ${
        selected
          ? "border-accent-primary bg-surface-muted"
          : "border-transparent bg-transparent hover:border-surface-border hover:bg-surface-muted"
      }`}
    >
      <p className="truncate text-sm font-medium text-slate-100">{title}</p>
      <p className="mt-1 truncate text-xs text-slate-400">{chat.status}</p>
    </button>
  );
}
