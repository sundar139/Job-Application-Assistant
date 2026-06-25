import { describe, expect, it } from "vitest";

import {
  electronBinarySubpath,
  evaluateElectronHealth,
  meetsMinimumMajor,
  normalizeVersion,
  parseEnvValue,
  parseMajor,
} from "../../../scripts/electron-health.mjs";

describe("parseMajor", () => {
  it("reads the leading major from common version forms", () => {
    expect(parseMajor("v24.16.0")).toBe(24);
    expect(parseMajor("24.16.0")).toBe(24);
    expect(parseMajor("33.4.11")).toBe(33);
  });

  it("returns null for empty or non-numeric input", () => {
    expect(parseMajor("")).toBeNull();
    expect(parseMajor(undefined)).toBeNull();
    expect(parseMajor("vX.Y")).toBeNull();
  });
});

describe("meetsMinimumMajor", () => {
  it("compares the major version against a minimum", () => {
    expect(meetsMinimumMajor("v24.16.0", 20)).toBe(true);
    expect(meetsMinimumMajor("20.0.0", 20)).toBe(true);
    expect(meetsMinimumMajor("18.19.0", 20)).toBe(false);
    expect(meetsMinimumMajor(undefined, 20)).toBe(false);
  });
});

describe("electronBinarySubpath", () => {
  it("returns the platform-specific executable path", () => {
    expect(electronBinarySubpath("win32")).toBe("electron.exe");
    expect(electronBinarySubpath("darwin")).toBe("Electron.app/Contents/MacOS/Electron");
    expect(electronBinarySubpath("linux")).toBe("electron");
  });
});

describe("parseEnvValue", () => {
  it("reads a key, ignoring comments and blank lines", () => {
    const content = "# comment\n\nVITE_BACKEND_URL=http://127.0.0.1:8000\nOTHER=x\n";
    expect(parseEnvValue(content, "VITE_BACKEND_URL")).toBe("http://127.0.0.1:8000");
    expect(parseEnvValue(content, "OTHER")).toBe("x");
  });

  it("strips matching surrounding quotes", () => {
    expect(parseEnvValue('K="quoted value"', "K")).toBe("quoted value");
    expect(parseEnvValue("K='quoted value'", "K")).toBe("quoted value");
  });

  it("returns undefined when the key or content is absent", () => {
    expect(parseEnvValue("A=1", "B")).toBeUndefined();
    expect(parseEnvValue(undefined, "A")).toBeUndefined();
  });
});

describe("normalizeVersion", () => {
  it("strips a leading v and trims", () => {
    expect(normalizeVersion(" v33.4.11 ")).toBe("33.4.11");
    expect(normalizeVersion("33.4.11")).toBe("33.4.11");
    expect(normalizeVersion(null)).toBe("");
  });
});

describe("evaluateElectronHealth", () => {
  it("is ok when package and binary are present", () => {
    const result = evaluateElectronHealth({
      packageInstalled: true,
      binaryExists: true,
      versionMarker: "33.4.11",
      expectedVersion: "33.4.11",
      cliVersion: "v33.4.11",
    });
    expect(result.ok).toBe(true);
    expect(result.problems).toHaveLength(0);
    expect(result.warnings).toHaveLength(0);
  });

  it("flags a missing binary as a problem (the Node 24 extraction failure)", () => {
    const result = evaluateElectronHealth({ packageInstalled: true, binaryExists: false });
    expect(result.ok).toBe(false);
    expect(result.problems.join(" ")).toMatch(/binary is missing/i);
  });

  it("flags a missing package", () => {
    const result = evaluateElectronHealth({ packageInstalled: false, binaryExists: false });
    expect(result.ok).toBe(false);
    expect(result.problems.join(" ")).toMatch(/not installed/i);
  });

  it("warns on a version-marker mismatch without failing", () => {
    const result = evaluateElectronHealth({
      packageInstalled: true,
      binaryExists: true,
      versionMarker: "32.0.0",
      expectedVersion: "33.4.11",
    });
    expect(result.ok).toBe(true);
    expect(result.warnings.join(" ")).toMatch(/does not match/i);
  });
});
