// Mirrors backend/app/schemas.py — keep in sync by hand (the two frontends
// and the backend are separate deployables; see docs/INVARIANTS.md's three-surface
// architecture section).

import presetTable from "./presets.json";

// The nine presets of road_designer/config.py's PRESET_NAMES, in order (INVARIANTS § 20.1).
export const ROAD_CATEGORIES = [
  "CAT_1", "CAT_2", "CAT_3",
  "ICTAAL_L1", "ICTAAL_L2",
  "ARP_R60", "ARP_R80", "ARP_T80", "ARP_T100",
] as const;
export type RoadCategory = (typeof ROAD_CATEGORIES)[number];
export const STANDARDS = ["REFT", "ICTAAL", "ARP"] as const;
export type Standard = (typeof STANDARDS)[number];
export type ClothoidMode = "file" | "compute";
// config.py's TRAFFIC_CLASSES and PLATEFORME_CLASSES (INVARIANTS § 21.1).
export const CLASSES_TRAFIC = ["TC1", "TC2", "TC3", "TC4", "TC5", "TC6"] as const;
export type ClasseTrafic = (typeof CLASSES_TRAFIC)[number];
export const CLASSES_PLATEFORME = ["P1", "P2", "P3", "P4"] as const;
export type ClassePlateforme = (typeof CLASSES_PLATEFORME)[number];

export interface TypicalSectionIn {
  crown_slope_pct: number;
  accotement_width: number;
  accotement_slope_pct: number;
  ditch_depth: number;
  ditch_width: number;
  talus_deblai_h_v: number;
  talus_remblai_h_v: number;
}

export interface CartoucheInfoIn {
  company_name: string;
  projet: string;
  maitre_ouvrage: string;
  bet: string;
  designer: string;
  plan_n: string;
  indice: string;
  date: string;
  echelle_h: string;
  echelle_v: string;
}

export interface SynthTerrainParams {
  z_base: number;
  slope_long: number;
  amplitude: number;
  wavelength: number;
  noise_sigma: number;
  extent: number;
  perp_step: number;
  pk_step: number;
  seed: number;
}

export interface DesignConfigIn {
  road_category: RoadCategory;
  road_width: number;
  profile_sampling: number;

  r_summit: number | null;
  r_sag: number | null;
  max_radius: number | null;
  max_pente: number | null;
  min_tangent_length: number | null;
  min_straight_tangent: number | null;
  r_plan_min: number | null;
  clothoid_mode: ClothoidMode;
  clothoid_l_min: number | null;
  devers_max: number | null; // fraction, like the engine
  r_devers_min: number | null;
  r_non_deverse: number | null;
  d_arret: number | null;
  h_oeil: number | null;
  h_obstacle: number | null;
  max_grade_change: number | null;
  vertical_band_ratio: number | null;

  // Chaussée (§ 21.2); designed only when pl_jour or classe_trafic is set.
  pl_jour: number | null;
  // null (a cleared field) is sent unset, so the backend keeps the engine default (§ 21.2).
  taux_croissance: number | null; // fraction, like the engine
  duree_vie: number | null;
  classe_trafic: ClasseTrafic | null;
  classe_plateforme: ClassePlateforme | null;

  h_scale: number;
  v_scale: number;

  typical_section: TypicalSectionIn;
  cross_section_step_pk: number;
  cross_section_extent: number | null;

  sheet_length_pk: number;
  pdf_dpi: number;
  pdf_plan_h_scale: number | null;
  pdf_plan_v_scale: number | null;
  pdf_pt_h_scale: number | null;
  pdf_pt_v_scale: number | null;

  cartouche: CartoucheInfoIn;
  synth_terrain: SynthTerrainParams | null;
}

export type JobStatusValue = "queued" | "running" | "done" | "error";

export interface JobFiles {
  dxf: string;
  xlsx: string;
  pdf_plan: string;
  pdf_pt: string;
  ifc: string;
}

