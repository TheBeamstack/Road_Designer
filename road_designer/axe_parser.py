"""Parser for the Moroccan-style axe file (segments droits D + courbes C).

File grammar
------------
First line:   PK0   X0   Y0
Then repeating blocks:
  - Straight (segment droit):
        D{n}    GIS = ...   length
        PK   X   Y                          ← end-of-segment station

  - Arc (courbe circulaire):
        C{n}    XC = xc
                YC = yc
                R = radius   length         ← signed radius (+/- = direction)
        PK   X   Y                          ← end-of-arc station

  - Clothoïde (INVARIANTS § 18.1):
        K{n}    A = a       length
        PK   X   Y                          ← end-of-clothoïde station

Radii are signed in the input: positive = curve turning left, negative = right.

A file whose first non-blank character is ``<`` is read as a LandXML 1.2
alignment instead (INVARIANTS § 19.1).
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from math import atan2, cos, pi, sin, sqrt
from pathlib import Path
from typing import List, Optional, Tuple, Union

import numpy as np

# Gauss-Legendre nodes/weights on [0, 1]: exact to ~1e-12 m for the smooth
# clothoïde integrand over any realistic length.
_GL_X, _GL_W = np.polynomial.legendre.leggauss(32)
_GL_X = (_GL_X + 1.0) / 2.0
_GL_W = _GL_W / 2.0


class LineSegment:
    """Straight segment between two stations."""

    def __init__(self, start, end, start_pk, end_pk):
        self.start = np.array(start, dtype=float)
        self.end = np.array(end, dtype=float)
        self.start_pk = float(start_pk)
        self.end_pk = float(end_pk)
        self.length = float(np.hypot(*(self.end - self.start)))
        if self.length == 0:
            raise ValueError(
                f"Zero-length straight at PK {self.start_pk}"
            )
        self.direction = (self.end - self.start) / self.length

    def point_at_distance(self, d):
        return self.start + self.direction * d

    def direction_at_distance(self, d):
        return self.direction

    def normal_at_distance(self, d):
        return np.array([-self.direction[1], self.direction[0]])


class ArcSegment:
    """Circular arc segment."""

    def __init__(self, start, end, center, radius, start_pk, end_pk, length):
        self.start = np.array(start, dtype=float)
        self.end = np.array(end, dtype=float)
        self.center = np.array(center, dtype=float)
        self.radius = float(radius)
        self.start_pk = float(start_pk)
        self.end_pk = float(end_pk)
        self.length = float(length)

        v_start = self.start - self.center
        v_end = self.end - self.center
        cross = v_start[0] * v_end[1] - v_start[1] * v_end[0]
        dot = v_start[0] * v_end[0] + v_start[1] * v_end[1]
        self.sweep = atan2(cross, dot)

        computed_length = abs(self.sweep) * abs(self.radius)
        if abs(computed_length - self.length) > 0.1:
            print(
                f"Warning: arc length mismatch at PK {self.start_pk}: "
                f"computed={computed_length:.3f}, given={self.length:.3f}"
            )

        self.start_angle = atan2(v_start[1], v_start[0])
        self.end_angle = self.start_angle + self.sweep

    def point_at_distance(self, d):
        frac = d / self.length
        angle = self.start_angle + frac * self.sweep
        return self.center + abs(self.radius) * np.array([cos(angle), sin(angle)])

    def direction_at_distance(self, d):
        frac = d / self.length
        angle = self.start_angle + frac * self.sweep
        if self.sweep > 0:
            return np.array([-sin(angle), cos(angle)])
        return np.array([sin(angle), -cos(angle)])

    def normal_at_distance(self, d):
        dir_vec = self.direction_at_distance(d)
        return np.array([-dir_vec[1], dir_vec[0]])


def format_pk(pk: float) -> str:
    """PK in the k+mmm form, rounded to the metre: 1200.4 → '1+200'."""
    m = int(round(pk))
    return f"{m // 1000}+{m % 1000:03d}"


def _end_curvature(seg) -> float:
    """Signed curvature (left positive) of a D (0) or C (1/R) segment."""
    return 1.0 / seg.radius if isinstance(seg, ArcSegment) else 0.0


class ClothoidSegment:
    """Clothoïde whose curvature runs linearly in PK from ``k_start`` to ``k_end``.

    It starts at ``start`` with heading ``theta0`` (tangent to the previous
    element); positions are integrated numerically. ``end`` is the given
    station, ``computed_end`` the integrated one.
    """

    def __init__(self, start, end, theta0, k_start, k_end, a_param,
                 start_pk, end_pk):
        self.start = np.array(start, dtype=float)
        self.end = np.array(end, dtype=float)
        self.theta0 = float(theta0)
        self.k_start = float(k_start)
        self.k_end = float(k_end)
        self.A = float(a_param)
        self.start_pk = float(start_pk)
        self.end_pk = float(end_pk)
        self.length = self.end_pk - self.start_pk
        if self.length <= 0:
            raise ValueError(f"Non-positive clothoïde length at PK {self.start_pk}")
        self.computed_end = self.point_at_distance(self.length)

    def _theta(self, s):
        return (self.theta0 + self.k_start * s
                + (self.k_end - self.k_start) * s * s / (2.0 * self.length))

    def point_at_distance(self, d):
        s = d * _GL_X
        th = self._theta(s)
        return self.start + d * np.array([np.dot(_GL_W, np.cos(th)),
                                          np.dot(_GL_W, np.sin(th))])

    def direction_at_distance(self, d):
        th = self._theta(d)
        return np.array([cos(th), sin(th)])

    def normal_at_distance(self, d):
        dir_vec = self.direction_at_distance(d)
        return np.array([-dir_vec[1], dir_vec[0]])


def _local(tag: str) -> str:
    """Tag without its XML namespace."""
    return tag.rsplit("}", 1)[-1]


def _point(el, child: str) -> np.ndarray:
    """``(X, Y)`` of a LandXML ``northing easting`` child point (§ 19.1)."""
    node = next((c for c in el if _local(c.tag) == child), None)
    parts = (node.text or "").split() if node is not None else []
    if len(parts) < 2:
        raise ValueError(f"LandXML: <{_local(el.tag)}> has no <{child}> "
                         f"'northing easting'")
    return np.array([float(parts[1]), float(parts[0])])


def _inv_radius(value: Optional[str]) -> float:
    if value is None or value.strip().upper() == "INF":
        return 0.0
    return 1.0 / float(value)


def _rot_sign(el, tag: str, pk: float) -> float:
    rot = el.get("rot")
    if rot not in ("ccw", "cw"):
        raise ValueError(f"LandXML: <{tag}> at PK {format_pk(pk)} needs "
                         f"rot=\"ccw\" or \"cw\"")
    return 1.0 if rot == "ccw" else -1.0


def _spiral_a(el, length: float, k0: float, k1: float) -> float:
    if el.get("constant"):
        return float(el.get("constant"))
    dk = abs(k1 - k0)
    return sqrt(length / dk) if dk > 0 else float("inf")


def _curvature_at(seg, end: bool) -> float:
    """Signed curvature of a segment at its end (``end``) or start."""
    if isinstance(seg, ClothoidSegment):
        return seg.k_end if end else seg.k_start
    return _end_curvature(seg)


# ─────────────────────────────────────────────────────────────────────────────

class AlignmentParser:
    """Parse a Moroccan-style axe file into a list of segments + stations."""

    def __init__(self, filename: Union[str, Path]):
        self.filename = Path(filename)
        self.segments: List = []
        self.station_points: List[Tuple[float, float, float]] = []
        # French warnings (clothoïde checks, § 18.1); RoadDesign adds them to
        # tangent_warnings.
        self.warnings: List[str] = []

    # ------------------------------------------------------------------ API

    def parse(self):
        with open(self.filename, "r", encoding="utf-8-sig") as f:
            text = f.read()
        if text.lstrip().startswith("<"):
            self._parse_landxml(text)
            return self.segments
        numbered = [(n, ln) for n, ln in enumerate(text.splitlines(), start=1)
                    if ln.strip() != ""]
        linenos = [n for n, _ in numbered]
        lines = [ln for _, ln in numbered]

        if not lines:
            raise ValueError(f"Axe file is empty: {self.filename}")

        first = lines[0].split()
        if len(first) != 3:
            raise ValueError(
                f"First line must be 'PK X Y' but got: {lines[0]!r}"
            )
        start_pk, start_x, start_y = (float(v) for v in first)
        self.station_points.append((start_pk, start_x, start_y))

        idx = 1
        current_pk = start_pk
        current_point = (start_x, start_y)

        while idx < len(lines):
            line = lines[idx].strip()

            # ── Straight ──────────────────────────────────────────
            if line[0].upper() == "D":
                idx += 1
                next_line = lines[idx].strip()
                parts = next_line.split()
                if len(parts) != 3:
                    raise ValueError(
                        f"Expected PK X Y after D line, got: {next_line!r}"
                    )
                end_pk, end_x, end_y = (float(v) for v in parts)
                seg = LineSegment(current_point, (end_x, end_y),
                                  current_pk, end_pk)
                self.segments.append(seg)
                current_pk, current_point = end_pk, (end_x, end_y)
                self.station_points.append((end_pk, end_x, end_y))
                idx += 1
                continue

            # ── Arc ──────────────────────────────────────────────
            if line[0].upper() == "C":
                params: dict = {}
                for i in range(3):
                    if i > 0:
                        idx += 1
                    if idx >= len(lines):
                        raise ValueError(
                            "Unexpected EOF inside curve parameters"
                        )
                    pl = lines[idx].strip()
                    if "XC" in pl:
                        m = re.search(r"XC\s*=\s*([0-9.\-]+)", pl)
                        if m: params["XC"] = float(m.group(1))
                    elif "YC" in pl:
                        m = re.search(r"YC\s*=\s*([0-9.\-]+)", pl)
                        if m: params["YC"] = float(m.group(1))
                    elif "R" in pl:
                        m = re.search(r"R\s*=\s*([0-9.\-]+)", pl)
                        if m: params["R"] = float(m.group(1))
                    else:
                        raise ValueError(
                            f"Unexpected curve parameter line: {pl!r}"
                        )

                idx += 1
                if idx >= len(lines):
                    raise ValueError("Unexpected EOF after curve parameters")
                next_line = lines[idx].strip()
                parts = next_line.split()
                if len(parts) != 3:
                    raise ValueError(
                        f"Expected PK X Y after curve, got: {next_line!r}"
                    )
                end_pk, end_x, end_y = (float(v) for v in parts)
                missing = {"XC", "YC", "R"} - set(params)
                if missing:
                    raise ValueError(f"Curve missing parameters: {missing}")

                length = end_pk - current_pk
                seg = ArcSegment(current_point, (end_x, end_y),
                                 (params["XC"], params["YC"]),
                                 params["R"], current_pk, end_pk, length)
                self.segments.append(seg)
                current_pk, current_point = end_pk, (end_x, end_y)
                self.station_points.append((end_pk, end_x, end_y))
                idx += 1
                continue

            # ── Clothoïde (resolved once its neighbours are known) ──
            if line[0].upper() == "K":
                name, lineno = line.split()[0], linenos[idx]
                m = re.search(r"A\s*=\s*([0-9.\-]+)", line)
                if not m:
                    raise ValueError(
                        f"Clothoïde {name} at line {lineno}: missing 'A = a'"
                    )
                idx += 1
                if idx >= len(lines):
                    raise ValueError(
                        f"Clothoïde {name} at line {lineno}: missing end station"
                    )
                parts = lines[idx].split()
                if len(parts) != 3:
                    raise ValueError(
                        f"Expected PK X Y after clothoïde, got: {lines[idx]!r}"
                    )
                end_pk, end_x, end_y = (float(v) for v in parts)
                self.segments.append({
                    "name": name, "line": lineno, "A": float(m.group(1)),
                    "start": current_point, "end": (end_x, end_y),
                    "start_pk": current_pk, "end_pk": end_pk,
                })
                current_pk, current_point = end_pk, (end_x, end_y)
                self.station_points.append((end_pk, end_x, end_y))
                idx += 1
                continue

            raise ValueError(f"Unexpected line format: {line!r}")

        self._resolve_clothoids()
        return self.segments

    def _resolve_clothoids(self):
        """Replace each pending K record by its ClothoidSegment (§ 18.1)."""
        segs = self.segments
        for i, rec in enumerate(segs):
            if not isinstance(rec, dict):
                continue
            where = f"Clothoïde {rec['name']} at line {rec['line']}"
            if i == 0:
                raise ValueError(f"{where}: a clothoïde cannot be first")
            if i == len(segs) - 1:
                raise ValueError(f"{where}: a clothoïde cannot be last")
            if isinstance(segs[i - 1], (dict, ClothoidSegment)) or \
                    isinstance(segs[i + 1], dict):
                raise ValueError(f"{where}: a clothoïde cannot follow or "
                                 f"precede another clothoïde")
            prev, nxt = segs[i - 1], segs[i + 1]
            tangent = prev.direction_at_distance(prev.length)
            seg = ClothoidSegment(
                rec["start"], rec["end"], atan2(tangent[1], tangent[0]),
                _end_curvature(prev), _end_curvature(nxt), rec["A"],
                rec["start_pk"], rec["end_pk"],
            )
            segs[i] = seg

            label = (f"Clothoïde {rec['name']}, PK {format_pk(seg.start_pk)} à "
                     f"{format_pk(seg.end_pk)}")
            gap = float(np.hypot(*(seg.computed_end - seg.end)))
            if gap > 0.1:
                self.warnings.append(
                    f"{label} : point final calculé à {gap:.3f} m de la "
                    f"station donnée")
            dk = abs(seg.k_end - seg.k_start)
            a_expected = sqrt(seg.length / dk) if dk > 0 else float("inf")
            if not abs(seg.A - a_expected) <= 0.01 * a_expected:
                self.warnings.append(
                    f"{label} : A={seg.A:g} m diffère de plus de 1 % de "
                    f"√(L/|Δκ|)={a_expected:.3f} m")

    def _parse_landxml(self, text: str):
        """Read the first LandXML 1.2 ``<Alignment>`` (INVARIANTS § 19.1)."""
        root = ET.fromstring(text.lstrip())
        alignments = [el for group in root.iter()
                      if _local(group.tag) == "Alignments"
                      for el in group if _local(el.tag) == "Alignment"]
        if not alignments:
            raise ValueError("LandXML: no <Alignment> under <Alignments>")
        align = alignments[0]
        name = align.get("name", "")
        if len(alignments) > 1:
            self.warnings.append(
                f"LandXML : {len(alignments)} alignements <Alignment>, seul le "
                f"premier ({name or 'sans nom'}) est lu")
        geom = next((c for c in align if _local(c.tag) == "CoordGeom"), None)
        elements = list(geom) if geom is not None else []
        if not elements:
            raise ValueError(f"LandXML: empty <CoordGeom> in <Alignment> {name!r}")

        pk = float(align.get("staStart", 0.0))
        prev_end = None
        for el in elements:
            tag = _local(el.tag)
            if tag not in ("Line", "Curve", "Spiral"):
                raise ValueError(f"LandXML: unsupported <{tag}> in <CoordGeom>")
            if tag == "Spiral" and el.get("spiType", "clothoid") != "clothoid":
                raise ValueError(f"LandXML: unsupported <Spiral spiType="
                                 f"\"{el.get('spiType')}\"> at PK {format_pk(pk)}")
            start, end = _point(el, "Start"), _point(el, "End")
            if prev_end is None:
                self.station_points.append((pk, start[0], start[1]))
            elif np.hypot(*(start - prev_end)) > 0.1:
                self.warnings.append(
                    f"LandXML <{tag}> PK {format_pk(pk)} : début à "
                    f"{np.hypot(*(start - prev_end)):.3f} m de la fin de "
                    f"l'élément précédent")

            if tag == "Line":
                length = (float(el.get("length")) if el.get("length")
                          else float(np.hypot(*(end - start))))
                seg = LineSegment(start, end, pk, pk + length)
            else:
                if not el.get("length"):
                    raise ValueError(f"LandXML: <{tag}> without length at PK "
                                     f"{format_pk(pk)}")
                length = float(el.get("length"))
                sign = _rot_sign(el, tag, pk)
                if tag == "Curve":
                    center = _point(el, "Center")
                    radius = (float(el.get("radius")) if el.get("radius")
                              else float(np.hypot(*(start - center))))
                    seg = ArcSegment(start, end, center, sign * abs(radius),
                                     pk, pk + length, length)
                else:
                    k0 = sign * _inv_radius(el.get("radiusStart"))
                    k1 = sign * _inv_radius(el.get("radiusEnd"))
                    seg = ClothoidSegment(
                        start, end, self._spiral_heading(el, start),
                        k0, k1, _spiral_a(el, length, k0, k1), pk, pk + length)
                    gap = float(np.hypot(*(seg.computed_end - seg.end)))
                    if gap > 0.1:
                        self.warnings.append(
                            f"LandXML <Spiral> PK {format_pk(pk)} : point final "
                            f"calculé à {gap:.3f} m de <End>")
            self.segments.append(seg)
            self.station_points.append((seg.end_pk, end[0], end[1]))
            pk, prev_end = seg.end_pk, end

        segs = self.segments
        for i, seg in enumerate(segs):
            if not isinstance(seg, ClothoidSegment):
                continue
            pairs = []
            if i > 0:
                pairs.append((seg.k_start, _curvature_at(segs[i - 1], end=True)))
            if i + 1 < len(segs):
                pairs.append((seg.k_end, _curvature_at(segs[i + 1], end=False)))
            for k_own, k in pairs:
                if abs(k_own - k) > 0.01 * abs(k):
                    self.warnings.append(
                        f"LandXML <Spiral> PK {format_pk(seg.start_pk)} : "
                        f"courbure {k_own:.6f} diffère de plus de 1 % de celle "
                        f"de l'élément voisin ({k:.6f})")

    def _spiral_heading(self, el, start):
        """Start heading of a Spiral: towards its ``<PI>``, else the previous tangent."""
        if any(_local(c.tag) == "PI" for c in el):
            v = _point(el, "PI") - start
            return atan2(v[1], v[0])
        if not self.segments:
            raise ValueError("LandXML: first <Spiral> without <PI>")
        prev = self.segments[-1]
        t = prev.direction_at_distance(prev.length)
        return atan2(t[1], t[0])

    def sample_points(self, step: float) -> List[Tuple[float, float, float]]:
        """Return list of (PK, X, Y) sampled along all segments at ``step`` m.

        The last sample of each segment is anchored to ``seg.end_pk`` so that
        sampling cannot drift away from the station PK due to the
        accumulated rounding inside arc length parameterisation.
        """
        points: List[Tuple[float, float, float]] = []
        for seg in self.segments:
            num = max(2, int(np.ceil(seg.length / step)) + 1)
            for k in range(num):
                if k == num - 1:
                    # Anchor the last sample exactly to seg.end_pk
                    d = seg.length
                    pk = seg.end_pk
                else:
                    d = min(k * step, seg.length)
                    pk = seg.start_pk + d
                pt = seg.point_at_distance(d)
                points.append((pk, pt[0], pt[1]))
        # Dedup near-duplicates at segment boundaries
        unique: List[Tuple[float, float, float]] = []
        last_pk = None
        for pk, x, y in points:
            if last_pk is None or pk > last_pk + 1e-6:
                unique.append((pk, x, y))
                last_pk = pk
        return unique
