import { app, BrowserWindow } from "electron";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { registerIpcHandlers } from "./ipc.js";
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const isDev = !app.isPackaged;
function createMainWindow() {
    const window = new BrowserWindow({
        title: "Job Application Assistant",
        width: 1440,
        height: 920,
        minWidth: 1100,
        minHeight: 720,
        show: false,
        backgroundColor: "#0d1117",
        webPreferences: {
            contextIsolation: true,
            nodeIntegration: false,
            preload: path.join(__dirname, "preload.js"),
        },
    });
    window.once("ready-to-show", () => {
        window.show();
    });
    const devUrl = process.env.VITE_DEV_SERVER_URL ?? "http://127.0.0.1:5173";
    const prodHtml = path.join(__dirname, "../dist/index.html");
    if (isDev) {
        void window.loadURL(devUrl);
    }
    else {
        void window.loadFile(prodHtml);
    }
    return window;
}
app.whenReady().then(() => {
    registerIpcHandlers();
    createMainWindow();
    app.on("activate", () => {
        if (BrowserWindow.getAllWindows().length === 0) {
            createMainWindow();
        }
    });
});
app.on("window-all-closed", () => {
    if (process.platform !== "darwin") {
        app.quit();
    }
});
