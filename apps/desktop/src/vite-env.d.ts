/// <reference types="vite/client" />

declare global {
  interface Window {
    desktopApi: {
      ping: () => Promise<{ ok: boolean }>;
    };
  }
}

export {};
