import { ipcMain } from "electron";

export function registerIpcHandlers(): void {
  ipcMain.handle("app:ping", async () => ({ ok: true }));
}
