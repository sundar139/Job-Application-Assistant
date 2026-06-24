import { useCallback, useEffect } from "react";

import { describeApiError } from "../services/apiClient";
import {
  createContact,
  deleteContact,
  generateNetworkingForChat,
  getLatestNetworking,
  listContacts,
  updateContact,
} from "../services/networkingApi";
import { useNetworkingStore } from "../stores/networkingStore";
import type { ContactCreate, ContactUpdate } from "../types/networking";

export function useNetworking(chatId: string | null) {
  const {
    networkingStrategy,
    contacts,
    loading,
    error,
    loadForChat,
    setNetworkingStrategy,
    setContacts,
    upsertContact,
    removeContact,
    setLoading,
    setError,
  } = useNetworkingStore();

  const refresh = useCallback(async () => {
    if (!chatId) {
      return;
    }
    setLoading(true);
    setError(null);
    const [strategy, contactList] = await Promise.allSettled([
      getLatestNetworking(chatId),
      listContacts(chatId),
    ]);
    setNetworkingStrategy(strategy.status === "fulfilled" ? strategy.value : null);
    setContacts(contactList.status === "fulfilled" ? contactList.value : []);
    setLoading(false);
  }, [chatId, setContacts, setError, setLoading, setNetworkingStrategy]);

  useEffect(() => {
    loadForChat(chatId);
    void refresh();
  }, [chatId, loadForChat, refresh]);

  const generate = useCallback(async () => {
    if (!chatId) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const strategy = await generateNetworkingForChat(chatId);
      setNetworkingStrategy(strategy);
    } catch (err) {
      setError(describeApiError(err));
    } finally {
      setLoading(false);
    }
  }, [chatId, setError, setLoading, setNetworkingStrategy]);

  const addContact = useCallback(
    async (payload: ContactCreate) => {
      if (!chatId) {
        return;
      }
      try {
        const contact = await createContact(chatId, payload);
        upsertContact(contact);
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [chatId, setError, upsertContact],
  );

  const editContact = useCallback(
    async (contactId: string, payload: ContactUpdate) => {
      try {
        const contact = await updateContact(contactId, payload);
        upsertContact(contact);
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [setError, upsertContact],
  );

  const removeContactById = useCallback(
    async (contactId: string) => {
      try {
        await deleteContact(contactId);
        removeContact(contactId);
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [removeContact, setError],
  );

  return {
    networkingStrategy,
    contacts,
    loading,
    error,
    refresh,
    generate,
    addContact,
    editContact,
    removeContactById,
  };
}
