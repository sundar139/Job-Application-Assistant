import { useEffect, useState } from "react";

import { getHealth } from "../services/healthApi";

export type BackendStatus = "checking" | "online" | "offline";

const POLL_INTERVAL_MS = 15_000;

/**
 * Polls the backend health endpoint so the UI can show a clear offline banner
 * when the local backend is not running.
 */
export function useBackendStatus(): BackendStatus {
  const [status, setStatus] = useState<BackendStatus>("checking");

  useEffect(() => {
    let cancelled = false;

    const check = async () => {
      try {
        await getHealth();
        if (!cancelled) {
          setStatus("online");
        }
      } catch {
        if (!cancelled) {
          setStatus("offline");
        }
      }
    };

    void check();
    const timer = window.setInterval(() => void check(), POLL_INTERVAL_MS);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  return status;
}
