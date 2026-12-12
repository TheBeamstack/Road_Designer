# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""IFC 4.3 file: project structure and horizontal alignment (INVARIANTS § 22.1, § 22.2)."""
from __future__ import annotations

import re
from copy import deepcopy
from math import atan2, floor
from pathlib import Path

import pytest

from road_designer.axe_parser import ArcSegment, ClothoidSegment
from road_designer.config import REFT_CAT_1, DesignConfig
from road_designer.ifc_export import to_ifc_bytes, write_ifc
from road_designer.road_design import RoadDesign
from road_designer.samples_api import generate_synthetic_terrain

CLOTHOIDE = Path(__file__).resolve().parent.parent / "samples" / "sample_axe_clothoide.txt"
PROJET = "Route d'accès — Tranche 1"
_LINE = re.compile(r"^#(\d+)=(\w+)\((.*)\);$")


def _split(args: str):
    """Top-level comma split of a STEP argument list, honouring '…' and (…)."""
    out, depth, quoted, cur = [], 0, False, ""
    for ch in args:
        if quoted:
            cur += ch
            if ch == "'":
                quoted = False  # '' re-enters at the next quote
            continue
        if ch == "'":
            quoted = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            out.append(cur)
            cur = ""
            continue
        cur += ch
    out.append(cur)
    return out


def _read(data: bytes):
    """{id: (ENTITY, [args])} of a STEP file's DATA section, and its header."""
    text = data.decode("ascii")
    head, body = text.split("DATA;\n", 1)
    insts = {}
    for line in body.splitlines():
        m = _LINE.match(line)
        if m:
            insts[int(m.group(1))] = (m.group(2), _split(m.group(3)))
    return head, insts


def _of(insts, entity):
    return [(n, a) for n, (e, a) in sorted(insts.items()) if e == entity]


def _num(arg: str) -> float:
    m = re.fullmatch(r"(?:IFCLENGTHMEASURE\()?([-0-9.E+]+)\)?", arg)
    return float(m.group(1))


def _ref(arg: str) -> int:
    return int(arg.lstrip("#"))


def _tuple(arg: str):
    return [x.strip() for x in arg.strip("()").split(",")]


