// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
// English names for the French stages build_design reports (docs/INVARIANTS.md §15, §16.1),
// keyed by the exact French string the backend sends.
import type { Lang } from "./lang";

export const STAGES_EN: Record<string, string> = {
  "tracé et ligne rouge": "Alignment and vertical profile (ligne rouge)",
  "profils en travers": "Cross-sections (profils en travers)",
  cubatures: "Earthworks (cubatures)",
  DXF: "DXF",
  XLSX: "XLSX",
  IFC: "IFC",
  "PDF plan": "Plan PDF",
  "PDF profils en travers": "Cross-sections PDF",
};

/** The stage in `lang`; a stage the table does not know is returned as received. */
export function stageText(lang: Lang, stage: string): string {
  if (lang === "fr" || !Object.prototype.hasOwnProperty.call(STAGES_EN, stage)) return stage;
  return STAGES_EN[stage];
}
