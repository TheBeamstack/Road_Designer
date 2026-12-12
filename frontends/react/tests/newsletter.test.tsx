// @vitest-environment happy-dom
// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { readFileSync } from "node:fs";
import path from "node:path";
import { act, StrictMode, type ReactNode } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { DesignForm } from "../src/components/DesignForm";
import { JobStatusPanel } from "../src/components/JobStatusPanel";
import { CONSENT_VERSION, NEWSLETTER_ASK_MAX_SHOWS, NEWSLETTER_SIGNUP_URL } from "../src/config";
import { ConsentProvider } from "../src/hooks/useConsent";
import { LangProvider } from "../src/i18n";
import { translate } from "../src/i18n/lang";
import { startDownload } from "../src/lib/download";
import type { JobStatus } from "../src/lib/types";

vi.mock("../src/lib/api", () => ({
  ApiError: class ApiError extends Error {},
  fileDownloadUrl: (u: string) => u,
  fetchSampleFile: async (kind: string) => new File([kind], `sample_${kind}`),
  sampleFileUrl: (kind: string) => `/samples/${kind}`,
}));
vi.mock("../src/lib/download", () => ({ startDownload: vi.fn() }));

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

const JOB: JobStatus = {
  job_id: "j1",
  status: "done",
  files: { dxf: "/f/dxf", xlsx: "/f/xlsx", pdf_plan: "/f/pdf_plan", pdf_pt: "/f/pdf_pt", ifc: "/f/ifc" },
  warnings: null,
  error: null,
} as JobStatus;

let root: Root | null = null;
let container: HTMLElement;
/** Clicks whose default the page left alone: the link's own download went ahead. */
let nativeDownloads: string[] = [];
const noNavigation = (e: Event) => {
  const a = (e.target as Element).closest("a");
  if (a && !e.defaultPrevented) nativeDownloads.push(a.getAttribute("href")!);
  e.preventDefault();
};

async function mount(body: ReactNode = <JobStatusPanel job={JOB} />) {
  container = document.createElement("div");
  document.body.replaceChildren(container);
  root = createRoot(container);
  await act(async () => {
    root!.render(
      <StrictMode>
        <ConsentProvider>
          <LangProvider>{body}</LangProvider>
        </ConsentProvider>
      </StrictMode>,
    );
  });
}

function seed(choice: "accepted" | "refused" | null, visits: number, generations: number, asked = 0) {
  if (choice) {
    localStorage.setItem("rd.consent", JSON.stringify({ choice, version: CONSENT_VERSION, at: new Date().toISOString() }));
  }
  localStorage.setItem("rd.usage", JSON.stringify({ visits, generations, last_seen: new Date().toISOString(), asked }));
}

const ask = () => document.querySelector('[data-testid="newsletter-ask"]');
const asked = () => JSON.parse(localStorage.getItem("rd.usage")!).asked;
const t = (k: Parameters<typeof translate>[1]) => translate("en", k);

async function clickDownload(kind = "dxf") {
  const a = container.querySelector(`a[href="/f/${kind}"]`)!;
  await act(async () => (a.querySelector("button") as HTMLButtonElement).click());
}

async function clickButton(text: string) {
  const b = [...document.querySelectorAll("button")].find((x) => x.textContent === text || x.getAttribute("aria-label") === text);
  if (!b) throw new Error(`no button ${text}`);
  await act(async () => b.click());
}

