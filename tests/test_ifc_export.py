# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""IFC 4.3 file: project structure, alignment, ligne rouge and chaussée (INVARIANTS § 22.1, § 22.2)."""
from __future__ import annotations

import re
from copy import deepcopy
from math import atan2, floor
from pathlib import Path

import numpy as np
import pytest

from road_designer.axe_parser import ArcSegment, ClothoidSegment, format_pk
from road_designer.chaussee import chaussee_label, pavement_structure
from road_designer.config import REFT_CAT_1, DesignConfig
from road_designer.design_logic import VerticalAlignment
from road_designer.ifc_export import ifc_vertical_warnings, to_ifc_bytes, write_ifc
from road_designer.road_design import RoadDesign
from road_designer.samples_api import generate_synthetic_terrain

CLOTHOIDE = Path(__file__).resolve().parent.parent / "samples" / "sample_axe_clothoide.txt"
PROJET = "Route d'accès — Tranche 1"
OVERLAP_FLOOR = 20000.0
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


@pytest.fixture(scope="module")
def overlap(axe_path, terrain_path):
    """The samples with a REFT floor so high that adjacent curves overlap."""
    cfg = deepcopy(REFT_CAT_1)
    cfg.r_summit = cfg.r_sag = OVERLAP_FLOOR
    return RoadDesign(terrain_path, axe_path, cfg)


@pytest.fixture(params=["samples", "clothoide", "overlap"])
def built(request, design, clothoide, overlap):
    d = {"samples": design, "clothoide": clothoide, "overlap": overlap}[request.param]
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
    (composite,) = _of(insts, "IFCCOMPOSITECURVE")
    members = {_ref(r) for r in _tuple(composite[1][0])}
    curves = [(n, a) for n, a in _of(insts, "IFCCURVESEGMENT") if n in members]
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
        f"#{n}" for n, (e, a) in sorted(insts.items()) if e == "IFCALIGNMENTSEGMENT"
        and insts[_ref(a[7])][0] == "IFCALIGNMENTHORIZONTALSEGMENT"]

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


# ── ligne rouge (§ 22.2) ───────────────────────────────────────────────────

def _cuts(va):
    """PKs where a curve starts inside an earlier one: get_z gives the earlier there."""
    return [cut for cut, _ in _cut_curves(va)]


def _cut_curves(va):
    """``(cut PK, index of the curve starting inside an earlier one)`` pairs."""
    cuts, reach = [], float("-inf")
    for j, c in enumerate(va.curves):
        if c["start"] < reach:
            cuts.append((min(reach, c["end"], va.pvi[-1, 0]), j))
        reach = max(reach, c["end"])
    return cuts


def _vertical_rows(insts):
    """[(segment params args, IfcCurveSegment args)] of the vertical layout, in order."""
    (vertical,) = _of(insts, "IFCALIGNMENTVERTICAL")
    (nest,) = [a for _, a in _of(insts, "IFCRELNESTS") if _ref(a[4]) == vertical[0]]
    params = [insts[_ref(insts[_ref(r)][1][7])] for r in _tuple(nest[5])]
    assert {e for e, _ in params} == {"IFCALIGNMENTVERTICALSEGMENT"}
    (gradient,) = _of(insts, "IFCGRADIENTCURVE")
    curves = [insts[_ref(r)] for r in _tuple(gradient[1][0])]
    assert len(curves) == len(params)
    return [(p, c) for (_, p), (_, c) in zip(params, curves)]


def test_vertical_segments_follow_get_z(built):
    d, _, insts = built
    va, pk0 = d.v_align, d.pk0
    cuts = _cuts(va)
    rows = _vertical_rows(insts)
    along = [_num(p[2]) for p, _ in rows]
    lengths = [_num(p[3]) for p, _ in rows]
    assert along[0] == 0.0 and lengths[-1] == 0.0
    assert along == pytest.approx([0.0] + list(np.cumsum(lengths[:-1])), abs=1e-6)
    assert along[-1] == pytest.approx(va.pvi[-1, 0] - pk0, abs=1e-6)
    radii = {round(c["L"] / (va.grades[c["pvi_idx"]] - c["g1"]), 6) for c in va.curves}
    for p, _ in rows:
        s, length, h0, g0, g1 = (_num(v) for v in p[2:7])
        pk = pk0 + s
        if not any(abs(pk - c) < 1e-6 for c in cuts):
            assert h0 == pytest.approx(va.get_z(pk), abs=1e-3)
        if p[8] == ".CONSTANTGRADIENT.":
            assert p[7] == "$" and g0 == g1
        else:
            assert p[8] == ".PARABOLICARC."
            radius = _num(p[7])
            assert round(radius, 6) in radii
            assert (g1 - g0) * radius == pytest.approx(length)
        if length > 0:
            t = length / 2
            z_mid = h0 + g0 * t + (g1 - g0) / (2 * length) * t * t
            assert z_mid == pytest.approx(va.get_z(pk + t), abs=1e-3)


