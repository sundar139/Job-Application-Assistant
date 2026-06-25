// Preflight doctor for the desktop app. Verifies the runtime and the Electron
// install BEFORE `npm run dev` so a broken binary fails loudly instead of
// silently. Exits non-zero when Electron is missing or invalid.
//
//   node scripts/electron-doctor.mjs              # full report, exit 1 if broken
//   node scripts/electron-doctor.mjs --postinstall # brief, never fails install
//
// Reference: Node 24 exposed an electron extraction issue in this environment
// (extract-zip silently no-ops), so this check is the durable guard.

import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

import {
  desktopRoot,
  evaluateElectronHealth,
  gatherElectronFacts,
  meetsMinimumMajor,
  parseEnvValue,
  parseMajor,
  runElectronVersion,
} from "./electron-health.mjs";

const POSTINSTALL = process.argv.includes("--postinstall");
const root = desktopRoot();

function npmVersion() {
  const result = spawnSync("npm", ["--version"], { encoding: "utf-8", shell: process.platform === "win32" });
  return result.status === 0 ? (result.stdout || "").trim() : null;
}

function readEngines() {
  try {
    return JSON.parse(fs.readFileSync(path.join(root, "package.json"), "utf-8")).engines ?? {};
  } catch {
    return {};
  }
}

function readBackendUrl() {
  for (const file of [".env", ".env.example"]) {
    try {
      const value = parseEnvValue(fs.readFileSync(path.join(root, file), "utf-8"), "VITE_BACKEND_URL");
      if (value) return { value, source: file };
    } catch {
      // try the next candidate
    }
  }
  return { value: null, source: null };
}

function repairGuidance() {
  return [
    "How to fix:",
    "  1. From apps/desktop, run:  npm run repair:electron",
    "  2. If that does not help, reinstall the Electron package:",
    "       - delete node_modules/electron",
    "       - delete node_modules/.cache/electron (if present)",
    "       - run:  npm install",
    "  3. Node 24 exposed an Electron extraction bug in this environment. If a fresh",
    "     install keeps failing, use a Node LTS (20 or 22) for the install, then re-run",
    "     npm run doctor. See docs/desktop_app.md (Troubleshooting).",
  ].join("\n");
}

function main() {
  const lines = [];
  const log = (s = "") => lines.push(s);

  log(POSTINSTALL ? "[electron-doctor] post-install check" : "Desktop doctor — environment & Electron health");
  log("");

  // Runtime versions
  const node = process.version;
  const npm = npmVersion();
  const engines = readEngines();
  log(`Node:     ${node}${engines.node ? `   (required ${engines.node})` : ""}`);
  log(`npm:      ${npm ?? "not found"}${engines.npm ? `   (required ${engines.npm})` : ""}`);
  log(`Platform: ${process.platform} ${process.arch}`);

  const engineWarnings = [];
  const nodeMin = parseMajor(engines.node);
  if (nodeMin !== null && !meetsMinimumMajor(node, nodeMin)) {
    engineWarnings.push(`Node ${node} is below the supported minimum (${engines.node}).`);
  }
  const npmMin = parseMajor(engines.npm);
  if (npm && npmMin !== null && !meetsMinimumMajor(npm, npmMin)) {
    engineWarnings.push(`npm ${npm} is below the supported minimum (${engines.npm}).`);
  }

  // Electron install
  const facts = gatherElectronFacts(root);
  const cli = facts.binaryExists ? runElectronVersion(root) : { ok: false, version: null, error: "binary missing" };
  const health = evaluateElectronHealth({
    packageInstalled: facts.packageInstalled,
    binaryExists: facts.binaryExists,
    versionMarker: facts.versionMarker,
    expectedVersion: facts.expectedVersion,
    cliVersion: cli.version,
  });

  log("");
  log(`Electron package:  ${facts.packageInstalled ? `installed (${facts.expectedVersion})` : "NOT installed"}`);
  log(`Electron binary:   ${facts.binaryExists ? `present (${path.relative(root, facts.binaryPath)})` : "MISSING"}`);
  log(`electron --version: ${cli.ok ? cli.version : `FAILED (${cli.error})`}`);

  // Backend URL
  const backend = readBackendUrl();
  log("");
  if (backend.value) {
    log(`Backend URL:  ${backend.value}  (from ${backend.source})`);
  } else {
    log("Backend URL:  not configured — set VITE_BACKEND_URL in apps/desktop/.env");
  }

  // Verdict
  const electronOk = health.ok && cli.ok;
  log("");
  for (const w of [...engineWarnings, ...health.warnings]) log(`! warning: ${w}`);

  if (electronOk) {
    log("OK: Electron is installed correctly and runnable.");
    process.stdout.write(lines.join("\n") + "\n");
    return 0;
  }

  for (const p of health.problems) log(`x ${p}`);
  if (!cli.ok && facts.binaryExists) log(`x electron --version failed: ${cli.error}`);
  log("");
  log(repairGuidance());
  process.stdout.write(lines.join("\n") + "\n");

  // Never fail `npm install`; the doctor command itself is the hard gate.
  return POSTINSTALL ? 0 : 1;
}

process.exit(main());
