import { contextBridge, ipcRenderer } from "electron";

type SafeDesktopApi = {
  ping: () => Promise<{ ok: boolean }>;
};

const desktopApi: SafeDesktopApi = {
  ping: () => ipcRenderer.invoke("app:ping") as Promise<{ ok: boolean }>,
};

contextBridge.exposeInMainWorld("desktopApi", desktopApi);
