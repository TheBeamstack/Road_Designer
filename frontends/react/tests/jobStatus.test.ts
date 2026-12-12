// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { statusLabel } from "../src/components/JobStatusPanel";
import { STAGES_EN, stageText } from "../src/i18n/stages";
import type { JobStatus } from "../src/lib/types";

vi.mock("@/lib/api", () => ({ fileDownloadUrl: (u: string) => u }));

const STAGES = [
  "tracé et ligne rouge",
  "profils en travers",
  "cubatures",
  "DXF",
  "XLSX",
  "IFC",
  "PDF plan",
  "PDF profils en travers",
];

const repo = resolve(__dirname, "../../..");
const read = (p: string) => readFileSync(resolve(repo, p), "utf8");

function running(stage: string, page: number | null = null, pages: number | null = null): JobStatus {
  return { job_id: "j", status: "running", stage, page, pages } as JobStatus;
}

describe("§15/§16.1 backend stage names", () => {
  it("keys the table by the eight stages build_design reports", () => {
    expect(Object.keys(STAGES_EN).sort()).toEqual([...STAGES].sort());
    const reported = new Set(
      [...read("road_designer/road_design.py").matchAll(/report\("([^"]+)"/g)].map((m) => m[1]),
    );
    expect([...reported].sort()).toEqual([...STAGES].sort());
  });

  it.each(STAGES)("shows %s in English under en and as sent under fr", (stage) => {
    expect(stageText("en", stage)).toBe(STAGES_EN[stage]);
    expect(stageText("fr", stage)).toBe(stage);
    expect(statusLabel("en", running(stage))).toBe(`${STAGES_EN[stage]}…`);
    expect(statusLabel("fr", running(stage))).toBe(`${stage}…`);
  });

  it.each(["en", "fr"] as const)("returns an unknown stage unchanged under %s", (lang) => {
    for (const stage of ["étape inconnue", "toString", "constructor"]) {
      expect(stageText(lang, stage)).toBe(stage);
      expect(statusLabel(lang, running(stage))).toBe(`${stage}…`);
    }
  });

  it("keeps the page k / N counter format in both languages", () => {
    expect(statusLabel("en", running("PDF plan", 3, 12))).toBe("Plan PDF — page 3 / 12…");
    expect(statusLabel("fr", running("PDF plan", 3, 12))).toBe("PDF plan — page 3 / 12…");
  });
});

describe("§16.1 job status and preview panels carry no literal UI string", () => {
  const files = [
    "frontends/react/src/components/JobStatusPanel.tsx",
    "frontends/react/src/components/PreviewPanel.tsx",
    "frontends/react/src/components/NewsletterAsk.tsx",
    "frontends/react/src/components/PrivacyNotice.tsx",
    "frontends/react/src/components/chart/InteractiveLineChart.tsx",
  ];

  it.each(files)("%s has no letters in JSX text or string label props", (file) => {
    const src = read(file);
    const jsxText = [...src.matchAll(/>([^<>{}]*)</g)]
      .map((m) => m[1].trim())
      .filter((s) => /\p{L}/u.test(s) && !/[=;()&|]/.test(s));
    const props = [
      ...src.matchAll(/\b(?:label|title|placeholder|aria-label|xLabel|yLabel|name)=["']([^"']*)["']/g),
    ].map((m) => m[1]);
    const names = [...src.matchAll(/\bname:\s*["']([^"']*)["']/g)].map((m) => m[1]);
    expect([...jsxText, ...props, ...names]).toEqual([]);
  });
});
