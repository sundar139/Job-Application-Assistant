// Repair a broken local Electron install (node_modules only — never source,
// never committed). Strategy:
//   1. If already healthy, do nothing.
//   2. Try `npm rebuild electron --foreground-scripts`.
//   3. If still broken, extract the already-downloaded Electron zip from the
//      @electron/get cache (the reliable path under Node 24, where extract-zip
//      silently no-ops during the normal postinstall).
//   4. If still broken, print clean manual instructions and exit non-zero.

import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

import {
  desktopRoot,
  electronBinarySubpath,
  evaluateElectronHealth,
  gatherElectronFacts,
} from "./electron-health.mjs";

const root = desktopRoot();

function isHealthy() {
  const facts = gatherElectronFacts(root);
  return {
    facts,
    ok: evaluateElectronHealth({
      packageInstalled: facts.packageInstalled,
      binaryExists: facts.binaryExists,
    }).ok,
  };
}

function run(cmd, args) {
  console.log(`\n> ${cmd} ${args.join(" ")}`);
  const result = spawnSync(cmd, args, {
    cwd: root,
    stdio: "inherit",
    shell: process.platform === "win32",
  });
  return result.status === 0;
}

// Locate the cached download for the installed Electron version.
function findCachedZip(version) {
  const arch = process.arch;
  const platform = process.platform;
  const zipName = `electron-v${version}-${platform}-${arch}.zip`;
  const cacheRoots = [
    process.env.electron_config_cache,
    platform === "win32"
      ? path.join(process.env.LOCALAPPDATA ?? "", "electron", "Cache")
      : platform === "darwin"
        ? path.join(os.homedir(), "Library", "Caches", "electron")
        : path.join(os.homedir(), ".cache", "electron"),
  ].filter(Boolean);

  for (const cacheRoot of cacheRoots) {
    if (!fs.existsSync(cacheRoot)) continue;
    // @electron/get stores the zip under a per-download hash directory.
    for (const entry of fs.readdirSync(cacheRoot)) {
      const candidate = path.join(cacheRoot, entry, zipName);
      if (fs.existsSync(candidate)) return candidate;
    }
    const flat = path.join(cacheRoot, zipName);
    if (fs.existsSync(flat)) return flat;
  }
  return null;
}

// Extract a zip into a directory without relying on extract-zip.
function extractZip(zipPath, destDir) {
  if (process.platform === "win32") {
    const ps = spawnSync(
      "powershell",
      [
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        `Expand-Archive -LiteralPath '${zipPath}' -DestinationPath '${destDir}' -Force`,
      ],
      { stdio: "inherit" },
    );
    return ps.status === 0;
  }
  const unzip = spawnSync("unzip", ["-o", zipPath, "-d", destDir], { stdio: "inherit" });
  return unzip.status === 0;
}

// Recreate what electron's install.js extractFile() does, from the cached zip.
function repairFromCache(facts) {
  const version = facts.expectedVersion;
  if (!version) {
    console.log("Cannot determine the installed Electron version; skipping cache repair.");
    return false;
  }
  const zip = findCachedZip(version);
  if (!zip) {
    console.log(`No cached Electron download found for v${version}.`);
    return false;
  }
  console.log(`\nRepairing from cached download: ${zip}`);
  const distDir = path.join(facts.electronDir, "dist");
  fs.rmSync(distDir, { recursive: true, force: true });
  fs.mkdirSync(distDir, { recursive: true });
  if (!extractZip(zip, distDir)) {
    console.log("Extraction from cache failed.");
    return false;
  }
  // Move electron.d.ts up a level (matches install.js behavior).
  const srcTypes = path.join(distDir, "electron.d.ts");
  if (fs.existsSync(srcTypes)) {
    fs.renameSync(srcTypes, path.join(facts.electronDir, "electron.d.ts"));
  }
  fs.writeFileSync(path.join(facts.electronDir, "path.txt"), electronBinarySubpath(process.platform));
  return true;
}

function manualInstructions() {
  console.log(
    [
      "",
      "Automatic repair did not succeed. Manual steps:",
      "  1. Delete node_modules/electron",
      "  2. Delete node_modules/.cache/electron (if present)",
      "  3. Run: npm install",
      "  4. If a fresh install keeps producing a broken Electron binary, your Node",
      "     version (Node 24 in this environment) triggers an extract-zip no-op.",
      "     Install under a Node LTS (20 or 22), then run: npm run doctor",
      "  See docs/desktop_app.md (Troubleshooting) for details.",
    ].join("\n"),
  );
}

function main() {
  let state = isHealthy();
  if (state.ok) {
    console.log("Electron is already installed correctly. Nothing to repair.");
    return 0;
  }

  console.log("Electron install looks broken — attempting repair...");

  run("npm", ["rebuild", "electron", "--foreground-scripts"]);
  state = isHealthy();
  if (state.ok) {
    console.log("\nElectron repaired via npm rebuild.");
    return 0;
  }

  if (repairFromCache(state.facts)) {
    state = isHealthy();
    if (state.ok) {
      console.log("\nElectron repaired from the download cache. Verify with: npm run doctor");
      return 0;
    }
  }

  manualInstructions();
  return 1;
}

process.exit(main());
