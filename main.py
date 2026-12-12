# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
# SPDX-License-Identifier: LicenseRef-BCL-1.1
"""CLI entry point for Road Designer V 1.0.

For the Streamlit UI see app.py (added in Step 9). For now this script
generates a DXF + XLSX from terrain_database.csv + axe.txt with the default
REFT_CAT_1 config.

Usage
-----
    python main.py [--axe AXE.txt] [--terrain TERRAIN.csv] [--out OUTDIR]
                   [--category CAT_1|…|ARP_T100]   (any of the nine presets)
                   [--pl-jour N] [--classe-trafic TC1..TC6] [--classe-plateforme P1..P4]
"""
from __future__ import annotations

import argparse
from pathlib import Path

from road_designer.config import (
    PLATEFORME_CLASSES, PRESET_NAMES, TRAFFIC_CLASSES, DesignConfig, get_preset,
)
from road_designer.road_design import build_design
from road_designer.samples_api import sample_axe_path, sample_terrain_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Road Designer V 1.0 — CLI")
    parser.add_argument("--axe", default=None,
                        help="Path to the axe file "
                             "(default: samples/sample_axe.txt)")
    parser.add_argument("--terrain", default=None,
                        help="Path to the terrain CSV X,Y,Z "
                             "(default: samples/sample_terrain.csv)")
    parser.add_argument("--out", default="output",
                        help="Output directory")
    parser.add_argument("--category", default="CAT_1",
                        choices=PRESET_NAMES,
                        help="Design preset: REFT, ICTAAL or ARP (INVARIANTS § 20.1)")
    parser.add_argument("--company", required=True,
                        help="Company name (mandatory — appears as the "
                             "header on every PDF page)")
    parser.add_argument("--projet", default="",
                        help="Project name (cartouche)")
    parser.add_argument("--designer", default="",
                        help="Designer / engineer name (cartouche)")
    parser.add_argument("--pl-jour", type=float, default=None,
                        help="PL/j of the loaded direction at the opening year "
                             "(chaussée, INVARIANTS § 21.2)")
    parser.add_argument("--classe-trafic", default=None,
                        choices=list(TRAFFIC_CLASSES),
                        help="Imposed traffic class; overrides the one computed from --pl-jour")
    parser.add_argument("--classe-plateforme", default=None,
                        choices=list(PLATEFORME_CLASSES),
                        help="Plateforme class, required with --pl-jour or --classe-trafic")
    return parser


def config_from_args(args: argparse.Namespace) -> DesignConfig:
    cfg = get_preset(args.category)
    cfg.cartouche.company_name = args.company
    cfg.cartouche.projet = args.projet
    cfg.cartouche.designer = args.designer
    cfg.pl_jour = args.pl_jour
    cfg.classe_trafic = args.classe_trafic
    cfg.classe_plateforme = args.classe_plateforme
    return cfg


def main():
    args = build_parser().parse_args()

    args.axe = args.axe or str(sample_axe_path())
    args.terrain = args.terrain or str(sample_terrain_path())

    cfg = config_from_args(args)
    result = build_design(
        cfg,
        axe_path=Path(args.axe),
        terrain_path=Path(args.terrain),
        out_dir=Path(args.out),
    )
    print()
    print("=" * 60)
    print("Road Designer V 1.0 — build complete")
    print("=" * 60)
    print(f"  DXF      : {result['dxf']}")
    print(f"  XLSX     : {result['xlsx']}")
    print(f"  PDF plan : {result['pdf_plan']}")
    print(f"  PDF PT   : {result['pdf_pt']}")
    print(f"  IFC      : {result['ifc']}")
    if result["warnings"]:
        print(f"  REFT warnings: {len(result['warnings'])} (see XLSX sheet 2)")


if __name__ == "__main__":
    main()