def test_axis_is_a_gradient_curve_on_the_footprint(built):
    d, _, insts = built
    va, pk0 = d.v_align, d.pk0
    (composite,) = _of(insts, "IFCCOMPOSITECURVE")
    (gradient,) = _of(insts, "IFCGRADIENTCURVE")
    assert _ref(gradient[1][2]) == composite[0]
    (axis,) = [(n, a) for n, a in _of(insts, "IFCSHAPEREPRESENTATION")
               if a[1] == "'Axis'"]
    assert axis[1][2] == "'Curve3D'" and _tuple(axis[1][3]) == [f"#{gradient[0]}"]
    (alignment,) = _of(insts, "IFCALIGNMENT")
    shape = insts[_ref(alignment[1][6])]
    assert shape[0] == "IFCPRODUCTDEFINITIONSHAPE"
    assert f"#{axis[0]}" in _tuple(shape[1][2])
    rows = _vertical_rows(insts)
    for p, c in rows:
        s, length, h0, g0 = (_num(v) for v in p[2:6])
        place = insts[_ref(c[1])][1]
        loc = [float(v) for v in _tuple(insts[_ref(place[0])][1][0])]
        assert loc == pytest.approx([s, h0])
        dx, dy = (float(v) for v in _tuple(insts[_ref(place[1])][1][0]))
        assert dy / dx == pytest.approx(g0, abs=1e-12)
        assert _num(c[2]) == 0.0 and _num(c[3]) == pytest.approx(length)
        entity, parent = insts[_ref(c[4])]
        t = length / 2
        if p[8] == ".CONSTANTGRADIENT.":
            assert entity == "IFCLINE"
            z_mid = h0 + dy / dx * t
        else:
            assert entity == "IFCPOLYNOMIALCURVE"
            assert [float(v) for v in _tuple(parent[1])] == [0.0, 1.0]
            c0, c1, c2 = (float(v) for v in _tuple(parent[2]))
            assert c0 == 0.0 and c1 == pytest.approx(g0)
            z_mid = h0 + c1 * t + c2 * t * t
        if length > 0:
            assert z_mid == pytest.approx(va.get_z(pk0 + s + t), abs=1e-3)
    assert rows[-1][1][0] == ".DISCONTINUOUS."


def test_overlapping_curves_are_cut_and_warned(overlap):
    va = overlap.v_align
    cuts = _cuts(va)
    assert cuts, "the fixture's REFT floor must make two curves overlap"
    warned = [w for w in overlap.tangent_warnings
              if w.startswith("Ligne rouge IFC : raccordements chevauchants, PK ")]
    assert warned == [
        f"Ligne rouge IFC : raccordements chevauchants, PK {format_pk(c)}" for c in cuts]
    _, insts = _read(to_ifc_bytes(overlap))
    rows = [p for p, _ in _vertical_rows(insts)]
    started = 0
    for cut, j in _cut_curves(va):
        after = cut + 1e-6
        k = next((k for k, c in enumerate(va.curves)
                  if c["start"] <= after <= c["end"]), None)
        if k is None or k < j or cut >= va.pvi[-1, 0]:
            continue  # hidden inside an earlier curve, or cut at the last PVI
        lc = va.curves[k]
        (p,) = [p for p in rows if abs(_num(p[2]) + overlap.pk0 - cut) < 1e-6]
        started += 1
        x = cut - lc["start"]
        g2 = va.grades[lc["pvi_idx"]]
        y_pvc = va.pvi[lc["pvi_idx"], 1] - lc["g1"] * lc["L"] / 2
        assert _num(p[4]) == pytest.approx(
            y_pvc + lc["g1"] * x + (g2 - lc["g1"]) / (2 * lc["L"]) * x * x)
        assert _num(p[5]) == pytest.approx(lc["g1"] + (g2 - lc["g1"]) * x / lc["L"])
    assert started, "at least one later curve must start at its cut"


def test_no_overlap_no_warning(design):
    assert not _cuts(design.v_align)
    assert not [w for w in design.tangent_warnings if w.startswith("Ligne rouge IFC")]


def test_overlap_warning_on_a_hand_built_ligne_rouge():
    # Δg = ∓4 %: R_max = 0.95·100/0.04 = 2375 m is floored to 3000 m, L = 120 m.
    va = VerticalAlignment([(0, 100), (100, 102), (200, 100), (300, 102)],
                           min_summit=3000, min_sag=3000)
    spans = [x for c in va.curves for x in (c["start"], c["end"])]
    assert spans == pytest.approx([40, 160, 140, 260])
    assert ifc_vertical_warnings(va) == [
        "Ligne rouge IFC : raccordements chevauchants, PK 0+160"]


