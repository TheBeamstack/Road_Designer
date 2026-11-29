// @vitest-environment happy-dom
// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DesignForm, type DesignFormSubmitPayload } from "../src/components/DesignForm";
import { LangProvider } from "../src/i18n";
import { translate, type Lang } from "../src/i18n/lang";
import { defaultDesignConfig } from "../src/lib/types";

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
