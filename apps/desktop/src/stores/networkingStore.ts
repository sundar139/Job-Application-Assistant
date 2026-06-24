import { create } from "zustand";

import type { Contact, NetworkingStrategy } from "../types/networking";

type NetworkingStoreState = {
  chatId: string | null;
  networkingStrategy: NetworkingStrategy | null;
  contacts: Contact[];
  loading: boolean;
  error: string | null;
  loadForChat: (chatId: string | null) => void;
  setNetworkingStrategy: (strategy: NetworkingStrategy | null) => void;
  setContacts: (contacts: Contact[]) => void;
  upsertContact: (contact: Contact) => void;
  removeContact: (contactId: string) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
};

export const useNetworkingStore = create<NetworkingStoreState>((set) => ({
  chatId: null,
  networkingStrategy: null,
  contacts: [],
  loading: false,
  error: null,
  loadForChat: (chatId) =>
    set((state) => {
      if (state.chatId === chatId) {
        return state;
      }
      return {
        chatId,
        networkingStrategy: null,
        contacts: [],
        loading: false,
        error: null,
      };
    }),
  setNetworkingStrategy: (strategy) => set(() => ({ networkingStrategy: strategy })),
  setContacts: (contacts) => set(() => ({ contacts })),
  upsertContact: (contact) =>
    set((state) => {
      const index = state.contacts.findIndex((item) => item.id === contact.id);
      if (index === -1) {
        return { contacts: [...state.contacts, contact] };
      }
      const next = [...state.contacts];
      next[index] = contact;
      return { contacts: next };
    }),
  removeContact: (contactId) =>
    set((state) => ({
      contacts: state.contacts.filter((item) => item.id !== contactId),
    })),
  setLoading: (loading) => set(() => ({ loading })),
  setError: (error) => set(() => ({ error })),
}));
