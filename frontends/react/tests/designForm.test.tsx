// @vitest-environment happy-dom
// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DesignForm, type DesignFormSubmitPayload } from "../src/components/DesignForm";
import { LangProvider } from "../src/i18n";
import { translate, type Lang } from "../src/i18n/lang";
import {
  CLASSES_PLATEFORME,
  CLASSES_TRAFIC,
  PRESETS,
  PRESET_GROUPS,
  ROAD_CATEGORIES,
  STANDARDS,
  defaultDesignConfig,
} from "../src/lib/types";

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

    expect(Number(rPlan().value)).toBe(PRESETS.CAT_1.r_plan_min);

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
      expect(Number(rPlan().value)).toBe(PRESETS[cat].r_plan_min);
    }

    await act(async () => root.unmount());
    container.remove();
  });

  it("mirrors config.py's §18 presets", () => {
    const presets = [PRESETS.CAT_1, PRESETS.CAT_2, PRESETS.CAT_3];
    expect(presets.map((p) => [p.clothoid_l_min, p.devers_max, p.r_devers_min, p.r_non_deverse]))
      .toEqual([[68, 0.07, 900, 1300], [54, 0.07, 650, 900], [41, 0.07, 450, 600]]);
    expect(defaultDesignConfig().clothoid_mode).toBe("file");
  });

  it("mirrors config.py's r_plan_min presets", () => {
    expect([PRESETS.CAT_1, PRESETS.CAT_2, PRESETS.CAT_3].map((p) => p.r_plan_min))
      .toEqual([425, 240, 120]);
    expect(defaultDesignConfig().r_plan_min).toBe(PRESETS.CAT_1.r_plan_min);
  });
});

describe("§18.4 the form exposes clothoid_mode and the four §18 figures", () => {
  afterEach(() => vi.unstubAllGlobals());

  it.each(["en", "fr"] as const)("prefills them per category and posts them (%s)", async (lang) => {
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
    const goTo = async (n: number) => {
      const btn = container.querySelectorAll("ol button")[n - 1] as HTMLButtonElement;
      await act(async () => btn.click());
    };
    const byLabel = <T extends HTMLElement>(key: Parameters<typeof translate>[1]) => {
      const text = translate(lang, key);
      expect(text).not.toBe(key);
      const label = [...container.querySelectorAll("label")].find((l) =>
        l.textContent?.startsWith(text),
      )!;
      return document.getElementById(label.htmlFor) as T;
    };
    const setInput = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!;
    const type = async (key: Parameters<typeof translate>[1], value: string) => {
      const input = byLabel<HTMLInputElement>(key);
      await act(async () => {
        setInput.call(input, value);
        input.dispatchEvent(new Event("input", { bubbles: true }));
      });
    };
    const choose = async (key: Parameters<typeof translate>[1], value: string) => {
      const select = byLabel<HTMLSelectElement>(key);
      await act(async () => {
        select.value = value;
        select.dispatchEvent(new Event("change", { bubbles: true }));
      });
    };
    const shown = () => ({
      mode: byLabel<HTMLSelectElement>("form.clothoidMode.label").value,
      l: Number(byLabel<HTMLInputElement>("form.clothoidLMin.label").value),
      dPct: Number(byLabel<HTMLInputElement>("form.deversMax.label").value),
      rdm: Number(byLabel<HTMLInputElement>("form.rDeversMin.label").value),
      rnd: Number(byLabel<HTMLInputElement>("form.rNonDeverse.label").value),
    });

    await goTo(2);
    for (const cat of ["CAT_1", "CAT_2", "CAT_3"] as const) {
      await choose("form.category.label", cat);
      const p = PRESETS[cat];
      expect(shown()).toEqual({
        mode: "file", l: p.clothoid_l_min, dPct: Math.round(p.devers_max * 1e4) / 100,
        rdm: p.r_devers_min, rnd: p.r_non_deverse,
      });
    }

    await choose("form.clothoidMode.label", "compute");
    await type("form.clothoidLMin.label", "80");
    await type("form.deversMax.label", "6");
    await type("form.rDeversMin.label", "700");
    await type("form.rNonDeverse.label", "1100");

    await goTo(4);
    await type("form.company.label", "BET Test");
    const generate = container.querySelector<HTMLButtonElement>('button[type="submit"]')!;
    await act(async () => generate.click());
    await act(async () => root.unmount());
    container.remove();

    expect(onSubmit).toHaveBeenCalledTimes(1);
    const sent = onSubmit.mock.calls[0][0].config;
    expect(sent.road_category).toBe("CAT_3");
    expect(sent.clothoid_mode).toBe("compute");
    expect(sent.clothoid_l_min).toBe(80);
    expect(sent.devers_max).toBeCloseTo(0.06, 12);
    expect(sent.r_devers_min).toBe(700);
    expect(sent.r_non_deverse).toBe(1100);
  });
});

