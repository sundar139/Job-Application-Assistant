import { useCallback, useEffect } from "react";

import { describeApiError } from "../services/apiClient";
import {
  generateStrategyForChat,
  getLatestStrategy,
} from "../services/strategyApi";
import { useStrategyStore } from "../stores/strategyStore";

export function useStrategy(chatId: string | null) {
  const {
    strategyPackage,
    emails,
    loading,
    error,
    loadForChat,
    setStrategyPackage,
    setLoading,
    setError,
  } = useStrategyStore();

  const refresh = useCallback(async () => {
    if (!chatId) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const pkg = await getLatestStrategy(chatId);
      setStrategyPackage(pkg);
    } catch {
      // A missing package is an expected state before generation.
      setStrategyPackage(null);
    } finally {
      setLoading(false);
    }
  }, [chatId, setError, setLoading, setStrategyPackage]);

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
      const response = await generateStrategyForChat(chatId);
      if (response.blocked || !response.strategy_package) {
        setStrategyPackage(null);
        setError(response.reason ?? "Strategy generation was blocked.");
        return;
      }
      setStrategyPackage(response.strategy_package);
    } catch (err) {
      setError(describeApiError(err));
    } finally {
      setLoading(false);
    }
  }, [chatId, setError, setLoading, setStrategyPackage]);

  return {
    strategyPackage,
    emails,
    loading,
    error,
    refresh,
    generate,
  };
}
