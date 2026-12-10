# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""LandXML 1.2 alignment import (INVARIANTS § 19.1)."""
from __future__ import annotations

import math
from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest
from scipy.special import fresnel

from road_designer.axe_parser import (AlignmentParser, ArcSegment,
                                      ClothoidSegment, LineSegment)
from road_designer.config import REFT_CAT_1
from road_designer.road_design import build_design
from road_designer.samples_api import generate_synthetic_terrain

NS = "http://www.landxml.org/schema/LandXML-1.2"
R1, LS, LC1, LL, R2, LC2 = 200.0, 60.0, 50.0, 50.0, 150.0, 40.0


def _ne(p):
    """LandXML 'northing easting' text of an (X, Y) point."""
    return f"{p[1]:.9f} {p[0]:.9f}"


def _el(tag, attrs="", **pts):
    kids = "".join(f"<{k}>{_ne(v)}</{k}>" for k, v in pts.items())
    return f"<{tag} {attrs}>{kids}</{tag}>"


def _doc(elements, align_attrs='name="Axe 1" staStart="1000"', extra=""):
    body = "".join(elements)
    return (f'<?xml version="1.0"?>\n<LandXML xmlns="{NS}" version="1.2">'
            f"<Surfaces><Surface name=\"TN\"><Definition/></Surface></Surfaces>"
            f"<Alignments><Alignment {align_attrs}><CoordGeom>{body}</CoordGeom>"
            f"<Profile><ProfAlign><PVI>0 99</PVI></ProfAlign></Profile>"
            f"</Alignment>{extra}</Alignments></LandXML>")