describe("§19.3 the form exposes the three sight-distance figures and accepts a LandXML axe", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("mirrors config.py's §19 presets", () => {
    const presets = [PRESETS.CAT_1, PRESETS.CAT_2, PRESETS.CAT_3];
    expect(presets.map((p) => [p.d_arret, p.h_oeil, p.h_obstacle]))
      .toEqual([[130, 1.0, 0.15], [85, 1.0, 0.15], [50, 1.0, 0.15]]);
    const d = defaultDesignConfig();
    expect([d.d_arret, d.h_oeil, d.h_obstacle]).toEqual([130, 1.0, 0.15]);
  });

  it.each(["en", "fr"] as const)("prefills them per category, takes an .xml axe and posts both (%s)", async (lang) => {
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
    const goTo = async (n: number) => {
      const btn = container.querySelectorAll("ol button")[n - 1] as HTMLButtonElement;
      await act(async () => btn.click());
    };
    const byLabel = <T extends HTMLElement>(key: Parameters<typeof translate>[1]) => {
      const text = translate(lang, key);
      expect(text).not.toBe(key);
      const label = [...container.querySelectorAll("label")].find((l) =>
        l.textContent?.startsWith(text),
      )!;
      return document.getElementById(label.htmlFor) as T;
    };
    const setInput = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!;
    const type = async (key: Parameters<typeof translate>[1], value: string) => {
      const input = byLabel<HTMLInputElement>(key);
      await act(async () => {
        setInput.call(input, value);
        input.dispatchEvent(new Event("input", { bubbles: true }));
      });
    };
    const shown = () => [
      Number(byLabel<HTMLInputElement>("form.dArret.label").value),
      Number(byLabel<HTMLInputElement>("form.hOeil.label").value),
      Number(byLabel<HTMLInputElement>("form.hObstacle.label").value),
    ];

    // Step 1: upload an .xml axe through the file input.
    const uploadRadio = [...container.querySelectorAll("label")]
      .find((l) => l.textContent === translate(lang, "form.axe.upload"))!
      .querySelector("input")!;
    await act(async () => uploadRadio.click());
    const fileInput = container.querySelector<HTMLInputElement>('input[type="file"]')!;
    expect(fileInput.accept.split(",")).toEqual([".txt", ".xml"]);
    const xml = new File(["<LandXML/>"], "trace.xml", { type: "application/xml" });
    Object.defineProperty(fileInput, "files", { value: [xml] });
    await act(async () => {
      fileInput.dispatchEvent(new Event("change", { bubbles: true }));
    });

    // Step 2: the three figures follow the category preset, then are edited.
    await goTo(2);
    for (const cat of ["CAT_2", "CAT_3", "CAT_1"] as const) {
      const select = byLabel<HTMLSelectElement>("form.category.label");
      await act(async () => {
        select.value = cat;
        select.dispatchEvent(new Event("change", { bubbles: true }));
      });
      const p = PRESETS[cat];
      expect(shown()).toEqual([p.d_arret, p.h_oeil, p.h_obstacle]);
    }
    await type("form.dArret.label", "160");
    await type("form.hOeil.label", "1.1");
    await type("form.hObstacle.label", "0.35");

    await goTo(4);
    await type("form.company.label", "BET Test");
    const generate = container.querySelector<HTMLButtonElement>('button[type="submit"]')!;
    await act(async () => generate.click());
    await act(async () => root.unmount());
    container.remove();

    expect(onSubmit).toHaveBeenCalledTimes(1);
    const payload = onSubmit.mock.calls[0][0];
    expect(payload.axeFile).toBe(xml);
    expect([payload.config.d_arret, payload.config.h_oeil, payload.config.h_obstacle])
      .toEqual([160, 1.1, 0.35]);

    // The real createDesign carries the payload onto the POST /designs request.
    const api = await vi.importActual<typeof import("../src/lib/api")>("../src/lib/api");
    const fetchMock = vi.fn(async (_url: string, _init: RequestInit) =>
      new Response(JSON.stringify({ job_id: "j", status: "queued" }), { status: 202 }));
    vi.stubGlobal("fetch", fetchMock);
    await api.createDesign(payload);
    const body = fetchMock.mock.calls[0][1].body as FormData;
    expect((body.get("axe") as File).name).toBe("trace.xml");
    const sent = JSON.parse(body.get("config") as string);
    expect([sent.d_arret, sent.h_oeil, sent.h_obstacle]).toEqual([160, 1.1, 0.35]);
  });
});

