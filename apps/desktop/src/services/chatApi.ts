import { requestJson } from "./apiClient";
import type { Chat, ChatCreateInput, ChatUpdateInput, Message } from "../types/chat";

export function createChat(payload: ChatCreateInput): Promise<Chat> {
  return requestJson<Chat>("/api/chats", { method: "POST", body: payload });
}

export function updateChat(chatId: string, payload: ChatUpdateInput): Promise<Chat> {
  return requestJson<Chat>(`/api/chats/${chatId}`, { method: "PATCH", body: payload });
}

export function listChats(): Promise<Chat[]> {
  return requestJson<Chat[]>("/api/chats");
}

export function getChat(chatId: string): Promise<Chat> {
  return requestJson<Chat>(`/api/chats/${chatId}`);
}

export function deleteChat(chatId: string): Promise<void> {
  return requestJson<void>(`/api/chats/${chatId}`, { method: "DELETE" });
}

export function listMessages(chatId: string): Promise<Message[]> {
  return requestJson<Message[]>(`/api/chats/${chatId}/messages`);
}

export function createMessage(
  chatId: string,
  payload: { role: string; content: string },
): Promise<Message> {
  return requestJson<Message>(`/api/chats/${chatId}/messages`, {
    method: "POST",
    body: payload,
  });
}