export interface JobStatus {
  job_id: string;
  status: JobStatusValue;
  files: JobFiles | null;
  warnings: string[] | null;
  error: string | null;
  // Set while running: the build stage, and during PDF rendering page k of N (N counts the cover).
  stage?: string | null;
  page?: number | null;
  pages?: number | null;
}

export interface PreviewPayload {
  plan: {
    axis: [number, number][];
    edges_left: [number, number][];
    edges_right: [number, number][];
  };
  profile: {
    pk: number[];
    tn: number[];
    projet: number[];
  };
  bruckner: {
    pk: number[];
    m: number[];
  };
}

// Presets — mirror road_designer/config.py's get_preset(), used only to prefill the form;
// the backend re-derives the authoritative preset via get_preset(road_category).
// tests/test_spa_presets.py keeps presets.json equal to the engine.
export interface Preset {
  r_summit: number;
  r_sag: number;
  max_radius: number;
  max_pente: number;
  min_tangent_length: number;
  min_straight_tangent: number;
  r_plan_min: number;
  clothoid_l_min: number;
  devers_max: number;
  r_devers_min: number;
  r_non_deverse: number;
  d_arret: number;
  h_oeil: number;
  h_obstacle: number;
}

const TABLE: Record<Standard, Record<string, Preset>> = presetTable;

/** Each standard's presets, in the engine's order (§ 20.3 groups the select by standard). */
export const PRESET_GROUPS = Object.fromEntries(
  STANDARDS.map((s) => [s, Object.keys(TABLE[s]) as RoadCategory[]]),
) as Record<Standard, RoadCategory[]>;

export const PRESETS = Object.fromEntries(
  STANDARDS.flatMap((s) => Object.entries(TABLE[s])),
) as Record<RoadCategory, Preset>;

export function defaultDesignConfig(): DesignConfigIn {
  const p = PRESETS.CAT_1;
  return {
    road_category: "CAT_1",
    road_width: 7.0,
    profile_sampling: 1.0,
    r_summit: p.r_summit,
    r_sag: p.r_sag,
    max_radius: p.max_radius,
    max_pente: p.max_pente,
    min_tangent_length: p.min_tangent_length,
    min_straight_tangent: p.min_straight_tangent,
    r_plan_min: p.r_plan_min,
    clothoid_mode: "file",
    clothoid_l_min: p.clothoid_l_min,
    devers_max: p.devers_max,
    r_devers_min: p.r_devers_min,
    r_non_deverse: p.r_non_deverse,
    d_arret: p.d_arret,
    h_oeil: p.h_oeil,
    h_obstacle: p.h_obstacle,
    max_grade_change: 0.005,
    vertical_band_ratio: 0.13,
    pl_jour: null,
    taux_croissance: 0.04,
    duree_vie: 20,
    classe_trafic: null,
    classe_plateforme: null,
    h_scale: 1.0,
    v_scale: 10.0,
    typical_section: {
      crown_slope_pct: 2.5,
      accotement_width: 1.5,
      accotement_slope_pct: 4.0,
      ditch_depth: 0.5,
      ditch_width: 1.0,
      talus_deblai_h_v: 2 / 3,
      talus_remblai_h_v: 3 / 2,
    },
    cross_section_step_pk: 1,
    cross_section_extent: null,
    sheet_length_pk: 500,
    pdf_dpi: 200,
    pdf_plan_h_scale: null,
    pdf_plan_v_scale: null,
    pdf_pt_h_scale: 100,
    pdf_pt_v_scale: 25,
    cartouche: {
      company_name: "",
      projet: "",
      maitre_ouvrage: "",
      bet: "",
      designer: "",
      plan_n: "PLAN",
      indice: "A",
      date: "",
      echelle_h: "1/1000",
      echelle_v: "1/100",
    },
    synth_terrain: null,
  };
}
