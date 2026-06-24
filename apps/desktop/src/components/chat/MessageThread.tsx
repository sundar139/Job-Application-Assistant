import type { Message } from "../../types/chat";

type MessageThreadProps = {
  messages: Message[];
};

export function MessageThread({ messages }: MessageThreadProps): JSX.Element {
  if (messages.length === 0) {
    return (
      <p className="text-xs text-slate-500">
        No messages yet. Paste a job description or add a note to begin.
      </p>
    );
  }

  return (
    <ul className="space-y-3" aria-label="Conversation">
      {messages.map((message) => (
        <li
          key={message.id}
          className={`max-w-[80%] rounded-lg px-3 py-2 text-sm ${
            message.role === "user"
              ? "ml-auto bg-accent-primary/20 text-slate-100"
              : "mr-auto bg-surface-muted text-slate-200"
          }`}
        >
          <p className="mb-0.5 text-[11px] uppercase tracking-wide text-slate-400">{message.role}</p>
          <p className="whitespace-pre-wrap">{message.content}</p>
        </li>
      ))}
    </ul>
  );
}
