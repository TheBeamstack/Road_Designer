import { useMemo, useState } from "react";
import { Button } from "@/components/ui/Button";
import { Field } from "@/components/ui/Field";
import { Select } from "@/components/ui/Select";
import { Section } from "@/components/ui/Section";
import { Stepper, type StepDef } from "@/components/ui/Stepper";
import { useT, type MessageKey } from "@/i18n";
import { fetchSampleFile, sampleFileUrl, ApiError } from "@/lib/api";
import {
  CLASSES_PLATEFORME,
  CLASSES_TRAFIC,
  PRESETS,
  PRESET_GROUPS,
  STANDARDS,
  defaultDesignConfig,
  type ClassePlateforme,
  type ClasseTrafic,
  type ClothoidMode,
  type DesignConfigIn,
  type RoadCategory,
} from "@/lib/types";

export interface DesignFormSubmitPayload {
  axeFile: File;
  terrainFile: File | null;
  config: DesignConfigIn;
}

const STEP_KEYS: MessageKey[] = ["form.step1", "form.step2", "form.step3", "form.step4"];

export function DesignForm({
  onSubmit,
  submitting,
}: {
  onSubmit: (payload: DesignFormSubmitPayload) => void;
  submitting: boolean;
}) {
  const { t } = useT();
  const STEPS: StepDef[] = STEP_KEYS.map((key, i) => ({ id: i + 1, label: t(key) }));
  const [step, setStep] = useState(1);
  const [cfg, setCfg] = useState<DesignConfigIn>(defaultDesignConfig());
  const [axeMode, setAxeMode] = useState<"sample" | "upload">("sample");
  const [axeFile, setAxeFile] = useState<File | null>(null);
  const [terrainMode, setTerrainMode] = useState<"sample" | "upload" | "synthetic">("sample");
  const [terrainFile, setTerrainFile] = useState<File | null>(null);
  const [resolvingSamples, setResolvingSamples] = useState(false);
  const [sampleError, setSampleError] = useState<string | null>(null);

  const companyOk = cfg.cartouche.company_name.trim().length > 0;
  const axeOk = axeMode === "sample" || axeFile !== null;
  const terrainOk = terrainMode !== "upload" || terrainFile !== null;
  // Minimal-input gate for the Generate button — deliberately independent of
  // `step`, so Generate stays clickable from any step the moment the
  // essentials (company name + axe + terrain) are satisfied, exactly as it
  // was before the wizard split the form across steps.
  const readyToRun = companyOk && axeOk && terrainOk && !submitting && !resolvingSamples;

  const missing = useMemo(() => {
    const m: string[] = [];
    if (!companyOk) m.push(t("form.missing.company"));
    if (!axeOk) m.push(t("form.missing.axe"));
    if (!terrainOk) m.push(t("form.missing.terrain"));
    return m;
  }, [companyOk, axeOk, terrainOk, t]);

  function patch(partial: Partial<DesignConfigIn>) {
    setCfg((prev) => ({ ...prev, ...partial }));
  }
  function patchTypical(partial: Partial<DesignConfigIn["typical_section"]>) {
    setCfg((prev) => ({ ...prev, typical_section: { ...prev.typical_section, ...partial } }));
  }
  function patchCartouche(partial: Partial<DesignConfigIn["cartouche"]>) {
    setCfg((prev) => ({ ...prev, cartouche: { ...prev.cartouche, ...partial } }));
  }

  function handleCategoryChange(category: RoadCategory) {
    const preset = PRESETS[category];
    patch({
      road_category: category,
      r_summit: preset.r_summit,
      r_sag: preset.r_sag,
      max_radius: preset.max_radius,
      max_pente: preset.max_pente,
      min_tangent_length: preset.min_tangent_length,
      min_straight_tangent: preset.min_straight_tangent,
      r_plan_min: preset.r_plan_min,
      clothoid_l_min: preset.clothoid_l_min,
      devers_max: preset.devers_max,
      r_devers_min: preset.r_devers_min,
      r_non_deverse: preset.r_non_deverse,
      d_arret: preset.d_arret,
      h_oeil: preset.h_oeil,
      h_obstacle: preset.h_obstacle,
    });
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!readyToRun) return;

    setSampleError(null);
    setResolvingSamples(true);
    let resolvedAxeFile: File;
    let resolvedTerrainFile: File | null;
    try {
      resolvedAxeFile =
        axeMode === "sample" ? await fetchSampleFile("axe") : (axeFile as File);
      resolvedTerrainFile =
        terrainMode === "sample"
          ? await fetchSampleFile("terrain")
          : terrainMode === "upload"
            ? terrainFile
            : null;
    } catch (err) {
      setSampleError(
        err instanceof ApiError ? err.message : t("form.sampleError.fallback")
      );
      setResolvingSamples(false);
      return;
    }
    setResolvingSamples(false);

    const config: DesignConfigIn = {
      ...cfg,
      synth_terrain:
        terrainMode === "synthetic"
          ? {
              z_base: 780.0,
              slope_long: 0.02,
              amplitude: 4.0,
              wavelength: 600.0,
              noise_sigma: 0.4,
              extent: 60.0,
              perp_step: 5.0,
              pk_step: 5.0,
              seed: 42,
            }
          : null,
      cartouche: { ...cfg.cartouche, company_name: cfg.cartouche.company_name.trim() },
    };

    onSubmit({
      axeFile: resolvedAxeFile,
      terrainFile: resolvedTerrainFile,
      config,
    });
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      <div className="rounded-lg border border-navy/10 bg-white px-4 py-3">
        <Stepper label={t("form.stepsLabel")} steps={STEPS} current={step} onJump={setStep} />
      </div>

      {/* ── Step 1 — Données d'entrée ─────────────────────────────────── */}
      {step === 1 && (
        <div className="flex flex-col gap-4">
          <Section title={t("form.inputs.title")} defaultOpen>
            <div className="flex flex-col gap-1 sm:col-span-2">
              <label className="text-sm font-medium text-ink">
                {t("form.axe.label")} <span className="text-accent">★</span>
              </label>
              <div className="flex gap-4 text-sm">
                <label className="flex items-center gap-1.5">
                  <input
                    type="radio"
                    checked={axeMode === "sample"}
                    onChange={() => setAxeMode("sample")}
                  />
                  {t("form.source.sample")}
                </label>
                <label className="flex items-center gap-1.5">
                  <input
                    type="radio"
                    checked={axeMode === "upload"}
                    onChange={() => setAxeMode("upload")}
                  />
                  {t("form.axe.upload")}
                </label>
              </div>
              {axeMode === "upload" ? (
                <input
                  type="file"
                  accept=".txt,.xml"
                  onChange={(e) => setAxeFile(e.target.files?.[0] ?? null)}
                  className="text-sm"
                />
              ) : (
                <p className="text-xs text-muted">
                  {t("form.axe.sampleNote")}{" "}
                  <a
                    href={sampleFileUrl("axe")}
                    download="sample_axe.txt"
                    className="font-medium text-signal hover:underline"
                  >
                    {t("form.source.download")}
                  </a>
                </p>
              )}
              <p className="text-xs text-muted">
                {t("form.axe.format")}
              </p>
            </div>

            <div className="flex flex-col gap-1 sm:col-span-2">
              <label className="text-sm font-medium text-ink">{t("form.terrain.label")}</label>
              <div className="flex gap-4 text-sm">
                <label className="flex items-center gap-1.5">
                  <input
                    type="radio"
                    checked={terrainMode === "sample"}
                    onChange={() => setTerrainMode("sample")}
                  />
                  {t("form.source.sample")}
                </label>
                <label className="flex items-center gap-1.5">
                  <input
                    type="radio"
                    checked={terrainMode === "upload"}
                    onChange={() => setTerrainMode("upload")}
                  />
                  {t("form.terrain.upload")}
                </label>
                <label className="flex items-center gap-1.5">
                  <input
                    type="radio"
                    checked={terrainMode === "synthetic"}
                    onChange={() => setTerrainMode("synthetic")}
                  />
                  {t("form.terrain.synthetic")}
                </label>
              </div>
              {terrainMode === "upload" ? (
                <input
                  type="file"
                  accept=".csv"
                  onChange={(e) => setTerrainFile(e.target.files?.[0] ?? null)}
                  className="text-sm"
                />
              ) : terrainMode === "synthetic" ? (
                <p className="text-xs text-muted">
                  {t("form.terrain.syntheticNote")}
                </p>
              ) : (
                <p className="text-xs text-muted">
                  {t("form.terrain.sampleNote")}{" "}
                  <a
                    href={sampleFileUrl("terrain")}
                    download="sample_terrain.csv"
                    className="font-medium text-signal hover:underline"
                  >
                    {t("form.source.download")}
                  </a>
                </p>
              )}
            </div>
          </Section>
        </div>
      )}

      {/* ── Step 2 — Catégorie REFT, géométrie horizontale, ligne rouge ── */}
      {step === 2 && (
        <div className="flex flex-col gap-4">
          <Section title={t("form.geometry.title")} defaultOpen>
            <Select
              label={t("form.category.label")}
              value={cfg.road_category}
              onChange={(e) => handleCategoryChange(e.target.value as RoadCategory)}
            >
              {STANDARDS.map((standard) => (
                <optgroup key={standard} label={t(`form.category.group.${standard}` as const)}>
                  {PRESET_GROUPS[standard].map((cat) => (
                    <option key={cat} value={cat}>
                      {t(`form.category.${cat}` as const)}
                    </option>
                  ))}
                </optgroup>
              ))}
            </Select>
            <Field
              label={t("form.roadWidth.label")}
              type="number"
              step={0.5}
              value={cfg.road_width}
              onChange={(e) => patch({ road_width: Number(e.target.value) })}
              hint={t("form.roadWidth.hint")}
            />
            <Field
              label={t("form.sampling.label")}
              type="number"
              step={0.5}
              value={cfg.profile_sampling}
              onChange={(e) => patch({ profile_sampling: Number(e.target.value) })}
            />
            <Field
              label={t("form.rPlanMin.label")}
              type="number"
              step={5}
              value={cfg.r_plan_min ?? ""}
              onChange={(e) => patch({ r_plan_min: Number(e.target.value) })}
              hint={t("form.rPlanMin.hint")}
            />
            <Select
              label={t("form.clothoidMode.label")}
              value={cfg.clothoid_mode}
              onChange={(e) => patch({ clothoid_mode: e.target.value as ClothoidMode })}
            >
              <option value="file">{t("form.clothoidMode.file")}</option>
              <option value="compute">{t("form.clothoidMode.compute")}</option>
            </Select>
            <Field
              label={t("form.clothoidLMin.label")}
              type="number"
              step={1}
              value={cfg.clothoid_l_min ?? ""}
              onChange={(e) => patch({ clothoid_l_min: Number(e.target.value) })}
            />
            <Field
              label={t("form.deversMax.label")}
              type="number"
              step={0.5}
              value={cfg.devers_max == null ? "" : +(cfg.devers_max * 100).toFixed(4)}
              onChange={(e) => patch({ devers_max: Number(e.target.value) / 100 })}
            />
            <Field
              label={t("form.rDeversMin.label")}
              type="number"
              step={50}
              value={cfg.r_devers_min ?? ""}
              onChange={(e) => patch({ r_devers_min: Number(e.target.value) })}
            />
            <Field
              label={t("form.rNonDeverse.label")}
              type="number"
              step={50}
              value={cfg.r_non_deverse ?? ""}
              onChange={(e) => patch({ r_non_deverse: Number(e.target.value) })}
              hint={t("form.rNonDeverse.hint")}
            />
          </Section>

          <Section title={t("form.vertical.title")}>
            <Field
              label={t("form.rSummit.label")}
              type="number"
              step={100}
              value={cfg.r_summit ?? ""}
              onChange={(e) => patch({ r_summit: Number(e.target.value) })}
            />
            <Field
              label={t("form.rSag.label")}
              type="number"
              step={100}
              value={cfg.r_sag ?? ""}
              onChange={(e) => patch({ r_sag: Number(e.target.value) })}
            />
            <Field
              label={t("form.maxRadius.label")}
              type="number"
              step={500}
              value={cfg.max_radius ?? ""}
              onChange={(e) => patch({ max_radius: Number(e.target.value) })}
            />
            <Field
              label={t("form.maxPente.label")}
              type="number"
              step={0.5}
              value={cfg.max_pente ?? ""}
              onChange={(e) => patch({ max_pente: Number(e.target.value) })}
            />
            <Field
              label={t("form.minTangent.label")}
              type="number"
              step={10}
              value={cfg.min_tangent_length ?? ""}
              onChange={(e) => patch({ min_tangent_length: Number(e.target.value) })}
            />
            <Field
              label={t("form.minStraight.label")}
              type="number"
              step={5}
              value={cfg.min_straight_tangent ?? ""}
              onChange={(e) => patch({ min_straight_tangent: Number(e.target.value) })}
              hint={t("form.minStraight.hint")}
            />
            <Field
              label={t("form.maxGradeChange.label")}
              type="number"
              step={0.001}
              value={cfg.max_grade_change ?? ""}
              onChange={(e) => patch({ max_grade_change: Number(e.target.value) })}
            />
            <Field
              label={t("form.band.label")}
              type="number"
              step={0.01}
              min={0.02}
              max={0.4}
              value={cfg.vertical_band_ratio ?? ""}
              onChange={(e) => patch({ vertical_band_ratio: Number(e.target.value) })}
              hint={t("form.band.hint")}
            />
            <Field
              label={t("form.dArret.label")}
              type="number"
              step={5}
              value={cfg.d_arret ?? ""}
              onChange={(e) => patch({ d_arret: Number(e.target.value) })}
              hint={t("form.dArret.hint")}
            />
            <Field
              label={t("form.hOeil.label")}
              type="number"
              step={0.05}
              value={cfg.h_oeil ?? ""}
              onChange={(e) => patch({ h_oeil: Number(e.target.value) })}
            />
            <Field
              label={t("form.hObstacle.label")}
              type="number"
              step={0.05}
              value={cfg.h_obstacle ?? ""}
              onChange={(e) => patch({ h_obstacle: Number(e.target.value) })}
            />
          </Section>
        </div>
      )}

      {/* ── Step 3 — Section type, cubatures, mise en page PDF ──────────── */}
      {step === 3 && (
        <div className="flex flex-col gap-4">
          <Section title={t("form.section.title")} defaultOpen>
            <Field
              label={t("form.crownSlope.label")}
              type="number"
              step={0.1}
              value={cfg.typical_section.crown_slope_pct}
              onChange={(e) => patchTypical({ crown_slope_pct: Number(e.target.value) })}
            />
            <Field
              label={t("form.accotementWidth.label")}
              type="number"
              step={0.1}
              value={cfg.typical_section.accotement_width}
              onChange={(e) => patchTypical({ accotement_width: Number(e.target.value) })}
            />
            <Field
              label={t("form.accotementSlope.label")}
              type="number"
              step={0.1}
              value={cfg.typical_section.accotement_slope_pct}
              onChange={(e) => patchTypical({ accotement_slope_pct: Number(e.target.value) })}
            />
            <Field
              label={t("form.ditchDepth.label")}
              type="number"
              step={0.1}
              value={cfg.typical_section.ditch_depth}
              onChange={(e) => patchTypical({ ditch_depth: Number(e.target.value) })}
            />
            <Field
              label={t("form.ditchWidth.label")}
              type="number"
              step={0.1}
              value={cfg.typical_section.ditch_width}
              onChange={(e) => patchTypical({ ditch_width: Number(e.target.value) })}
            />
            <Field
              label={t("form.talusDeblai.label")}
              type="number"
              step={0.05}
              value={cfg.typical_section.talus_deblai_h_v}
              onChange={(e) => patchTypical({ talus_deblai_h_v: Number(e.target.value) })}
            />
            <Field
              label={t("form.talusRemblai.label")}
              type="number"
              step={0.05}
              value={cfg.typical_section.talus_remblai_h_v}
              onChange={(e) => patchTypical({ talus_remblai_h_v: Number(e.target.value) })}
            />
            <Field
              label={t("form.ptStep.label")}
              type="number"
              step={1}
              min={1}
              value={cfg.cross_section_step_pk}
              onChange={(e) => patch({ cross_section_step_pk: Number(e.target.value) })}
            />
            <Field
              label={t("form.ptExtent.label")}
              type="number"
              step={0.5}
              min={0}
              value={cfg.cross_section_extent ?? 0}
              onChange={(e) => {
                const v = Number(e.target.value);
                patch({ cross_section_extent: v > 0 ? v : null });
              }}
              hint={t("form.ptExtent.hint")}
            />
          </Section>

          <Section title={t("form.chaussee.title")}>
            <Field
              label={t("form.plJour.label")}
              type="number"
              step={10}
              min={0}
              value={cfg.pl_jour ?? ""}
              onChange={(e) =>
                patch({ pl_jour: e.target.value === "" ? null : Number(e.target.value) })
              }
              hint={t("form.plJour.hint")}
            />
            <Field
              label={t("form.tauxCroissance.label")}
              type="number"
              step={0.5}
              value={cfg.taux_croissance == null ? "" : +(cfg.taux_croissance * 100).toFixed(4)}
              onChange={(e) =>
                patch({
                  taux_croissance: e.target.value === "" ? null : Number(e.target.value) / 100,
                })
              }
            />
            <Field
              label={t("form.dureeVie.label")}
              type="number"
              step={1}
              min={1}
              value={cfg.duree_vie ?? ""}
              onChange={(e) =>
                patch({ duree_vie: e.target.value === "" ? null : Number(e.target.value) })
              }
            />
            <Select
              label={t("form.classeTrafic.label")}
              value={cfg.classe_trafic ?? ""}
              onChange={(e) =>
                patch({ classe_trafic: (e.target.value || null) as ClasseTrafic | null })
              }
              hint={t("form.classeTrafic.hint")}
            >
              <option value="">{t("form.classe.none")}</option>
              {CLASSES_TRAFIC.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </Select>
            <Select
              label={t("form.classePlateforme.label")}
              value={cfg.classe_plateforme ?? ""}
              onChange={(e) =>
                patch({ classe_plateforme: (e.target.value || null) as ClassePlateforme | null })
              }
              hint={t("form.classePlateforme.hint")}
            >
              <option value="">{t("form.classe.none")}</option>
              {CLASSES_PLATEFORME.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </Select>
          </Section>

          <Section title={t("form.layout.title")}>
            <Field
              label={t("form.sheetLength.label")}
              type="number"
              step={50}
              value={cfg.sheet_length_pk}
              onChange={(e) => patch({ sheet_length_pk: Number(e.target.value) })}
            />
            <Field
              label={t("form.hScale.label")}
              type="number"
              step={0.1}
              value={cfg.h_scale}
              onChange={(e) => patch({ h_scale: Number(e.target.value) })}
            />
            <Field
              label={t("form.vScale.label")}
              type="number"
              step={1}
              value={cfg.v_scale}
              onChange={(e) => patch({ v_scale: Number(e.target.value) })}
            />
            <Field
              label={t("form.dpi.label")}
              type="number"
              step={50}
              min={100}
              max={400}
              value={cfg.pdf_dpi}
              onChange={(e) => patch({ pdf_dpi: Number(e.target.value) })}
            />
            <Field
              label={t("form.planH.label")}
              type="number"
              step={100}
              value={cfg.pdf_plan_h_scale ?? 0}
              onChange={(e) => {
                const v = Number(e.target.value);
                patch({ pdf_plan_h_scale: v > 0 ? v : null });
              }}
            />
            <Field
              label={t("form.planV.label")}
              type="number"
              step={10}
              value={cfg.pdf_plan_v_scale ?? 0}
              onChange={(e) => {
                const v = Number(e.target.value);
                patch({ pdf_plan_v_scale: v > 0 ? v : null });
              }}
            />
            <Field
              label={t("form.ptH.label")}
              type="number"
              step={10}
              value={cfg.pdf_pt_h_scale ?? 0}
              onChange={(e) => {
                const v = Number(e.target.value);
                patch({ pdf_pt_h_scale: v > 0 ? v : null });
              }}
            />
            <Field
              label={t("form.ptV.label")}
              type="number"
              step={5}
              value={cfg.pdf_pt_v_scale ?? 0}
              onChange={(e) => {
                const v = Number(e.target.value);
                patch({ pdf_pt_v_scale: v > 0 ? v : null });
              }}
              hint={t("form.ptV.hint")}
            />
          </Section>
        </div>
      )}

      {/* ── Step 4 — Cartouche ───────────────────────────────────────── */}
      {step === 4 && (
        <div className="flex flex-col gap-4">
          <Section title={t("form.cartouche.title")} defaultOpen>
            <Field
              label={t("form.company.label")}
              required
              value={cfg.cartouche.company_name}
              onChange={(e) => patchCartouche({ company_name: e.target.value })}
              hint={t("form.company.hint")}
              error={!companyOk ? t("form.company.error") : undefined}
            />
            <Field
              label={t("form.projet.label")}
              value={cfg.cartouche.projet}
              onChange={(e) => patchCartouche({ projet: e.target.value })}
            />
            <Field
              label={t("form.maitreOuvrage.label")}
              value={cfg.cartouche.maitre_ouvrage}
              onChange={(e) => patchCartouche({ maitre_ouvrage: e.target.value })}
            />
            <Field
              label={t("form.bet.label")}
              value={cfg.cartouche.bet}
              onChange={(e) => patchCartouche({ bet: e.target.value })}
            />
            <Field
              label={t("form.designer.label")}
              value={cfg.cartouche.designer}
              onChange={(e) => patchCartouche({ designer: e.target.value })}
            />
            <Field
              label={t("form.planN.label")}
              value={cfg.cartouche.plan_n}
              onChange={(e) => patchCartouche({ plan_n: e.target.value })}
            />
            <Field
              label={t("form.indice.label")}
              value={cfg.cartouche.indice}
              onChange={(e) => patchCartouche({ indice: e.target.value })}
            />
            <Field
              label={t("form.date.label")}
              value={cfg.cartouche.date}
              onChange={(e) => patchCartouche({ date: e.target.value })}
            />
            <Field
              label={t("form.echelleH.label")}
              value={cfg.cartouche.echelle_h}
              onChange={(e) => patchCartouche({ echelle_h: e.target.value })}
            />
            <Field
              label={t("form.echelleV.label")}
              value={cfg.cartouche.echelle_v}
              onChange={(e) => patchCartouche({ echelle_v: e.target.value })}
            />
          </Section>
        </div>
      )}

      {/* Persistent footer — Back/Next navigate steps, but Generate is always
          visible and clickable the moment the minimal inputs are satisfied,
          regardless of which step is showing. */}
      <div className="sticky bottom-0 -mx-1 mt-2 flex flex-col gap-2 border-t border-navy/10 bg-white/95 px-1 py-3 backdrop-blur sm:flex-row sm:items-center sm:justify-between">
        <div className="flex gap-2">
          <Button
            type="button"
            variant="outline"
            onClick={() => setStep((s) => Math.max(1, s - 1))}
            disabled={step === 1}
          >
            {t("form.prev")}
          </Button>
          <Button
            type="button"
            variant="outline"
            onClick={() => setStep((s) => Math.min(STEPS.length, s + 1))}
            disabled={step === STEPS.length}
          >
            {t("form.next")}
          </Button>
        </div>
        <div className="flex flex-col items-stretch gap-1 sm:items-end">
          <Button
            type="submit"
            disabled={!readyToRun}
            className="gap-1.5 sm:w-56"
            title={missing.join(", ")}
          >
            {submitting || resolvingSamples ? (
              <svg viewBox="0 0 16 16" className="h-4 w-4 animate-spin" fill="none" aria-hidden>
                <circle cx="8" cy="8" r="6" stroke="currentColor" strokeWidth="1.6" opacity="0.3" />
                <path d="M14 8a6 6 0 0 0-6-6" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
              </svg>
            ) : (
              <svg viewBox="0 0 16 16" className="h-4 w-4" fill="none" aria-hidden>
                <path d="M4 8h7m0 0-3-3m3 3-3 3" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            )}
            {submitting
              ? t("form.generating")
              : resolvingSamples
                ? t("form.loadingSamples")
                : t("form.generate")}
          </Button>
          {!readyToRun && !submitting && missing.length > 0 && (
            <p className="text-xs text-accent">{t("form.missing", { items: missing.join(", ") })}</p>
          )}
        </div>
      </div>

      {/* Always visible regardless of step — a failed sample fetch (backend
          unreachable, misconfigured VITE_API_BASE_URL, CORS) must never fail
          silently just because the user isn't currently on step 1. */}
      {sampleError && (
        <div className="rounded-md border border-accent/30 bg-accent/5 px-4 py-3 text-sm text-accent">
          <p className="font-semibold">{t("form.sampleError.title")}</p>
          <p className="mt-0.5">{sampleError}</p>
        </div>
      )}
    </form>
  );
}