describe("§20.3 the category select lists the nine presets grouped by standard", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("keeps PRESETS keyed by the nine categories, grouped in the engine's order", () => {
    expect(Object.keys(PRESETS)).toEqual([...ROAD_CATEGORIES]);
    expect(STANDARDS.flatMap((s) => PRESET_GROUPS[s])).toEqual([...ROAD_CATEGORIES]);
  });

  it.each(["en", "fr"] as const)("prefills every figure from ICTAAL_L1 and ARP_R80 and posts road_category (%s)", async (lang) => {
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
    const goTo = async (n: number) => {
      const btn = container.querySelectorAll("ol button")[n - 1] as HTMLButtonElement;
      await act(async () => btn.click());
    };
    const byLabel = <T extends HTMLElement>(key: Parameters<typeof translate>[1]) => {
      const text = translate(lang, key);
      expect(text).not.toBe(key);
      const label = [...container.querySelectorAll("label")].find((l) =>
        l.textContent?.startsWith(text),
      )!;
      return document.getElementById(label.htmlFor) as T;
    };
    const num = (key: Parameters<typeof translate>[1]) => Number(byLabel<HTMLInputElement>(key).value);
    const shown = () => ({
      r_summit: num("form.rSummit.label"),
      r_sag: num("form.rSag.label"),
      max_radius: num("form.maxRadius.label"),
      max_pente: num("form.maxPente.label"),
      min_tangent_length: num("form.minTangent.label"),
      min_straight_tangent: num("form.minStraight.label"),
      r_plan_min: num("form.rPlanMin.label"),
      clothoid_l_min: num("form.clothoidLMin.label"),
      devers_max: num("form.deversMax.label") / 100,
      r_devers_min: num("form.rDeversMin.label"),
      r_non_deverse: num("form.rNonDeverse.label"),
      d_arret: num("form.dArret.label"),
      h_oeil: num("form.hOeil.label"),
      h_obstacle: num("form.hObstacle.label"),
    });

    await goTo(2);
    const select = byLabel<HTMLSelectElement>("form.category.label");
    const groups = [...select.querySelectorAll("optgroup")];
    expect(groups.map((g) => g.label)).toEqual(
      STANDARDS.map((s) => translate(lang, `form.category.group.${s}` as const)),
    );
    expect(groups.map((g) => [...g.querySelectorAll("option")].map((o) => o.value)))
      .toEqual(STANDARDS.map((s) => PRESET_GROUPS[s]));
    for (const o of select.querySelectorAll("option")) {
      const key = `form.category.${o.value}` as Parameters<typeof translate>[1];
      expect(o.textContent).toBe(translate(lang, key));
      expect(o.textContent).not.toBe(key);
    }

    for (const cat of ["ICTAAL_L1", "ARP_R80"] as const) {
      await act(async () => {
        select.value = cat;
        select.dispatchEvent(new Event("change", { bubbles: true }));
      });
      expect(shown()).toEqual(PRESETS[cat]);
    }

    await goTo(4);
    const company = byLabel<HTMLInputElement>("form.company.label");
    const setInput = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!;
    await act(async () => {
      setInput.call(company, "BET Test");
      company.dispatchEvent(new Event("input", { bubbles: true }));
    });
    const generate = container.querySelector<HTMLButtonElement>('button[type="submit"]')!;
    await act(async () => generate.click());
    await act(async () => root.unmount());
    container.remove();

    expect(onSubmit).toHaveBeenCalledTimes(1);
    const payload = onSubmit.mock.calls[0][0];
    expect(payload.config.road_category).toBe("ARP_R80");

    const api = await vi.importActual<typeof import("../src/lib/api")>("../src/lib/api");
    const fetchMock = vi.fn(async (_url: string, _init: RequestInit) =>
      new Response(JSON.stringify({ job_id: "j", status: "queued" }), { status: 202 }));
    vi.stubGlobal("fetch", fetchMock);
    await api.createDesign(payload);
    const sent = JSON.parse((fetchMock.mock.calls[0][1].body as FormData).get("config") as string);
    expect(sent.road_category).toBe("ARP_R80");
    expect(sent.r_summit).toBe(PRESETS.ARP_R80.r_summit);
  });
});

