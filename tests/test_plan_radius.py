# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""Arcs of the tracé en plan below r_plan_min warn (INVARIANTS § 17.2, § 17.4)."""
from __future__ import annotations

import math
from copy import deepcopy

import numpy as np
from openpyxl import load_workbook

from road_designer.axe_parser import AlignmentParser, ArcSegment
from road_designer.config import REFT_CAT_1
from road_designer.road_design import RoadDesign, build_design

# Tangent warnings of the bundled samples with REFT_CAT_1, measured on main at bccb669
# (aarch64, box): one C6 straight-tangent warning.
WARNINGS_AT_BCCB669 = 1


def _write_axe(path, blocks):
    """Axe file from ('D', length) / ('C', signed R, length) blocks, start (0, 0) heading east."""
    pk, p, h = 1000.0, np.array([0.0, 0.0]), 0.0
    lines = [f"{pk:.3f} {p[0]:.4f} {p[1]:.4f}"]
    for k, b in enumerate(blocks, start=1):
        if b[0] == "D":
            p = p + b[1] * np.array([math.cos(h), math.sin(h)])
            pk += b[1]
            lines.append(f"D{k} GIS=0g {b[1]}")
        else:
            r, length = b[1], b[2]
            c = p + r * np.array([-math.sin(h), math.cos(h)])
            a = length / r
            v = p - c
            p = c + np.array([v[0] * math.cos(a) - v[1] * math.sin(a),
                              v[0] * math.sin(a) + v[1] * math.cos(a)])
            h += a
            pk += length
            lines += [f"C{k} XC= {c[0]:.4f}", f"YC= {c[1]:.4f}", f"R = {r} {length}"]
        lines.append(f"{pk:.3f} {p[0]:.4f} {p[1]:.4f}")
    path.write_text("\n".join(lines) + "\n")
    return path


def _write_terrain(path, axe):
    segs = AlignmentParser(axe).parse()
    xy = np.array([s.start for s in segs] + [segs[-1].end])
    lo, hi = xy.min(axis=0) - 100, xy.max(axis=0) + 100
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0], 20.0), np.arange(lo[1], hi[1], 20.0))
    z = 100 + 0.01 * gx + 3 * np.sin(gy / 80.0)
    rows = ["X,Y,Z"] + [f"{x:.3f},{y:.3f},{zz:.3f}"
                        for x, y, zz in zip(gx.ravel(), gy.ravel(), z.ravel())]
    path.write_text("\n".join(rows) + "\n")
    return path


def _design(tmp_path, blocks):
    axe = _write_axe(tmp_path / "axe.txt", blocks)
    return RoadDesign(_write_terrain(tmp_path / "tn.csv", axe), axe, deepcopy(REFT_CAT_1))


def _plan_warnings(design):
    return [w for w in design.tangent_warnings if w.startswith("Rayon en plan")]


def test_one_arc_below_and_one_above_gives_one_warning(tmp_path):
    d = _design(tmp_path, [("D", 300.0), ("C", 200.0, 150.0), ("D", 200.0),
                           ("C", -500.0, 150.0), ("D", 300.0)])
    assert _plan_warnings(d) == [
        "Rayon en plan R=200 m < Rmin 425 m (REFT CAT_1), PK 1+300 à 1+450"
    ]


def test_left_and_right_arcs_below_minimum_both_warn(tmp_path):
    d = _design(tmp_path, [("D", 300.0), ("C", 200.0, 150.0), ("D", 200.0),
                           ("C", -300.0, 150.0), ("D", 300.0)])
    assert _plan_warnings(d) == [
        "Rayon en plan R=200 m < Rmin 425 m (REFT CAT_1), PK 1+300 à 1+450",
        "Rayon en plan R=300 m < Rmin 425 m (REFT CAT_1), PK 1+650 à 1+800",
    ]


def test_samples_add_exactly_their_plan_radius_warnings(design):
    below = [s for s in design.segments
             if isinstance(s, ArcSegment) and abs(s.radius) < design.cfg.r_plan_min]
    assert below and len(_plan_warnings(design)) == len(below)
    # § 18.2: the samples have no K, and every arc lies between two straights.
    junctions = [w for w in design.tangent_warnings if w.startswith("Raccordement sans clothoïde")]
    near = [s for s in design.segments
            if isinstance(s, ArcSegment) and abs(s.radius) < design.cfg.r_non_deverse]
    assert len(junctions) == 2 * len(near)
    # § 18.3: the samples' short straights cannot fit every dévers change.
    devers = [w for w in design.tangent_warnings if w.startswith("Transition de dévers")]
    # § 19.2: stopping-sight shortfalls of the samples' ligne rouge.
    ssd = [w for w in design.tangent_warnings if w.startswith("Distance de visibilité")]
    assert len(design.tangent_warnings) == (WARNINGS_AT_BCCB669 + len(below) + len(junctions)
                                            + len(devers) + len(ssd))


def test_plan_radius_warning_reaches_the_xlsx(axe_path, terrain_path, tmp_path):
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "Test"
    out = build_design(cfg, axe_path, terrain_path, tmp_path)
    ws = load_workbook(out["xlsx"])["Avertissements REFT"]
    cells = [c.value for c in ws["A"] if c.value]
    assert "Rayon en plan R=30 m < Rmin 425 m (REFT CAT_1), PK 0+030 à 0+078" in cells