describe("§16.4 newsletter ask", () => {
  beforeEach(() => {
    localStorage.clear();
    nativeDownloads = [];
    vi.mocked(startDownload).mockClear();
    vi.stubGlobal("navigator", { ...navigator, language: "en-US" });
    document.addEventListener("click", noNavigation);
  });
  afterEach(() => {
    if (root) act(() => root!.unmount());
    root = null;
    document.removeEventListener("click", noNavigation);
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });

  it.each<[string, "accepted" | "refused" | null, number, number, number]>([
    ["consent absent", null, 2, 2, 0],
    ["consent refused", "refused", 2, 2, 0],
    ["visits 1", "accepted", 1, 2, 0],
    ["generations 1", "accepted", 2, 1, 0],
    ["asked = NEWSLETTER_ASK_MAX_SHOWS", "accepted", 2, 2, NEWSLETTER_ASK_MAX_SHOWS],
  ])("is suppressed with %s, and the link downloads itself", async (_, choice, visits, generations, n) => {
    seed(choice, visits, generations, n);
    await mount();
    await clickDownload();
    expect(ask()).toBeNull();
    expect(nativeDownloads).toEqual(["/f/dxf"]);
    expect(startDownload).not.toHaveBeenCalled();
  });

  it("shows with all four met and holds the link's own download", async () => {
    seed("accepted", 2, 2, NEWSLETTER_ASK_MAX_SHOWS - 1);
    await mount();
    await clickDownload("pdf_pt");
    expect(ask()).not.toBeNull();
    expect(ask()!.textContent).toContain(t("ask.text"));
    expect(nativeDownloads).toEqual([]);
  });

  it("counts a show once, so with one show allowed a second click downloads with no modal", async () => {
    expect(NEWSLETTER_ASK_MAX_SHOWS).toBe(1);
    seed("accepted", 2, 2);
    await mount();
    await clickDownload();
    expect(asked()).toBe(1);
    await clickButton(t("ask.decline"));
    await clickDownload("xlsx");
    expect(ask()).toBeNull();
    expect(asked()).toBe(1);
    expect(nativeDownloads).toEqual(["/f/xlsx"]);
  });

  it("Subscribe opens the signup URL in a new tab without opener, then downloads", async () => {
    const open = vi.spyOn(window, "open").mockReturnValue(null);
    seed("accepted", 2, 2);
    await mount();
    await clickDownload("pdf_plan");
    await clickButton(t("ask.subscribe"));
    expect(open).toHaveBeenCalledWith(NEWSLETTER_SIGNUP_URL, "_blank", "noopener,noreferrer");
    expect(vi.mocked(startDownload).mock.calls).toEqual([["/f/pdf_plan", "plan_par_sections.pdf"]]);
    expect(open.mock.invocationCallOrder[0]).toBeLessThan(vi.mocked(startDownload).mock.invocationCallOrder[0]);
    expect(ask()).toBeNull();
  });

  it.each([
    ["No thanks", () => clickButton(t("ask.decline"))],
    ["the close button", () => clickButton(t("ask.close"))],
    ["Escape", () => act(async () => void document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" })))],
  ])("%s downloads without opening the signup page", async (_, leave) => {
    const open = vi.spyOn(window, "open").mockReturnValue(null);
    seed("accepted", 2, 2);
    await mount();
    await clickDownload("xlsx");
    await leave();
    expect(vi.mocked(startDownload).mock.calls).toEqual([["/f/xlsx", "tableau_profil_en_long.xlsx"]]);
    expect(open).not.toHaveBeenCalled();
    expect(ask()).toBeNull();
  });

  it("renders its FR text from the tables", async () => {
    vi.stubGlobal("navigator", { ...navigator, language: "fr-FR" });
    seed("accepted", 2, 2);
    await mount();
    await clickDownload();
    for (const k of ["ask.title", "ask.text", "ask.subscribe", "ask.decline"] as const) {
      expect(ask()!.textContent).toContain(translate("fr", k));
    }
  });

  it("never shows on the sample-file links of the design form", async () => {
    seed("accepted", 2, 2);
    await mount(<DesignForm onSubmit={() => {}} submitting={false} />);
    const links = [...container.querySelectorAll('a[href^="/samples/"]')];
    expect(links.map((a) => a.getAttribute("href")).sort()).toEqual(["/samples/axe", "/samples/terrain"]);
    for (const a of links) await act(async () => (a as HTMLAnchorElement).click());
    expect(ask()).toBeNull();
    expect(asked()).toBe(0);
    expect(nativeDownloads.sort()).toEqual(["/samples/axe", "/samples/terrain"]);
    const src = readFileSync(path.resolve(__dirname, "../src/components/DesignForm.tsx"), "utf8");
    expect(src).not.toMatch(/NewsletterAsk|shouldAskNewsletter|recordAsk/);
  });
});