def _parse(tmp_path, text, name="axe.txt"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    parser = AlignmentParser(path)
    parser.parse()
    return parser


def _chain():
    """Line → Spiral INF→R1 (ccw) → Curve ccw R1 → Spiral R1→INF → Line → Curve cw R2."""
    p0, p1 = np.array([0.0, 0.0]), np.array([100.0, 0.0])
    # Spiral 1, exact: κ 0 → 1/R1 from p1, heading 0.
    a = math.sqrt(LS * R1)
    s, c = fresnel(LS / (a * math.sqrt(math.pi)))
    p2 = p1 + a * math.sqrt(math.pi) * np.array([c, s])
    th2 = LS / (2 * R1)
    centre1 = p2 + R1 * np.array([-math.sin(th2), math.cos(th2)])
    th3 = th2 + LC1 / R1
    p3 = centre1 + R1 * np.array([math.sin(th3), -math.cos(th3)])
    sp2 = ClothoidSegment(p3, p3, th3, 1 / R1, 0.0, a, 0.0, LS)
    p4 = sp2.computed_end
    th4 = th3 + LS / (2 * R1)
    u = np.array([math.cos(th4), math.sin(th4)])
    p5 = p4 + LL * u
    centre2 = p5 + R2 * np.array([u[1], -u[0]])
    v = p5 - centre2
    ang = -LC2 / R2
    p6 = centre2 + np.array([v[0] * math.cos(ang) - v[1] * math.sin(ang),
                             v[0] * math.sin(ang) + v[1] * math.cos(ang)])
    elements = [
        _el("Line", "", Start=p0, End=p1),
        _el("Spiral", f'length="{LS}" radiusStart="INF" radiusEnd="{R1}" rot="ccw"',
            Start=p1, PI=p1 + np.array([30.0, 0.0]), End=p2),
        _el("Curve", f'length="{LC1}" radius="{R1}" rot="ccw"',
            Start=p2, Center=centre1, End=p3),
        _el("Spiral", f'length="{LS}" radiusStart="{R1}" radiusEnd="INF" rot="ccw" '
                      f'spiType="clothoid"', Start=p3, End=p4),
        _el("Line", f'length="{LL}"', Start=p4, End=p5),
        _el("Curve", f'length="{LC2}" radius="{R2}" rot="cw"',
            Start=p5, Center=centre2, End=p6),
    ]
    return elements, [p0, p1, p2, p3, p4, p5, p6], th2


def test_landxml_chain_maps_to_segments(tmp_path):
    elements, pts, th2 = _chain()
    parser = _parse(tmp_path, "﻿\n  " + _doc(elements))
    segs = parser.segments
    assert [type(s) for s in segs] == [LineSegment, ClothoidSegment, ArcSegment,
                                      ClothoidSegment, LineSegment, ArcSegment]
    assert parser.warnings == []

    lengths = [100.0, LS, LC1, LS, LL, LC2]
    pks = 1000.0 + np.concatenate([[0.0], np.cumsum(lengths)])
    for seg, a, b in zip(segs, pks[:-1], pks[1:]):
        assert seg.start_pk == pytest.approx(a) and seg.end_pk == pytest.approx(b)
    # Points read as 'northing easting', stored as (X, Y).
    assert np.allclose([sp[1:] for sp in parser.station_points], pts)
    assert np.allclose([sp[0] for sp in parser.station_points], pks)

    sp1, arc1, sp2, arc2 = segs[1], segs[2], segs[3], segs[5]
    assert (sp1.k_start, sp1.k_end) == (0.0, pytest.approx(1 / R1))
    assert (sp2.k_start, sp2.k_end) == (pytest.approx(1 / R1), 0.0)
    assert sp1.theta0 == pytest.approx(0.0)
    assert sp2.theta0 == pytest.approx(th2 + LC1 / R1)
    assert sp1.A == pytest.approx(math.sqrt(LS * R1))
    assert np.allclose(sp1.computed_end, pts[2], atol=1e-6)
    assert arc1.radius == R1 and arc2.radius == -R2
    assert np.allclose(arc2.point_at_distance(LC2), pts[6], atol=1e-6)


def test_landxml_defaults_pk0_and_line_length(tmp_path):
    line = _el("Line", 'length="120"', Start=(10.0, 20.0), End=(130.0, 20.0))
    parser = _parse(tmp_path, _doc([line], align_attrs='name="A"'))
    assert parser.station_points[0] == (0.0, 10.0, 20.0)
    assert parser.segments[0].end_pk == 120.0


def test_landxml_start_gap_warns_with_pk(tmp_path):
    elements = [_el("Line", "", Start=(0.0, 0.0), End=(100.0, 0.0)),
                _el("Line", "", Start=(100.0, 0.5), End=(200.0, 0.5))]
    parser = _parse(tmp_path, _doc(elements))
    assert len(parser.warnings) == 1
    assert "PK 1+100" in parser.warnings[0] and "0.500 m" in parser.warnings[0]


def test_landxml_spiral_curvature_mismatch_warns_with_pk(tmp_path):
    elements, _, _ = _chain()
    # The first spiral now ends at 1/300 against the ccw curve's 1/200.
    elements[1] = elements[1].replace(f'radiusEnd="{R1}"', 'radiusEnd="300"')
    parser = _parse(tmp_path, _doc(elements))
    assert any("PK 1+100" in w and "1 %" in w for w in parser.warnings)


def test_landxml_several_alignments_warns(tmp_path):
    line = _el("Line", "", Start=(0.0, 0.0), End=(100.0, 0.0))
    second = ('<Alignment name="Variante"><CoordGeom>' + line +
              "</CoordGeom></Alignment>")
    parser = _parse(tmp_path, _doc([line], extra=second))
    assert len(parser.warnings) == 1
    assert "2" in parser.warnings[0] and "Axe 1" in parser.warnings[0]
    assert len(parser.segments) == 1


@pytest.mark.parametrize("text, element", [
    (f'<LandXML xmlns="{NS}"><Alignments/></LandXML>', "<Alignment>"),
    (_doc([]), "<CoordGeom>"),
    (_doc(['<IrregularLine length="5"/>']), "<IrregularLine>"),
    (_doc(['<Chain>1 2</Chain>']), "<Chain>"),
    (_doc([_el("Spiral", 'length="60" radiusStart="INF" radiusEnd="200" '
                         'rot="ccw" spiType="cubic"',
               Start=(0.0, 0.0), PI=(10.0, 0.0), End=(60.0, 3.0))]), "cubic"),
])
def test_landxml_unsupported_is_a_parse_error(tmp_path, text, element):
    with pytest.raises(ValueError, match=element):
        _parse(tmp_path, text)


SAMPLES = Path(__file__).resolve().parent.parent / "samples"
SAMPLE_TXT = SAMPLES / "sample_axe_clothoide.txt"
SAMPLE_XML = SAMPLES / "sample_axe_clothoide.xml"


def test_landxml_sample_is_the_clothoid_axe_file():
    txt, xml = AlignmentParser(SAMPLE_TXT), AlignmentParser(SAMPLE_XML)
    txt.parse()
    xml.parse()
    assert xml.warnings == []
    assert [type(s) for s in xml.segments] == [type(s) for s in txt.segments]
    assert np.allclose(xml.station_points, txt.station_points, rtol=0, atol=1e-3)
    assert np.allclose(xml.sample_points(5.0), txt.sample_points(5.0), rtol=0, atol=1e-3)


def test_build_design_runs_on_the_landxml_sample(tmp_path):
    terrain = generate_synthetic_terrain(SAMPLE_XML, tmp_path / "terrain.csv")
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "LandXML"
    out = build_design(cfg, SAMPLE_XML, terrain, tmp_path / "out")
    for kind in ("dxf", "xlsx", "pdf_plan", "pdf_pt"):
        assert Path(out[kind]).stat().st_size > 0
    assert not any(w.startswith("LandXML") for w in out["warnings"])
