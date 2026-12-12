# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""IFC 4.3 export of the tracé, the ligne rouge and the chaussée (INVARIANTS § 22.1, § 22.2).

Plain ISO 10303-21 text written from Python: no IFC library is a dependency
(§ 22.1). Coordinates are relative to ``(E0, N0)``, the PK0 station rounded
down to ``cfg.ifc_origin_round``; the ``IfcMapConversion`` carries them back.
"""
from __future__ import annotations

import uuid
from math import atan2, floor, isfinite, sqrt
from pathlib import Path
from typing import List, Tuple, Union

import numpy as np

from .axe_parser import ArcSegment, ClothoidSegment

_GUID_CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
_CRS_DEFAULT = "Système de coordonnées du projet"


# ── STEP value encoding ────────────────────────────────────────────────────

def _str(text: str) -> str:
    """STEP string literal; non-ASCII as ``\\X2\\…\\X0\\`` UTF-16 code units."""
    out, run = [], []

    def flush():
        if run:
            hexa = "".join(f"{u:04X}" for ch in run
                           for u in _utf16_units(ch))
            out.append(f"\\X2\\{hexa}\\X0\\")
            run.clear()

    for ch in str(text):
        if 32 <= ord(ch) < 127:
            flush()
            out.append({"'": "''", "\\": "\\\\"}.get(ch, ch))
        else:
            run.append(ch)
    flush()
    return "'" + "".join(out) + "'"


def _utf16_units(ch: str) -> List[int]:
    data = ch.encode("utf-16-be")
    return [int.from_bytes(data[i:i + 2], "big") for i in range(0, len(data), 2)]


def _real(x: float) -> str:
    x = float(x)
    if not isfinite(x):
        raise ValueError(f"IFC: non-finite real {x}")
    if x == 0.0:
        return "0."
    s = repr(x)
    if "e" in s:
        mant, exp = s.split("e")
        if "." not in mant:
            mant += "."
        return f"{mant}E{exp}"
    return s if "." in s else s + "."


def _ref(n: int) -> str:
    return f"#{n}"


def _refs(ns) -> str:
    return "(" + ",".join(_ref(n) for n in ns) + ")"


def _reals(xs) -> str:
    return "(" + ",".join(_real(x) for x in xs) + ")"


def _guid(seed: str) -> str:
    """Deterministic 22-character IFC GlobalId from ``seed``."""
    n = uuid.uuid5(uuid.NAMESPACE_URL, "road-designer-ifc:" + seed).int
    chars = []
    for _ in range(22):
        chars.append(_GUID_CHARS[n % 64])
        n //= 64
    return "'" + "".join(reversed(chars)) + "'"


class _Step:
    """Numbered STEP instances, written in creation order."""

    def __init__(self, seed: str):
        self.lines: List[str] = []
        self.seed = seed

    def add(self, entity: str, *args: str) -> int:
        self.lines.append(f"{entity}({','.join(args)});")
        return len(self.lines)

    def guid(self, role: str) -> str:
        return _guid(f"{self.seed}|{role}")

    def text(self, file_name: str) -> str:
        head = [
            "ISO-10303-21;",
            "HEADER;",
            "FILE_DESCRIPTION(('ViewDefinition [Alignment-basedView]'),'2;1');",
            f"FILE_NAME({_str(file_name)},'',(''),(''),'Road Designer','Road Designer','');",
            "FILE_SCHEMA(('IFC4X3_ADD2'));",
            "ENDSEC;",
            "DATA;",
        ]
        body = [f"#{i}={line}" for i, line in enumerate(self.lines, start=1)]
        return "\n".join(head + body + ["ENDSEC;", "END-ISO-10303-21;", ""])


# ── geometry helpers ───────────────────────────────────────────────────────

def ifc_origin(design) -> Tuple[float, float]:
    """``(E0, N0)``: the PK0 station rounded down to ``ifc_origin_round`` m."""
    step = float(design.cfg.ifc_origin_round)
    _, x0, y0 = design.station_vertices[0]
    if step <= 0:
        return 0.0, 0.0
    return floor(x0 / step) * step, floor(y0 / step) * step


def _heading(seg, d: float) -> float:
    v = seg.direction_at_distance(d)
    return atan2(float(v[1]), float(v[0]))


def _radius(curvature: float) -> float:
    """IFC radius of a signed curvature: left positive, 0 for a straight."""
    return 0.0 if abs(curvature) < 1e-15 else 1.0 / curvature


def _curvatures(seg) -> Tuple[float, float]:
    """Signed curvature (left positive) at the start and end of ``seg``."""
    if isinstance(seg, ClothoidSegment):
        return seg.k_start, seg.k_end
    if isinstance(seg, ArcSegment):
        k = (1.0 if seg.sweep > 0 else -1.0) / abs(seg.radius)
        return k, k
    return 0.0, 0.0


def _kind(seg) -> str:
    if isinstance(seg, ClothoidSegment):
        return "CLOTHOID"
    if isinstance(seg, ArcSegment):
        return "CIRCULARARC"
    return "LINE"


# ── the file ───────────────────────────────────────────────────────────────

def _horizontal(st: _Step, design, origin, axis2d) -> Tuple[int, int]:
    """IfcAlignmentHorizontal and the FootPrint IfcCompositeCurve (§ 22.2)."""
    e0, n0 = origin
    segs = design.segments
    business, geometric = [], []
    pt0 = st.add("IFCCARTESIANPOINT", _reals((0.0, 0.0)))
    dir_x = st.add("IFCDIRECTION", _reals((1.0, 0.0)))
    unit_vec = st.add("IFCVECTOR", _ref(dir_x), _real(1.0))

    rows = []
    for seg in segs:
        k0, k1 = _curvatures(seg)
        rows.append((seg.start, _heading(seg, 0.0), k0, k1,
                     float(seg.end_pk - seg.start_pk), _kind(seg), seg))
    last = segs[-1]
    end = last.point_at_distance(last.length)
    rows.append((end, _heading(last, last.length), 0.0, 0.0, 0.0, "LINE", None))

    for i, (start, theta, k0, k1, length, kind, seg) in enumerate(rows):
        p = st.add("IFCCARTESIANPOINT",
                   _reals((float(start[0]) - e0, float(start[1]) - n0)))
        params = st.add(
            "IFCALIGNMENTHORIZONTALSEGMENT", "$", "$", _ref(p), _real(theta),
            _real(_radius(k0)), _real(_radius(k1)), _real(length), "$", f".{kind}.")
        business.append(st.add(
            "IFCALIGNMENTSEGMENT", st.guid(f"hseg{i}"), "$", "$", "$", "$", "$", "$",
            _ref(params)))

        d = st.add("IFCDIRECTION", _reals((np.cos(theta), np.sin(theta))))
        place = st.add("IFCAXIS2PLACEMENT2D", _ref(p), _ref(d))
        start_at, seg_len = 0.0, length
        if kind == "CIRCULARARC":
            parent = st.add("IFCCIRCLE", _ref(axis2d), _real(1.0 / abs(k0)))
            if k0 < 0:  # clockwise: the circle is run backwards
                seg_len = -length
        elif kind == "CLOTHOID" and k1 != k0:
            # κ(s) = s / (A·|A|) on IfcClothoid; ours is κ0 + (κ1 − κ0)·t / L.
            slope = (k1 - k0) / length
            a_const = (1.0 if slope > 0 else -1.0) / sqrt(abs(slope))
            start_at = k0 / slope
            parent = st.add("IFCCLOTHOID", _ref(axis2d), _real(a_const))
        else:
            parent = st.add("IFCLINE", _ref(pt0), _ref(unit_vec))
        if i == len(rows) - 1:
            transition = "DISCONTINUOUS"
        elif abs(k1 - rows[i + 1][2]) < 1e-9:
            transition = "CONTSAMEGRADIENTSAMECURVATURE"
        else:
            transition = "CONTSAMEGRADIENT"
        geometric.append(st.add(
            "IFCCURVESEGMENT", f".{transition}.", _ref(place),
            f"IFCLENGTHMEASURE({_real(start_at)})",
            f"IFCLENGTHMEASURE({_real(seg_len)})", _ref(parent)))

    horizontal = st.add("IFCALIGNMENTHORIZONTAL", st.guid("horizontal"), "$",
                        "$", "$", "$", "$", "$")
    st.add("IFCRELNESTS", st.guid("nests-horizontal-segments"), "$", "$", "$",
           _ref(horizontal), _refs(business))
    composite = st.add("IFCCOMPOSITECURVE", _refs(geometric), ".F.")
    return horizontal, composite


def _vertical_pieces(v_align) -> List[list]:
    """The ligne rouge cut where ``get_z`` changes formula: ``[pk_a, pk_b, key]``.

    ``key`` is ``("curve", j)`` or ``("tangent", i)``; ``get_z`` takes the first
    curve containing a PK, so where curves overlap the earlier runs to its end.
    """
    pvi = v_align.pvi
    lo, hi = float(pvi[0, 0]), float(pvi[-1, 0])
    cuts = {float(p) for p in pvi[:, 0]}
    for c in v_align.curves:
        cuts.update(min(max(float(c[k]), lo), hi) for k in ("start", "end"))
    cuts = sorted(cuts)
    pieces: List[list] = []
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-9:
            continue
        mid = 0.5 * (a + b)
        key = next((("curve", j) for j, c in enumerate(v_align.curves)
                    if c["start"] <= mid <= c["end"]), None)
        if key is None:
            i = int(np.searchsorted(pvi[:, 0], mid)) - 1
            key = ("tangent", min(max(i, 0), len(pvi) - 2))
        if pieces and pieces[-1][2] == key:
            pieces[-1][1] = b
        else:
            pieces.append([a, b, key])
    return pieces


def _piece_profile(v_align, key):
    """``(z(pk), g(pk), radius)`` of one piece, as ``get_z`` evaluates it."""
    kind, n = key
    if kind == "tangent":
        pk_i, z_i = v_align.pvi[n]
        g = v_align.grades[n]
        return (lambda pk: z_i + g * (pk - pk_i)), (lambda pk: g), None
    c = v_align.curves[n]
    g1, g2, length = c["g1"], v_align.grades[c["pvi_idx"]], c["L"]
    y_pvc = v_align.pvi[c["pvi_idx"], 1] - g1 * length / 2.0

    def z(pk):
        x = pk - c["start"]
        return y_pvc + g1 * x + (g2 - g1) / (2 * length) * x * x

    def g(pk):
        return g1 + (g2 - g1) * (pk - c["start"]) / length

    return z, g, length / (g2 - g1)


def ifc_vertical_warnings(v_align) -> List[str]:
    """One warning per curve that starts inside an earlier one (§ 22.2)."""
    from .axe_parser import format_pk

    warnings, reach = [], float("-inf")
    hi = float(v_align.pvi[-1, 0])
    for c in v_align.curves:
        if c["start"] < reach:
            cut = min(reach, c["end"], hi)
            warnings.append(
                f"Ligne rouge IFC : raccordements chevauchants, PK {format_pk(cut)}")
        reach = max(reach, c["end"])
    return warnings


def _vertical(st: _Step, design, axis2d) -> Tuple[int, List[int]]:
    """IfcAlignmentVertical and the IfcCurveSegments of the gradient curve (§ 22.2)."""
    va, pk0 = design.v_align, design.pk0
    rows = []
    for a, b, key in _vertical_pieces(va):
        z, g, radius = _piece_profile(va, key)
        rows.append((a, b - a, z(a), g(a), g(b), z(b), radius))
    end = float(va.pvi[-1, 0])
    g_end = rows[-1][4] if rows else 0.0
    end_z = va.get_z(end)
    rows.append((end, 0.0, end_z, g_end, g_end, end_z, None))

    origin = st.add("IFCCARTESIANPOINT", _reals((0.0, 0.0)))
    unit_vec = st.add("IFCVECTOR", _ref(st.add("IFCDIRECTION", _reals((1.0, 0.0)))),
                      _real(1.0))
    business, geometric = [], []
    for i, (pk, length, h0, g0, g1, h1, radius) in enumerate(rows):
        kind = "CONSTANTGRADIENT" if radius is None else "PARABOLICARC"
        params = st.add(
            "IFCALIGNMENTVERTICALSEGMENT", "$", "$", _real(pk - pk0), _real(length),
            _real(h0), _real(g0), _real(g1),
            "$" if radius is None else _real(radius), f".{kind}.")
        business.append(st.add(
            "IFCALIGNMENTSEGMENT", st.guid(f"vseg{i}"), "$", "$", "$", "$", "$", "$",
            _ref(params)))

        # Distance along / height plane; parameters run in horizontal distance.
        p = st.add("IFCCARTESIANPOINT", _reals((pk - pk0, h0)))
        norm = sqrt(1.0 + g0 * g0)
        place = st.add("IFCAXIS2PLACEMENT2D", _ref(p),
                       _ref(st.add("IFCDIRECTION", _reals((1.0 / norm, g0 / norm)))))
        if radius is None:
            parent = st.add("IFCLINE", _ref(origin), _ref(unit_vec))
        else:
            parent = st.add("IFCPOLYNOMIALCURVE", _ref(axis2d), _reals((0.0, 1.0)),
                            _reals((0.0, g0, 1.0 / (2.0 * radius))), "$")
        if i == len(rows) - 1:
            transition = "DISCONTINUOUS"
        else:
            nxt = rows[i + 1]
            if abs(h1 - nxt[2]) > 1e-6:
                transition = "DISCONTINUOUS"
            elif abs(g1 - nxt[3]) > 1e-9:
                transition = "CONTINUOUS"
            elif radius == nxt[6]:
                transition = "CONTSAMEGRADIENTSAMECURVATURE"
            else:
                transition = "CONTSAMEGRADIENT"
        geometric.append(st.add(
            "IFCCURVESEGMENT", f".{transition}.", _ref(place),
            f"IFCLENGTHMEASURE({_real(0.0)})", f"IFCLENGTHMEASURE({_real(length)})",
            _ref(parent)))

    vertical = st.add("IFCALIGNMENTVERTICAL", st.guid("vertical"), "$", "$", "$",
                      "$", "$", "$")
    st.add("IFCRELNESTS", st.guid("nests-vertical-segments"), "$", "$", "$",
           _ref(vertical), _refs(business))
    return vertical, geometric


def chaussee_surface(design) -> Tuple[np.ndarray, List[Tuple[int, int, int]]]:
    """Bord gauche, axe, bord droit of the projet at every dense PK (§ 22.2, § 18.3).

    Returns absolute ``(x, y, z)`` points, 3 per PK, and 1-based triangles,
    4 between two PKs, counter-clockwise seen from above.
    """
    from .cross_section import _axis_point_and_tangent, build_projet_polyline
    from .geometry_engine import compute_normal
    from .road_design import devers_at_pk

    ts = design.cfg.typical_section
    points = []
    for pk, z_axis in zip(design.dense_pks, design.dense_proj_z):
        x, y, dx, dy = _axis_point_and_tangent(design, float(pk))
        nx, ny = -compute_normal(dx, dy)  # t < 0 is left, as in section_at_pk
        edges = [(t, z) for t, z, label in
                 build_projet_polyline(ts, float(z_axis), devers_at_pk(design, float(pk)))
                 if label == "bord chaussée"]
        (t_l, z_l), (t_r, z_r) = edges
        points += [(x + nx * t_l, y + ny * t_l, z_l), (x, y, float(z_axis)),
                   (x + nx * t_r, y + ny * t_r, z_r)]
    triangles = []
    for i in range(len(design.dense_pks) - 1):
        l0, a0, r0 = 3 * i + 1, 3 * i + 2, 3 * i + 3
        l1, a1, r1 = l0 + 3, a0 + 3, r0 + 3
        triangles += [(l0, a0, a1), (l0, a1, l1), (a0, r0, r1), (a0, r1, a1)]
    return np.array(points, dtype=float), triangles


def _course(st: _Step, design, origin, body_ctx, road_place, wcs) -> int:
    """IfcCourse ``Chaussée`` whose Body is an open IfcTriangulatedFaceSet (§ 22.2)."""
    from .chaussee import chaussee_label

    points, triangles = chaussee_surface(design)
    local = points - np.array([origin[0], origin[1], 0.0])
    coords = st.add("IFCCARTESIANPOINTLIST3D",
                    "(" + ",".join(_reals(p) for p in local) + ")", "$")
    faces = st.add("IFCTRIANGULATEDFACESET", _ref(coords), "$", ".F.",
                   "(" + ",".join("(" + ",".join(str(n) for n in t) + ")"
                                  for t in triangles) + ")", "$")
    body = st.add("IFCSHAPEREPRESENTATION", _ref(body_ctx), "'Body'",
                  "'Tessellation'", _refs((faces,)))
    shape = st.add("IFCPRODUCTDEFINITIONSHAPE", "$", "$", _refs((body,)))
    place = st.add("IFCLOCALPLACEMENT", _ref(road_place), _ref(wcs))
    description = (_str(chaussee_label(design.chaussee))
                   if getattr(design, "chaussee", None) is not None else "$")
    return st.add("IFCCOURSE", st.guid("course-chaussee"), "$",
                  _str("Chaussée"), description, "$", _ref(place), _ref(shape), "$",
                  ".PAVEMENT.")


def _build(design) -> _Step:
    cfg = design.cfg
    projet = cfg.cartouche.projet
    st = _Step(seed=f"{projet}|{design.pk0!r}")
    origin = ifc_origin(design)

    origin3d = st.add("IFCCARTESIANPOINT", _reals((0.0, 0.0, 0.0)))
    wcs = st.add("IFCAXIS2PLACEMENT3D", _ref(origin3d), "$", "$")
    axis2d = st.add("IFCAXIS2PLACEMENT2D",
                    _ref(st.add("IFCCARTESIANPOINT", _reals((0.0, 0.0)))), "$")
    context = st.add("IFCGEOMETRICREPRESENTATIONCONTEXT", "$", "'Model'", "3",
                     _real(1e-5), _ref(wcs), "$")
    footprint_ctx = st.add("IFCGEOMETRICREPRESENTATIONSUBCONTEXT", "'FootPrint'",
                           "'Model'", "*", "*", "*", "*", _ref(context), "$",
                           ".MODEL_VIEW.", "$")
    axis_ctx = st.add("IFCGEOMETRICREPRESENTATIONSUBCONTEXT", "'Axis'", "'Model'",
                      "*", "*", "*", "*", _ref(context), "$", ".MODEL_VIEW.", "$")
    body_ctx = st.add("IFCGEOMETRICREPRESENTATIONSUBCONTEXT", "'Body'", "'Model'",
                      "*", "*", "*", "*", _ref(context), "$", ".MODEL_VIEW.", "$")
    metre = st.add("IFCSIUNIT", "*", ".LENGTHUNIT.", "$", ".METRE.")
    radian = st.add("IFCSIUNIT", "*", ".PLANEANGLEUNIT.", "$", ".RADIAN.")
    units = st.add("IFCUNITASSIGNMENT", _refs((metre, radian)))
    project = st.add("IFCPROJECT", st.guid("project"), "$", _str(projet), "$", "$",
                     "$", "$", _refs((context,)), _ref(units))

    crs = st.add("IFCPROJECTEDCRS", _str(cfg.ifc_crs or _CRS_DEFAULT), "$", "$",
                 "$", "$", "$", _ref(metre))
    st.add("IFCMAPCONVERSION", _ref(context), _ref(crs), _real(origin[0]),
           _real(origin[1]), _real(0.0), _real(1.0), _real(0.0), _real(1.0),
           "$", "$")

    site_place = st.add("IFCLOCALPLACEMENT", "$", _ref(wcs))
    site = st.add("IFCSITE", st.guid("site"), "$", "'Site'", "$", "$",
                  _ref(site_place), "$", "$", ".ELEMENT.", "$", "$", "$", "$", "$")
    road_place = st.add("IFCLOCALPLACEMENT", _ref(site_place), _ref(wcs))
    road = st.add("IFCROAD", st.guid("road"), "$", "'Route'", "$", "$",
                  _ref(road_place), "$", "$", ".ELEMENT.", "$")

    horizontal, composite = _horizontal(st, design, origin, axis2d)
    vertical, gradient_segments = _vertical(st, design, axis2d)
    gradient = st.add("IFCGRADIENTCURVE", _refs(gradient_segments), ".F.",
                      _ref(composite), "$")
    axis = st.add("IFCSHAPEREPRESENTATION", _ref(axis_ctx), "'Axis'", "'Curve3D'",
                  _refs((gradient,)))
    footprint = st.add("IFCSHAPEREPRESENTATION", _ref(footprint_ctx),
                       "'FootPrint'", "'Curve2D'", _refs((composite,)))
    shape = st.add("IFCPRODUCTDEFINITIONSHAPE", "$", "$", _refs((axis, footprint)))
    align_place = st.add("IFCLOCALPLACEMENT", "$", _ref(wcs))
    alignment = st.add("IFCALIGNMENT", st.guid("alignment"), "$", "'Axe'", "$", "$",
                       _ref(align_place), _ref(shape), "$")
    st.add("IFCRELNESTS", st.guid("nests-layouts"), "$", "$", "$", _ref(alignment),
           _refs((horizontal, vertical)))

    # PK0 referent: its station in Pset_Stationing (§ 22.2).
    _, x0, y0 = design.station_vertices[0]
    ref_pt = st.add("IFCCARTESIANPOINT",
                    _reals((x0 - origin[0], y0 - origin[1], 0.0)))
    ref_place = st.add("IFCLOCALPLACEMENT", _ref(align_place),
                       _ref(st.add("IFCAXIS2PLACEMENT3D", _ref(ref_pt), "$", "$")))
    referent = st.add("IFCREFERENT", st.guid("referent-pk0"), "$", "'PK0'", "$",
                      "$", _ref(ref_place), "$", ".STATION.")
    station = st.add("IFCPROPERTYSINGLEVALUE", "'Station'", "$",
                     f"IFCLENGTHMEASURE({_real(design.pk0)})", "$")
    pset = st.add("IFCPROPERTYSET", st.guid("pset-stationing"), "$",
                  "'Pset_Stationing'", "$", _refs((station,)))
    st.add("IFCRELDEFINESBYPROPERTIES", st.guid("defines-stationing"), "$", "$",
           "$", _refs((referent,)), _ref(pset))
    st.add("IFCRELNESTS", st.guid("nests-referents"), "$", "$", "$",
           _ref(alignment), _refs((referent,)))

    st.add("IFCRELAGGREGATES", st.guid("aggregates-project"), "$", "$", "$",
           _ref(project), _refs((site, alignment)))
    st.add("IFCRELAGGREGATES", st.guid("aggregates-site"), "$", "$", "$",
           _ref(site), _refs((road,)))
    st.add("IFCRELREFERENCEDINSPATIALSTRUCTURE", st.guid("references-road"), "$",
           "$", "$", _refs((alignment,)), _ref(road))

    course = _course(st, design, origin, body_ctx, road_place, wcs)
    st.add("IFCRELCONTAINEDINSPATIALSTRUCTURE", st.guid("contains-road"), "$", "$",
           "$", _refs((course,)), _ref(road))
    return st


def to_ifc_bytes(design) -> bytes:
    """The IFC file as bytes (ASCII: non-ASCII text is ``\\X2\\``-encoded)."""
    return _build(design).text(design.cfg.ifc_filename).encode("ascii")


def write_ifc(design, path: Union[str, Path]) -> Path:
    path = Path(path)
    path.write_bytes(to_ifc_bytes(design))
    return path
