import { requestJson } from "./apiClient";
import type {
  Contact,
  ContactCreate,
  ContactUpdate,
  NetworkingStrategy,
} from "../types/networking";

export function generateNetworkingForChat(
  chatId: string,
  signal?: AbortSignal,
): Promise<NetworkingStrategy> {
  return requestJson<NetworkingStrategy>(
    `/api/chats/${chatId}/networking/generate`,
    { method: "POST", signal },
  );
}

export function getLatestNetworking(
  chatId: string,
  signal?: AbortSignal,
): Promise<NetworkingStrategy> {
  return requestJson<NetworkingStrategy>(`/api/chats/${chatId}/networking/latest`, { signal });
}

export function listContacts(chatId: string, signal?: AbortSignal): Promise<Contact[]> {
  return requestJson<Contact[]>(`/api/chats/${chatId}/contacts`, { signal });
}

export function createContact(
  chatId: string,
  payload: ContactCreate,
  signal?: AbortSignal,
): Promise<Contact> {
  return requestJson<Contact>(`/api/chats/${chatId}/contacts`, {
    method: "POST",
    body: payload,
    signal,
  });
}

export function updateContact(
  contactId: string,
  payload: ContactUpdate,
  signal?: AbortSignal,
): Promise<Contact> {
  return requestJson<Contact>(`/api/contacts/${contactId}`, {
    method: "PATCH",
    body: payload,
    signal,
  });
}

export function deleteContact(contactId: string, signal?: AbortSignal): Promise<void> {
  return requestJson<void>(`/api/contacts/${contactId}`, { method: "DELETE", signal });
}