@pytest.fixture(scope="module")
def clothoide(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("ifc_clothoide")
    terrain = generate_synthetic_terrain(CLOTHOIDE, tmp / "terrain.csv")
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.projet = PROJET
    cfg.ifc_crs = "Merchich / Nord Maroc"
    return RoadDesign(terrain, CLOTHOIDE, cfg)


@pytest.fixture(params=["samples", "clothoide"])
def built(request, design, clothoide):
    d = design if request.param == "samples" else clothoide
    return d, *_read(to_ifc_bytes(d))


def test_header_names_the_ifc4x3_add2_schema(built):
    _, head, _ = built
    assert head.startswith("ISO-10303-21;")
    assert "FILE_SCHEMA(('IFC4X3_ADD2'));" in head


def test_every_reference_resolves(built):
    _, _, insts = built
    for _, args in insts.values():
        text = re.sub(r"'(?:[^']|'')*'", "''", ",".join(args))
        for n in re.findall(r"#(\d+)", text):
            assert int(n) in insts


def test_written_x_and_y_stay_below_ten_thousand(built):
    _, _, insts = built
    points = _of(insts, "IFCCARTESIANPOINT")
    assert points
    for _, (coords,) in points:
        for v in [float(c) for c in _tuple(coords)][:2]:
            assert abs(v) < 1e4


def test_horizontal_segment_lengths_sum_to_the_alignment(built):
    d, _, insts = built
    segs = _of(insts, "IFCALIGNMENTHORIZONTALSEGMENT")
    assert len(segs) == len(d.segments) + 1
    lengths = [_num(a[6]) for _, a in segs]
    assert lengths[-1] == 0.0
    assert abs(sum(lengths) - (d.segments[-1].end_pk - d.pk0)) < 1e-3
    kinds = [a[8] for _, a in segs]
    expected = [".CLOTHOID." if isinstance(s, ClothoidSegment)
                else ".CIRCULARARC." if isinstance(s, ArcSegment) else ".LINE."
                for s in d.segments] + [".LINE."]
    assert kinds == expected


def test_segments_start_where_the_tracé_does(built):
    d, _, insts = built
    e0, n0 = _origin(d)
    segs = _of(insts, "IFCALIGNMENTHORIZONTALSEGMENT")
    for seg, (_, a) in zip(d.segments, segs):
        x, y = (float(c) for c in _tuple(insts[_ref(a[2])][1][0]))
        assert abs(x + e0 - seg.start[0]) < 1e-6 and abs(y + n0 - seg.start[1]) < 1e-6
        v = seg.direction_at_distance(0.0)
        assert abs(_num(a[3]) - atan2(v[1], v[0])) < 1e-9


def test_radii_are_signed_left_positive_and_zero_on_straights(built):
    d, _, insts = built
    segs = _of(insts, "IFCALIGNMENTHORIZONTALSEGMENT")
    for seg, (_, a) in zip(d.segments, segs):
        r0, r1 = _num(a[4]), _num(a[5])
        if isinstance(seg, ArcSegment):
            want = abs(seg.radius) * (1 if seg.sweep > 0 else -1)
            assert r0 == pytest.approx(want) and r1 == pytest.approx(want)
        elif isinstance(seg, ClothoidSegment):
            for r, k in ((r0, seg.k_start), (r1, seg.k_end)):
                assert r == (0.0 if k == 0 else pytest.approx(1 / k))
        else:
            assert r0 == r1 == 0.0


def test_footprint_composite_curve_follows_every_segment(built):
    d, _, insts = built
    curves = _of(insts, "IFCCURVESEGMENT")
    assert len(curves) == len(d.segments) + 1
    parents = {"IFCLINE": [], "IFCCIRCLE": [], "IFCCLOTHOID": []}
    for (_, a), seg in zip(curves, d.segments + [None]):
        entity, args = insts[_ref(a[4])]
        parents[entity].append(1)
        length = _num(a[3])
        if seg is None:
            assert entity == "IFCLINE" and length == 0.0 and a[0] == ".DISCONTINUOUS."
            continue
        span = seg.end_pk - seg.start_pk
        if isinstance(seg, ClothoidSegment):
            assert entity == "IFCCLOTHOID"
            a_const, s0 = _num(args[1]), _num(a[2])
            kappa = [s / (a_const * abs(a_const)) for s in (s0, s0 + length)]
            assert kappa == pytest.approx([seg.k_start, seg.k_end], abs=1e-12)
            assert length == pytest.approx(span)
        elif isinstance(seg, ArcSegment):
            assert entity == "IFCCIRCLE"
            assert _num(args[1]) == pytest.approx(abs(seg.radius))
            assert length == pytest.approx(span if seg.sweep > 0 else -span)
        else:
            assert entity == "IFCLINE" and length == pytest.approx(span)
    (composite,) = _of(insts, "IFCCOMPOSITECURVE")
    assert [_ref(r) for r in _tuple(composite[1][0])] == [n for n, _ in curves]
    rep = [a for _, a in _of(insts, "IFCSHAPEREPRESENTATION") if a[1] == "'FootPrint'"]
    assert rep and _tuple(rep[0][3]) == [f"#{composite[0]}"]


def _origin(d):
    _, x0, y0 = d.station_vertices[0]
    step = d.cfg.ifc_origin_round
    return floor(x0 / step) * step, floor(y0 / step) * step


def test_project_structure_and_map_conversion(built):
    d, _, insts = built
    (project,) = _of(insts, "IFCPROJECT")
    (site,) = _of(insts, "IFCSITE")
    (road,) = _of(insts, "IFCROAD")
    (alignment,) = _of(insts, "IFCALIGNMENT")
    assert site[1][2] == "'Site'" and road[1][2] == "'Route'" and alignment[1][2] == "'Axe'"
    aggregates = {_ref(a[4]): _tuple(a[5]) for _, a in _of(insts, "IFCRELAGGREGATES")}
    assert aggregates[project[0]] == [f"#{site[0]}", f"#{alignment[0]}"]
    assert aggregates[site[0]] == [f"#{road[0]}"]
    (refd,) = _of(insts, "IFCRELREFERENCEDINSPATIALSTRUCTURE")
    assert _tuple(refd[1][4]) == [f"#{alignment[0]}"] and refd[1][5] == f"#{road[0]}"

    units = insts[_ref(project[1][8])][1][0]
    named = {insts[_ref(r)][1][3] for r in _tuple(units)}
    assert named == {".METRE.", ".RADIAN."}

    (conv,) = _of(insts, "IFCMAPCONVERSION")
    e0, n0 = _origin(d)
    assert [_num(v) for v in conv[1][2:8]] == [e0, n0, 0.0, 1.0, 0.0, 1.0]
    assert insts[_ref(conv[1][1])][0] == "IFCPROJECTEDCRS"

    (horizontal,) = _of(insts, "IFCALIGNMENTHORIZONTAL")
    nests = {_ref(a[4]): _tuple(a[5]) for _, a in _of(insts, "IFCRELNESTS")
             if _ref(a[4]) == horizontal[0]}
    assert nests[horizontal[0]] == [
        f"#{n}" for n, (e, _) in sorted(insts.items()) if e == "IFCALIGNMENTSEGMENT"]

    (referent,) = _of(insts, "IFCREFERENT")
    assert referent[1][2] == "'PK0'" and referent[1][7] == ".STATION."
    (station,) = _of(insts, "IFCPROPERTYSINGLEVALUE")
    assert station[1][0] == "'Station'" and _num(station[1][2]) == d.pk0


def test_non_ascii_text_is_x2_encoded(clothoide):
    head, insts = _read(to_ifc_bytes(clothoide))
    (project,) = _of(insts, "IFCPROJECT")
    assert project[1][2] == r"'Route d''acc\X2\00E8\X0\s \X2\2014\X0\ Tranche 1'"
    (crs,) = _of(insts, "IFCPROJECTEDCRS")
    assert crs[1][0] == "'Merchich / Nord Maroc'"


def test_default_crs_name(design):
    _, insts = _read(to_ifc_bytes(design))
    (crs,) = _of(insts, "IFCPROJECTEDCRS")
    assert crs[1][0] == r"'Syst\X2\00E8\X0\me de coordonn\X2\00E9\X0\es du projet'"


def test_config_defaults_and_write_matches_bytes(design, tmp_path):
    cfg = DesignConfig()
    assert (cfg.ifc_filename, cfg.ifc_origin_round, cfg.ifc_crs) == \
        ("road_design.ifc", 1000.0, None)
    data = to_ifc_bytes(design)
    assert to_ifc_bytes(design) == data  # deterministic, GlobalIds included
    path = write_ifc(design, tmp_path / "x.ifc")
    assert path.read_bytes() == data
