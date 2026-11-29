// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { afterEach, describe, expect, it, vi } from "vitest";
import { en } from "../src/i18n/en";
import { fr } from "../src/i18n/fr";
import { createLangStore, initialLang } from "../src/i18n/lang";

describe("§16.1 interface language", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("has the same keys in both tables", () => {
    expect(Object.keys(fr).sort()).toEqual(Object.keys(en).sort());
  });

  it("keeps Powered by Beamstack the same literal in both tables", () => {
    for (const key of ["footer.poweredBy", "footer.beamstack"] as const) {
      expect(fr[key]).toBe(en[key]);
    }
    expect(`${en["footer.poweredBy"]} ${en["footer.beamstack"]}`).toBe("Powered by Beamstack");
  });

  it.each(["fr", "fr-FR", "fr-MA"])("starts in French for %s", (nav) => {
    expect(initialLang(nav)).toBe("fr");
  });

  it.each(["en-US", "ar-MA", "", undefined])("starts in English for %s", (nav) => {
    expect(initialLang(nav)).toBe("en");
  });

  it("mirrors the language to <html lang> on start and on every switch", () => {
    const documentElement = { lang: "" };
    vi.stubGlobal("document", { documentElement });
    const store = createLangStore("en");
    expect(documentElement.lang).toBe("en");
    store.set("fr");
    expect(documentElement.lang).toBe("fr");
    store.set("en");
    expect(documentElement.lang).toBe("en");
  });
});
