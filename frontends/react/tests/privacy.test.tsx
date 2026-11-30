// @vitest-environment happy-dom
// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "../src/App";
import { ConsentProvider } from "../src/hooks/useConsent";
import { LangProvider } from "../src/i18n";
import { en } from "../src/i18n/en";
import { fr } from "../src/i18n/fr";
import type { Lang } from "../src/i18n/lang";

vi.mock("@/lib/api", () => ({
  ApiError: class ApiError extends Error {},
  createDesign: async () => ({ job_id: "j" }),
  fileDownloadUrl: (u: string) => u,
  fetchSampleFile: async (kind: string) => new File([kind], `sample_${kind}`),
  sampleFileUrl: (kind: string) => `/samples/${kind}`,
}));

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

const repo = (...p: string[]) => path.resolve(__dirname, "../../..", ...p);

/** backend/app/jobs.py's JOB_TTL_SECONDS, in minutes. */
function jobTtlMinutes(): number {
  const m = readFileSync(repo("backend/app/jobs.py"), "utf8").match(/^JOB_TTL_SECONDS\s*=\s*([\d\s*]+)$/m);
  if (!m) throw new Error("JOB_TTL_SECONDS not found");
  return m[1].split("*").reduce((a, f) => a * Number(f.trim()), 1) / 60;
}

let root: Root | null = null;
let container: HTMLElement;

async function load(pathname: string, lang: Lang = "en") {
  window.history.pushState({}, "", pathname);
  vi.stubGlobal("navigator", { ...navigator, language: lang === "fr" ? "fr-FR" : "en-US" });
  container = document.createElement("div");
  document.body.replaceChildren(container);
  root = createRoot(container);
  await act(async () => {
    root!.render(
      <ConsentProvider>
        <LangProvider>
          <App />
        </LangProvider>
      </ConsentProvider>,
    );
  });
}

const notice = () => container.querySelector('[data-testid="privacy-notice"]');
/** The design form; the contact footer carries a form of its own outside <main>. */
const form = () => container.querySelector("main form");

describe("§16.5 privacy notice", () => {
  beforeEach(() => localStorage.clear());
  afterEach(() => {
    if (root) act(() => root!.unmount());
    root = null;
    window.history.pushState({}, "", "/");
    vi.unstubAllGlobals();
  });

  it("renders the notice and not the design form at /privacy, and the form at /", async () => {
    await load("/privacy");
    expect(notice()).not.toBeNull();
    expect(form()).toBeNull();

    await load("/");
    expect(notice()).toBeNull();
    expect(form()).not.toBeNull();
  });

  it.each<Lang>(["en", "fr"])("names rd.consent and rd.usage and the job lifetime in %s", async (lang) => {
    await load("/privacy", lang);
    const text = notice()!.textContent!;
    const table = lang === "en" ? en : fr;
    expect(text).toContain(table["privacy.title"]);
    expect(text).toContain("rd.consent");
    expect(text).toContain("rd.usage");
    for (const field of ["choice", "version", "at", "visits", "generations", "last_seen", "asked"]) {
      expect(text).toContain(field);
    }
    expect(text).toContain(`${jobTtlMinutes()} minutes`);
  });

  it("is linked from the site footer and the consent banner", async () => {
    await load("/");
    const links = [...container.querySelectorAll('a[href="/privacy"]')];
    expect(links.some((a) => a.closest("footer"))).toBe(true);
    expect(links.some((a) => a.closest('[data-testid="consent-banner"]'))).toBe(true);
  });

  it("relies on the Worker's SPA fallback in wrangler.toml, with no _redirects", () => {
    expect(existsSync(repo("frontends/react/public/_redirects"))).toBe(false);
    const toml = readFileSync(repo("frontends/react/wrangler.toml"), "utf8");
    const assets = toml.split(/^\[/m).find((s) => s.startsWith("assets]"));
    expect(assets).toMatch(/^not_found_handling\s*=\s*"single-page-application"\s*$/m);
  });
});