# ── chaussée (§ 22.2, § 18.3, § 21.3) ─────────────────────────────────────

def _course(insts):
    (course,) = _of(insts, "IFCCOURSE")
    return course


def test_course_is_a_pavement_contained_in_the_road(design):
    assert design.chaussee is None
    _, insts = _read(to_ifc_bytes(design))
    n, a = _course(insts)
    assert a[2] == r"'Chauss\X2\00E9\X0\e'" and a[3] == "$" and a[8] == ".PAVEMENT."
    (road,) = _of(insts, "IFCROAD")
    (rel,) = _of(insts, "IFCRELCONTAINEDINSPATIALSTRUCTURE")
    assert _tuple(rel[1][4]) == [f"#{n}"] and rel[1][5] == f"#{road[0]}"


def test_course_description_is_the_chaussee_label(design, monkeypatch):
    cfg = deepcopy(design.cfg)
    cfg.pl_jour, cfg.classe_plateforme = 300.0, "P2"
    monkeypatch.setattr(design, "chaussee", pavement_structure(cfg))
    assert chaussee_label(design.chaussee) == \
        "Chaussée TC4 / P2 : 6 EB + 12 GBB + 25 GNB (43 cm)"
    _, insts = _read(to_ifc_bytes(design))
    assert _course(insts)[1][3] == \
        r"'Chauss\X2\00E9\X0\e TC4 / P2 : 6 EB + 12 GBB + 25 GNB (43 cm)'"


def _face_set(insts):
    """(points (n, 3) as written, 1-based triangles) of the course's Body."""
    _, a = _course(insts)
    shape = insts[_ref(a[6])]
    (body,) = [insts[_ref(r)] for r in _tuple(shape[1][2])]
    assert body[1][1:3] == ["'Body'", "'Tessellation'"]
    (faces,) = [insts[_ref(r)] for r in _tuple(body[1][3])]
    assert faces[0] == "IFCTRIANGULATEDFACESET" and faces[1][2] == ".F."
    coords = insts[_ref(faces[1][0])]
    assert coords[0] == "IFCCARTESIANPOINTLIST3D"
    pts = np.array([[float(v) for v in g.split(",")]
                    for g in re.findall(r"\(([^()]*)\)", coords[1][0])])
    tris = [tuple(int(v) for v in g.split(","))
            for g in re.findall(r"\(([^()]*)\)", faces[1][3])]
    return pts, tris


def test_face_set_follows_the_projet_with_its_devers(design):
    from road_designer.cross_section import section_at_pk
    from road_designer.road_design import devers_at_pk

    _, insts = _read(to_ifc_bytes(design))
    pts, tris = _face_set(insts)
    pks = design.dense_pks
    n = len(pks)
    assert pts.shape == (3 * n, 3) and len(tris) == 4 * (n - 1)
    assert {i for t in tris for i in t} == set(range(1, 3 * n + 1))
    assert np.abs(pts[:, :2]).max() < 1e4
    e0, n0 = _origin(design)
    pts = pts + np.array([e0, n0, 0.0])
    for i, pk in enumerate(pks):
        x, y, _, _ = _tangent(design, float(pk))  # the segment geometry, as section_at_pk
        assert pts[3 * i + 1] == pytest.approx([x, y, design.v_align.get_z(pk)], abs=1e-3)
    for a, b, c in tris:  # counter-clockwise from above: the surface faces up
        u, v = pts[b - 1] - pts[a - 1], pts[c - 1] - pts[a - 1]
        assert u[0] * v[1] - u[1] * v[0] > 0
    crown = design.cfg.typical_section.crown_slope
    tilted = [i for i, pk in enumerate(pks)
              if abs(devers_at_pk(design, float(pk))[0] - crown) > 1e-3]
    assert tilted, "the samples must carry a curve with dévers"
    half = design.cfg.typical_section.chaussee_width / 2
    for i in tilted[::max(1, len(tilted) // 15)] + [0, n - 1]:
        sec = section_at_pk(design, float(pks[i]))
        (tl, zl), (tr, zr) = [(t, z) for t, z, label in sec.projet_break_points
                              if label == "bord chaussée"]
        assert (tl, tr) == pytest.approx((-half, half))
        left, axis, right = pts[3 * i:3 * i + 3]
        assert (left[2], right[2]) == pytest.approx((zl, zr), abs=1e-3)
        _, _, tx, ty = _tangent(design, float(pks[i]))
        for edge, side in ((left, 1.0), (right, -1.0)):
            off = edge[:2] - axis[:2]
            assert np.hypot(*off) == pytest.approx(half, abs=1e-6)
            assert side * (tx * off[1] - ty * off[0]) == pytest.approx(half, abs=1e-6)


def _tangent(design, pk):
    from road_designer.cross_section import _axis_point_and_tangent
    return _axis_point_and_tangent(design, pk)