describe("§21.3 the form exposes the five chaussée fields", () => {
  afterEach(() => vi.unstubAllGlobals());

  type Key = Parameters<typeof translate>[1];
  interface Ui {
    type: (key: Key, value: string) => Promise<void>;
    choose: (key: Key, value: string) => Promise<void>;
    options: (key: Key) => string[];
  }

  /** Renders the form, lets `fill` act on step 3, fills the company name, returns the POSTed config. */
  async function postedConfig(lang: Lang, fill: (ui: Ui) => Promise<void>) {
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
    const goTo = async (n: number) => {
      const btn = container.querySelectorAll("ol button")[n - 1] as HTMLButtonElement;
      await act(async () => btn.click());
    };
    const byLabel = <T extends HTMLElement>(key: Key) => {
      const text = translate(lang, key);
      expect(text).not.toBe(key);
      const label = [...container.querySelectorAll("label")].find((l) =>
        l.textContent?.startsWith(text),
      )!;
      return document.getElementById(label.htmlFor) as T;
    };
    const setInput = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!;
    const ui: Ui = {
      type: async (key, value) => {
        const input = byLabel<HTMLInputElement>(key);
        await act(async () => {
          setInput.call(input, value);
          input.dispatchEvent(new Event("input", { bubbles: true }));
        });
      },
      choose: async (key, value) => {
        const select = byLabel<HTMLSelectElement>(key);
        await act(async () => {
          select.value = value;
          select.dispatchEvent(new Event("change", { bubbles: true }));
        });
      },
      options: (key) =>
        [...byLabel<HTMLSelectElement>(key).querySelectorAll("option")].map((o) => o.value),
    };

    await goTo(3);
    await fill(ui);
    await goTo(4);
    await ui.type("form.company.label", "BET Test");
    const generate = container.querySelector<HTMLButtonElement>('button[type="submit"]')!;
    await act(async () => generate.click());
    await act(async () => root.unmount());
    container.remove();
    expect(onSubmit).toHaveBeenCalledTimes(1);

    const api = await vi.importActual<typeof import("../src/lib/api")>("../src/lib/api");
    const fetchMock = vi.fn(async (_url: string, _init: RequestInit) =>
      new Response(JSON.stringify({ job_id: "j", status: "queued" }), { status: 202 }));
    vi.stubGlobal("fetch", fetchMock);
    await api.createDesign(onSubmit.mock.calls[0][0]);
    return JSON.parse((fetchMock.mock.calls[0][1].body as FormData).get("config") as string);
  }

  it.each(["en", "fr"] as const)("posts the five fields onto the request (%s)", async (lang) => {
    const sent = await postedConfig(lang, async (ui) => {
      expect(ui.options("form.classeTrafic.label")).toEqual(["", ...CLASSES_TRAFIC]);
      expect(ui.options("form.classePlateforme.label")).toEqual(["", ...CLASSES_PLATEFORME]);
      await ui.type("form.plJour.label", "300");
      await ui.type("form.tauxCroissance.label", "5");
      await ui.type("form.dureeVie.label", "15");
      await ui.choose("form.classeTrafic.label", "TC5");
      await ui.choose("form.classePlateforme.label", "P2");
    });
    expect(sent.pl_jour).toBe(300);
    expect(sent.taux_croissance).toBeCloseTo(0.05, 12);
    expect(sent.duree_vie).toBe(15);
    expect([sent.classe_trafic, sent.classe_plateforme]).toEqual(["TC5", "P2"]);
  });

  it("leaves a class unset when its empty choice is picked back", async () => {
    const sent = await postedConfig("en", async (ui) => {
      await ui.choose("form.classeTrafic.label", "TC3");
      await ui.choose("form.classePlateforme.label", "P4");
      await ui.choose("form.classeTrafic.label", "");
      await ui.choose("form.classePlateforme.label", "");
      await ui.type("form.plJour.label", "120");
      await ui.type("form.plJour.label", "");
    });
    expect([sent.pl_jour, sent.classe_trafic, sent.classe_plateforme]).toEqual([null, null, null]);
    const d = defaultDesignConfig();
    expect([sent.taux_croissance, sent.duree_vie]).toEqual([d.taux_croissance, d.duree_vie]);
  });

  it("sends a cleared number field as unset, never 0", async () => {
    const sent = await postedConfig("en", async (ui) => {
      await ui.type("form.plJour.label", "300");
      await ui.type("form.plJour.label", "");
      await ui.type("form.tauxCroissance.label", "");
      await ui.type("form.dureeVie.label", "");
    });
    expect([sent.pl_jour, sent.taux_croissance, sent.duree_vie]).toEqual([null, null, null]);
  });
});
