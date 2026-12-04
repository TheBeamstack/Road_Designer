// @vitest-environment happy-dom
// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DesignForm, type DesignFormSubmitPayload } from "../src/components/DesignForm";
import { LangProvider } from "../src/i18n";
import { translate, type Lang } from "../src/i18n/lang";
import { REFT_PRESETS, defaultDesignConfig } from "../src/lib/types";

vi.mock("@/lib/api", () => ({
  ApiError: class ApiError extends Error {},
  fetchSampleFile: async (kind: string) => new File([kind], `sample_${kind}`),
  sampleFileUrl: (kind: string) => `/samples/${kind}`,
}));

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

/** Renders the form in `lang`, fills only the company name, presses Generate. */
async function submitDefaults(lang: Lang): Promise<DesignFormSubmitPayload> {
  vi.stubGlobal("navigator", { ...navigator, language: lang === "fr" ? "fr-FR" : "en-US" });
  const container = document.createElement("div");
  document.body.appendChild(container);
  const root = createRoot(container);
  const onSubmit = vi.fn<(p: DesignFormSubmitPayload) => void>();
  await act(async () => {
    root.render(
      <LangProvider>
        <DesignForm onSubmit={onSubmit} submitting={false} />
      </LangProvider>,
    );
  });
  expect(document.documentElement.lang).toBe(lang);

  const step4 = container.querySelectorAll("ol button")[3] as HTMLButtonElement;
  await act(async () => step4.click());

  const label = [...container.querySelectorAll("label")].find((l) =>
    l.textContent?.startsWith(translate(lang, "form.company.label")),
  )!;
  const input = document.getElementById(label.htmlFor) as HTMLInputElement;
  const setValue = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!;
  await act(async () => {
    setValue.call(input, "  BET Test  ");
    input.dispatchEvent(new Event("input", { bubbles: true }));
  });

  const generate = container.querySelector<HTMLButtonElement>('button[type="submit"]')!;
  expect(generate.textContent).toContain(translate(lang, "form.generate"));
  await act(async () => generate.click());

  await act(async () => root.unmount());
  container.remove();
  expect(onSubmit).toHaveBeenCalledTimes(1);
  return onSubmit.mock.calls[0][0];
}

describe("§16.1 the design form is language-neutral on the wire", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("posts the same sample-defaults payload in English and in French", async () => {
    const en = await submitDefaults("en");
    const fr = await submitDefaults("fr");

    const defaults = defaultDesignConfig();
    const expected = {
      ...defaults,
      synth_terrain: null,
      cartouche: { ...defaults.cartouche, company_name: "BET Test" },
    };
    expect(en.config).toEqual(expected);
    expect(fr.config).toEqual(expected);
    expect(JSON.stringify(fr.config)).toBe(JSON.stringify(en.config));
    expect([en.axeFile.name, en.terrainFile?.name]).toEqual(["sample_axe", "sample_terrain"]);
    expect([fr.axeFile.name, fr.terrainFile?.name]).toEqual(["sample_axe", "sample_terrain"]);
  });
});

describe("§17.4 the form exposes r_plan_min and follows the category preset", () => {
  afterEach(() => vi.unstubAllGlobals());

  it.each(["en", "fr"] as const)("prefills, edits and resets r_plan_min (%s)", async (lang) => {
    vi.stubGlobal("navigator", { ...navigator, language: lang === "fr" ? "fr-FR" : "en-US" });
    const container = document.createElement("div");
    document.body.appendChild(container);
    const root = createRoot(container);
    await act(async () => {
      root.render(
        <LangProvider>
          <DesignForm onSubmit={() => {}} submitting={false} />
        </LangProvider>,
      );
    });
    const step2 = container.querySelectorAll("ol button")[1] as HTMLButtonElement;
    await act(async () => step2.click());

    const byLabel = <T extends HTMLElement>(key: Parameters<typeof translate>[1]) => {
      const text = translate(lang, key);
      expect(text).not.toBe(key);
      const label = [...container.querySelectorAll("label")].find((l) =>
        l.textContent?.startsWith(text),
      )!;
      return document.getElementById(label.htmlFor) as T;
    };
    const rPlan = () => byLabel<HTMLInputElement>("form.rPlanMin.label");
    const category = byLabel<HTMLSelectElement>("form.category.label");

    expect(Number(rPlan().value)).toBe(REFT_PRESETS.CAT_1.r_plan_min);

    const setInput = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!;
    await act(async () => {
      setInput.call(rPlan(), "999");
      rPlan().dispatchEvent(new Event("input", { bubbles: true }));
    });
    expect(Number(rPlan().value)).toBe(999);

    for (const cat of ["CAT_2", "CAT_3", "CAT_1"] as const) {
      await act(async () => {
        category.value = cat;
        category.dispatchEvent(new Event("change", { bubbles: true }));
      });
      expect(Number(rPlan().value)).toBe(REFT_PRESETS[cat].r_plan_min);
    }

    await act(async () => root.unmount());
    container.remove();
  });

  it("mirrors config.py's r_plan_min presets", () => {
    expect([REFT_PRESETS.CAT_1, REFT_PRESETS.CAT_2, REFT_PRESETS.CAT_3].map((p) => p.r_plan_min))
      .toEqual([425, 240, 120]);
    expect(defaultDesignConfig().r_plan_min).toBe(REFT_PRESETS.CAT_1.r_plan_min);
  });
});
