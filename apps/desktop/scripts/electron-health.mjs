// Shared helpers for the Electron reproducibility checks (doctor / repair).
//
// The pure functions here are unit-tested; the fs/exec helpers gather the facts
// that the doctor and repair CLIs feed into them. Nothing in this module calls
// process.exit or mutates source files.

import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

/**
 * Extract the leading major version number from a semver-ish string.
 * Accepts forms like "v24.16.0", "24.16.0", "33.4.11". Returns null if none.
 * @param {string | undefined | null} version
 * @returns {number | null}
 */
export function parseMajor(version) {
  if (!version) return null;
  const match = String(version).trim().match(/(\d+)/);
  return match ? Number(match[1]) : null;
}

/**
 * True when `version`'s major is >= `minMajor`.
 * @param {string | undefined | null} version
 * @param {number} minMajor
 * @returns {boolean}
 */
export function meetsMinimumMajor(version, minMajor) {
  const major = parseMajor(version);
  return major !== null && major >= minMajor;
}

/**
 * Path (relative to node_modules/electron/dist) of the Electron executable for
 * a given platform. Mirrors electron's own install.js getPlatformPath().
 * @param {NodeJS.Platform} platform
 * @returns {string}
 */
export function electronBinarySubpath(platform) {
  switch (platform) {
    case "win32":
      return "electron.exe";
    case "darwin":
    case "mas":
      return "Electron.app/Contents/MacOS/Electron";
    default:
      return "electron";
  }
}

/**
 * Parse a single KEY=VALUE from .env-style content. Ignores blank lines and
 * `#` comments; trims surrounding whitespace and matching quotes.
 * @param {string | undefined | null} content
 * @param {string} key
 * @returns {string | undefined}
 */
export function parseEnvValue(content, key) {
  if (!content) return undefined;
  for (const rawLine of String(content).split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#")) continue;
    const eq = line.indexOf("=");
    if (eq === -1) continue;
    if (line.slice(0, eq).trim() !== key) continue;
    let value = line.slice(eq + 1).trim();
    if (
      (value.startsWith('"') && value.endsWith('"')) ||
      (value.startsWith("'") && value.endsWith("'"))
    ) {
      value = value.slice(1, -1);
    }
    return value;
  }
  return undefined;
}

/**
 * Normalize a version marker for comparison (strip a leading "v").
 * @param {string | undefined | null} version
 * @returns {string}
 */
export function normalizeVersion(version) {
  return String(version ?? "").trim().replace(/^v/, "");
}

/**
 * Decide whether the Electron install is healthy from gathered facts.
 * Pure: no fs access. ok is true only when the package and its binary exist.
 * @param {{
 *   packageInstalled: boolean,
 *   binaryExists: boolean,
 *   versionMarker?: string | null,
 *   expectedVersion?: string | null,
 *   cliVersion?: string | null,
 * }} facts
 * @returns {{ ok: boolean, problems: string[], warnings: string[] }}
 */
export function evaluateElectronHealth(facts) {
  const problems = [];
  const warnings = [];

  if (!facts.packageInstalled) {
    problems.push("The electron package is not installed (node_modules/electron is missing).");
  }
  if (!facts.binaryExists) {
    problems.push("The Electron binary is missing — the postinstall download/extraction did not complete.");
  }

  if (facts.expectedVersion && facts.versionMarker) {
    if (normalizeVersion(facts.versionMarker) !== normalizeVersion(facts.expectedVersion)) {
      warnings.push(
        `dist/version (${normalizeVersion(facts.versionMarker)}) does not match the installed package version (${normalizeVersion(facts.expectedVersion)}).`,
      );
    }
  }
  if (facts.expectedVersion && facts.cliVersion) {
    if (normalizeVersion(facts.cliVersion) !== normalizeVersion(facts.expectedVersion)) {
      warnings.push(
        `electron --version (${normalizeVersion(facts.cliVersion)}) does not match the installed package version (${normalizeVersion(facts.expectedVersion)}).`,
      );
    }
  }

  return { ok: problems.length === 0, problems, warnings };
}

// --- fs / exec helpers (not pure; used by the CLIs) ---------------------------

/** Absolute path to apps/desktop (one level up from scripts/). */
export function desktopRoot() {
  return path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
}

/**
 * Gather Electron install facts from disk.
 * @param {string} root apps/desktop directory
 * @param {NodeJS.Platform} [platform]
 */
export function gatherElectronFacts(root, platform = process.platform) {
  const electronDir = path.join(root, "node_modules", "electron");
  const packageJsonPath = path.join(electronDir, "package.json");
  const subpath = electronBinarySubpath(platform);
  const binaryPath = path.join(electronDir, "dist", subpath);

  let packageInstalled = false;
  let expectedVersion = null;
  try {
    expectedVersion = JSON.parse(fs.readFileSync(packageJsonPath, "utf-8")).version ?? null;
    packageInstalled = true;
  } catch {
    packageInstalled = false;
  }

  let versionMarker = null;
  try {
    versionMarker = fs.readFileSync(path.join(electronDir, "dist", "version"), "utf-8").trim();
  } catch {
    versionMarker = null;
  }

  return {
    electronDir,
    binaryPath,
    binaryExists: fs.existsSync(binaryPath),
    packageInstalled,
    expectedVersion,
    versionMarker,
  };
}

/**
 * Run the installed Electron binary with `--version`. Spawns the executable
 * directly (no shell) so paths containing spaces are handled correctly.
 * @param {string} root apps/desktop directory
 * @param {NodeJS.Platform} [platform]
 * @returns {{ ok: boolean, version: string | null, error: string | null }}
 */
export function runElectronVersion(root, platform = process.platform) {
  const bin = path.join(root, "node_modules", "electron", "dist", electronBinarySubpath(platform));
  if (!fs.existsSync(bin)) {
    return { ok: false, version: null, error: "electron binary not found" };
  }
  const result = spawnSync(bin, ["--version"], { encoding: "utf-8" });
  if (result.status === 0) {
    return { ok: true, version: (result.stdout || "").trim(), error: null };
  }
  return {
    ok: false,
    version: null,
    error: (result.stderr || result.error?.message || `exit code ${result.status}`).trim(),
  };
}
