// @vitest-environment happy-dom
// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ConsentBanner } from "../src/components/ConsentBanner";
import { Header } from "../src/components/Header";
import { CONSENT_MAX_AGE_DAYS, CONSENT_VERSION } from "../src/config";
import { ConsentProvider } from "../src/hooks/useConsent";
import { LangProvider } from "../src/i18n";
import { translate, type Lang } from "../src/i18n/lang";

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

let root: Root | null = null;
let container: HTMLElement;

/** Mounts the page shell as a fresh page load would, with the browser language `nav`. */
async function load(nav = "en-US") {
  if (root) act(() => root!.unmount());
  vi.stubGlobal("navigator", { ...navigator, language: nav });
  container = document.createElement("div");
  document.body.replaceChildren(container);
  root = createRoot(container);
  await act(async () => {
    root!.render(
      <ConsentProvider>
        <LangProvider>
          <Header />
          <ConsentBanner />
        </LangProvider>
      </ConsentProvider>,
    );
  });
}

const banner = () => container.querySelector('[data-testid="consent-banner"]');
const keys = () => Object.keys(localStorage).sort();
const consent = () => JSON.parse(localStorage.getItem("rd.consent")!);

function buttonNamed(text: string): HTMLButtonElement {
  const b = [...container.querySelectorAll("button")].find((x) => x.textContent === text);
  if (!b) throw new Error(`no button ${text}`);
  return b as HTMLButtonElement;
}

async function click(text: string) {
  await act(async () => buttonNamed(text).click());
}

function seed(at: Date, version = CONSENT_VERSION) {
  localStorage.setItem("rd.consent", JSON.stringify({ choice: "accepted", version, at: at.toISOString() }));
}

describe("§16.2 consent", () => {
  beforeEach(() => localStorage.clear());
  afterEach(() => {
    if (root) act(() => root!.unmount());
    root = null;
    vi.unstubAllGlobals();
  });

  it("shows the banner and stores nothing until a button is clicked", async () => {
    await load();
    expect(banner()).not.toBeNull();
    expect(keys()).toEqual([]);
    await click("FR");
    expect(keys()).toEqual([]);
  });

  it("on Refuse writes only rd.consent, and a later language switch writes nothing", async () => {
    await load();
    await click(translate("en", "consent.refuse"));
    expect(banner()).toBeNull();
    expect(keys()).toEqual(["rd.consent"]);
    const stored = localStorage.getItem("rd.consent");
    expect(consent()).toMatchObject({ choice: "refused", version: CONSENT_VERSION });
    await click("FR");
    expect(keys()).toEqual(["rd.consent"]);
    expect(localStorage.getItem("rd.consent")).toBe(stored);
  });

  it("on Refuse removes rd.lang and rd.usage left from an expired accepted choice", async () => {
    seed(new Date(Date.now() - (CONSENT_MAX_AGE_DAYS + 1) * 86_400_000));
    localStorage.setItem("rd.lang", "fr");
    localStorage.setItem("rd.usage", "{}");
    await load();
    await click(translate("en", "consent.refuse"));
    expect(keys()).toEqual(["rd.consent"]);
  });

  it("on Accept records the version, then persists the language and restores it on reload", async () => {
    await load();
    await click(translate("en", "consent.accept"));
    expect(consent()).toMatchObject({ choice: "accepted", version: CONSENT_VERSION });
    expect(Date.parse(consent().at)).not.toBeNaN();
    await click("FR");
    expect(localStorage.getItem("rd.lang")).toBe("fr");

    await load("en-US");
    expect(banner()).toBeNull();
    expect(document.documentElement.lang).toBe("fr");
  });

  it("shows the banner again when the choice is older than the max age or of another version", async () => {
    const day = 86_400_000;
    seed(new Date(Date.now() - (CONSENT_MAX_AGE_DAYS + 1) * day));
    await load();
    expect(banner()).not.toBeNull();

    seed(new Date(), CONSENT_VERSION + 1);
    await load();
    expect(banner()).not.toBeNull();

    seed(new Date(Date.now() - (CONSENT_MAX_AGE_DAYS - 1) * day));
    await load();
    expect(banner()).toBeNull();
  });

  it.each<[Lang, string]>([
    ["en", "en-US"],
    ["fr", "fr-FR"],
  ])("renders %s text from the tables, equal buttons and a /privacy link", async (lang, nav) => {
    await load(nav);
    expect(banner()!.textContent).toContain(translate(lang, "consent.text"));
    const accept = buttonNamed(translate(lang, "consent.accept"));
    const refuse = buttonNamed(translate(lang, "consent.refuse"));
    expect(accept.className).toBe(refuse.className);
    expect(banner()!.querySelector("a")!.getAttribute("href")).toBe("/privacy");
  });
});
