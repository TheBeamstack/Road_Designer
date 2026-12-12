"""RoadDesign — top-level orchestrator.

Combines TerrainModel + AlignmentParser + VerticalAlignment and exposes
geometry ready for DXF assembly and Excel export.

Step 2 (this file): the profile and the data table are indexed by **PK**
(``self.pk_axis_x``), not by rotated plan X (``self.vert_x_rot``). The plan view
keeps rotated X. The two are linked only by the rappel lines (slanted, see
``get_rappel_segments``).

Cubatures (Step 3) and Bruckner (Step 5) are computed in ``cubature.py`` and
attached here via ``self.cubatures``.
"""
from __future__ import annotations

import copy
from math import atan2, cos, sin, sqrt, tan
from pathlib import Path
from typing import Callable, Iterable, List, Optional, Tuple, Union

import numpy as np
from scipy.interpolate import UnivariateSpline
from scipy.optimize import Bounds, minimize

from .axe_parser import (AlignmentParser, ArcSegment, ClothoidSegment, LineSegment,
                         format_pk)
from .config import REFT_FIGURES, DesignConfig, get_preset, preset_label
from .design_logic import VerticalAlignment
from .geometry_engine import offset_points, rotate_points, rotate_vector
from .ifc_export import ifc_vertical_warnings
from .mnt_engine import TerrainModel
from .visibility import sight_distance_warnings


def plan_radius_warnings(segments, cfg: DesignConfig) -> List[str]:
    """One warning per arc with |R| < cfg.r_plan_min (INVARIANTS § 17.2)."""
    return [
        f"Rayon en plan R={abs(seg.radius):g} m < Rmin {cfg.r_plan_min:g} m "
        f"({preset_label(cfg.road_category)}), PK {format_pk(seg.start_pk)} à "
        f"{format_pk(seg.end_pk)}"
        for seg in segments
        if isinstance(seg, ArcSegment) and abs(seg.radius) < cfg.r_plan_min
    ]


def clothoid_l_required(radius: float, cfg: DesignConfig) -> float:
    """Minimum clothoïde length next to an arc of radius R: max(clothoid_l_min, R/9) (§ 18.2)."""
    return max(cfg.clothoid_l_min, abs(radius) / 9.0)


def _m(x: float) -> str:
    return f"{round(x, 1):g}"


def _clothoid_neighbour(segments, i: int, at_end: bool):
    """The element beyond clothoïde ``i``'s start or end, or None when there is
    none or it is another clothoïde: that end then stands on its own curvature
    (INVARIANTS § 18.3)."""
    j = i + 1 if at_end else i - 1
    nb = segments[j] if 0 <= j < len(segments) else None
    return None if isinstance(nb, ClothoidSegment) else nb


def _clothoid_end_radius(segments, i: int, at_end: bool) -> float:
    """Signed radius at clothoïde ``i``'s end or start (0 for a straight or none):
    its neighbour arc's, else its own end curvature's."""
    nb = _clothoid_neighbour(segments, i, at_end)
    if nb is not None:
        return nb.radius if isinstance(nb, ArcSegment) else 0.0
    k = segments[i].k_end if at_end else segments[i].k_start
    return 1.0 / k if k else 0.0


def clothoid_warnings(segments, cfg: DesignConfig) -> List[str]:
    """File-mode clothoïde checks (INVARIANTS § 18.2), in PK order.

    One warning per clothoïde shorter than its L (the larger L of its
    neighbouring arcs, ``clothoid_l_min`` with none), and one per D–C or C–D
    junction with no K whose |R| < r_non_deverse.
    """
    out: List[str] = []
    for i, seg in enumerate(segments):
        prev = segments[i - 1] if i > 0 else None
        if isinstance(seg, ClothoidSegment):
            radii = [r for r in (_clothoid_end_radius(segments, i, False),
                                 _clothoid_end_radius(segments, i, True)) if r]
            l_req = max([clothoid_l_required(r, cfg) for r in radii],
                        default=cfg.clothoid_l_min)
            if seg.length < l_req:
                r_txt = "".join(f", R={abs(r):g} m" for r in radii)
                out.append(f"Clothoïde trop courte : PK {format_pk(seg.start_pk)}, "
                           f"L={_m(seg.length)} m{r_txt} (Lmin {_m(l_req)} m)")
            continue
        if prev is None:
            continue
        pair = {type(prev), type(seg)}
        if pair != {LineSegment, ArcSegment}:
            continue
        arc = seg if isinstance(seg, ArcSegment) else prev
        if abs(arc.radius) < cfg.r_non_deverse:
            out.append(f"Raccordement sans clothoïde : PK {format_pk(seg.start_pk)}, "
                       f"R={abs(arc.radius):g} m "
                       f"(Lmin {_m(clothoid_l_required(arc.radius, cfg))} m)")
    return out


def _clothoid(start, theta0, k0, k1, length, pk):
    """ClothoïdeSegment of the given length; its end is its own integrated end point."""
    seg = ClothoidSegment(start, start, theta0, k0, k1,
                          sqrt(length / abs(k1 - k0)), pk, pk + length)
    seg.end = seg.computed_end
    return seg


def _rotate(v, a):
    return np.array([v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a)])


def _plan_insertion(prev, arc, nxt, s1, cfg: DesignConfig):
    """Symmetric K–C–K replacing ``arc`` between straights ``prev`` and ``nxt`` (§ 18.2).

    ``s1`` is the incoming straight's current start (an earlier insertion may
    have trimmed it). Returns None when the deflection or a straight cannot
    fit the two clothoïdes.
    """
    u1, u2 = prev.direction, nxt.direction
    cross = u1[0] * u2[1] - u1[1] * u2[0]
    delta = atan2(cross, float(np.dot(u1, u2)))
    if abs(cross) < 1e-12:
        return None
    sgn = 1.0 if delta > 0 else -1.0
    r = abs(arc.radius)
    length = clothoid_l_required(r, cfg)
    tau = length / (2.0 * r)
    xs, ys = _clothoid((0.0, 0.0), 0.0, 0.0, 1.0 / r, length, 0.0).computed_end
    p = ys - r * (1.0 - cos(tau))
    k = xs - r * sin(tau)
    t = (r + p) * tan(abs(delta) / 2.0) + k
    # Intersection of the two straights' lines.
    w = nxt.start - prev.end
    v = prev.end + (w[0] * u2[1] - w[1] * u2[0]) / cross * u1
    arc_len = r * (abs(delta) - 2.0 * tau)
    if (arc_len <= 1e-3 or float(np.dot(v - s1, u1)) - t <= 1e-3
            or float(np.dot(nxt.end - v, u2)) - t <= 1e-3):
        return None
    return dict(sgn=sgn, r=r, length=length, tau=tau, delta=delta, p=p,
                vertex=v, ts=v - t * u1, st=v + t * u2, arc_len=arc_len,
                theta=atan2(u1[1], u1[0]))


def compute_clothoids(parser: AlignmentParser, cfg: DesignConfig) -> List[str]:
    """Compute mode (INVARIANTS § 18.2): each D–C–D gets two symmetric clothoïdes.

    Rewrites ``parser.segments`` and ``parser.station_points`` in place, with
    every later PK re-chained from the new lengths; returns one warning per
    insertion skipped because it cannot fit.
    """
    segs = parser.segments
    starts, ends, plans, skipped, warns = {}, {}, {}, set(), []
    for i in range(1, len(segs) - 1):
        prev, arc, nxt = segs[i - 1], segs[i], segs[i + 1]
        if not (isinstance(arc, ArcSegment) and isinstance(prev, LineSegment)
                and isinstance(nxt, LineSegment)):
            continue
        plan = _plan_insertion(prev, arc, nxt, starts.get(i - 1, prev.start), cfg)
        if plan is None:
            skipped.add(i)
            continue
        plans[i], ends[i - 1], starts[i + 1] = plan, plan["ts"], plan["st"]

    pk = parser.station_points[0][0]
    out = []
    for j, seg in enumerate(segs):
        if j in plans:
            pl = plans[j]
            k1 = _clothoid(pl["ts"], pl["theta"], 0.0, pl["sgn"] / pl["r"], pl["length"], pk)
            th_sc = pl["theta"] + pl["sgn"] * pl["tau"]
            centre = k1.end + pl["sgn"] * pl["r"] * np.array([-sin(th_sc), cos(th_sc)])
            cs = centre + _rotate(k1.end - centre, pl["sgn"] * (abs(pl["delta"]) - 2 * pl["tau"]))
            c = ArcSegment(k1.end, cs, centre, pl["sgn"] * pl["r"], k1.end_pk,
                           k1.end_pk + pl["arc_len"], pl["arc_len"])
            k2 = _clothoid(cs, pl["theta"] + pl["sgn"] * (abs(pl["delta"]) - pl["tau"]),
                           pl["sgn"] / pl["r"], 0.0, pl["length"], c.end_pk)
            out += [k1, c, k2]
            pk = k2.end_pk
            continue
        if j in starts or j in ends:
            s, e = starts.get(j, seg.start), ends.get(j, seg.end)
            length = ((seg.end_pk - seg.start_pk) - float(np.dot(s - seg.start, seg.direction))
                      - float(np.dot(seg.end - e, seg.direction)))
            new = LineSegment(s, e, pk, pk + length)
        else:
            new = copy.copy(seg)
            new.start_pk, new.end_pk = pk, pk + (seg.end_pk - seg.start_pk)
        if j in skipped:  # named at its re-chained PK, as every output shows it
            warns.append(f"Clothoïdes non insérées : PK {format_pk(new.start_pk)}, "
                         f"R={abs(new.radius):g} m (L {_m(clothoid_l_required(new.radius, cfg))} m) "
                         f"— déviation ou alignement droit trop court")
        out.append(new)
        pk = new.end_pk
    parser.segments[:] = out
    parser.station_points[1:] = [(s.end_pk, float(s.end[0]), float(s.end[1])) for s in out]
    return warns


def arc_devers(radius: float, cfg: DesignConfig) -> Tuple[float, float]:
    """(d_left, d_right) on an arc of signed radius (+ = left turn), INVARIANTS § 18.3."""
    c = cfg.typical_section.crown_slope
    r = abs(radius)
    if r >= cfg.r_non_deverse:
        return (c, c)
    d = c
    if r < cfg.r_devers_min:
        span = 1.0 / cfg.r_plan_min - 1.0 / cfg.r_devers_min
        d = cfg.devers_max if span <= 0 else \
            c + (cfg.devers_max - c) * (1.0 / r - 1.0 / cfg.r_devers_min) / span
        d = min(d, cfg.devers_max)
    return (d, -d) if radius > 0 else (-d, d)


def _radius_devers(radius: float, cfg: DesignConfig) -> Tuple[float, float]:
    """Dévers state of a signed radius, 0 standing for a straight (the crown)."""
    c = cfg.typical_section.crown_slope
    return arc_devers(radius, cfg) if radius else (c, c)


def _element_devers(seg, cfg: DesignConfig) -> Tuple[float, float]:
    if isinstance(seg, ArcSegment):
        return arc_devers(seg.radius, cfg)
    c = cfg.typical_section.crown_slope
    return (c, c)


def devers_transitions(segments, cfg: DesignConfig):
    """Dévers changes at junctions with no clothoïde (INVARIANTS § 18.3).

    Returns ``(ramps, warnings)``: each ramp ``(pk_a, pk_b, state_a, state_b)``
    lies on a straight and ends at the arc, over the arc's L (§ 18.2), shortened
    to half the straight when its other end also changes; one warning per change
    that cannot fit its L.
    """
    crown = _element_devers(None, cfg)
    ramps, warns = [], []

    def warn(pk, r, avail):
        warns.append(f"Transition de dévers trop courte : PK {format_pk(pk)}, "
                     f"R={abs(r):g} m, L={_m(avail)} m "
                     f"(Lmin {_m(clothoid_l_required(r, cfg))} m)")

    for i, seg in enumerate(segments):
        prev = segments[i - 1] if i > 0 else None
        nxt = segments[i + 1] if i + 1 < len(segments) else None
        if isinstance(seg, ArcSegment) and isinstance(prev, ArcSegment):
            if arc_devers(seg.radius, cfg) != arc_devers(prev.radius, cfg):
                warn(seg.start_pk, min(seg.radius, prev.radius, key=abs), 0.0)
            continue
        if not isinstance(seg, LineSegment):
            continue
        ends = [(arc, at_start) for arc, at_start in ((prev, True), (nxt, False))
                if isinstance(arc, ArcSegment) and arc_devers(arc.radius, cfg) != crown]
        avail = seg.end_pk - seg.start_pk
        if len(ends) == 2:
            avail /= 2.0
        for arc, at_start in ends:
            length = clothoid_l_required(arc.radius, cfg)
            if length > avail + 1e-9:
                warn(seg.start_pk if at_start else seg.end_pk, arc.radius, avail)
                length = avail
            if length <= 0:
                continue
            state = arc_devers(arc.radius, cfg)
            ramps.append((seg.start_pk, seg.start_pk + length, state, crown) if at_start
                         else (seg.end_pk - length, seg.end_pk, crown, state))
    return ramps, warns


def _lerp(a, b, f):
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def devers_at_pk(design: "RoadDesign", pk: float) -> Tuple[float, float]:
    """(d_left, d_right): each chaussée half's fall away from the axis, a fraction (§ 18.3)."""
    for a, b, sa, sb in design.devers_ramps:
        if a <= pk <= b:
            return _lerp(sa, sb, (pk - a) / (b - a))
    segs, cfg = design.segments, design.cfg
    i = next((k for k, s in enumerate(segs) if s.start_pk <= pk <= s.end_pk),
             0 if pk < segs[0].start_pk else len(segs) - 1)
    seg = segs[i]
    if isinstance(seg, ClothoidSegment):
        f = min(1.0, max(0.0, (pk - seg.start_pk) / seg.length))
        return _lerp(_radius_devers(_clothoid_end_radius(segs, i, False), cfg),
                     _radius_devers(_clothoid_end_radius(segs, i, True), cfg), f)
    return _element_devers(seg, cfg)


def custom_value_warnings(cfg: DesignConfig) -> List[str]:
    """One warning per preset figure differing from cfg's road_category preset (INVARIANTS § 17.3, § 20.2)."""
    preset, label = get_preset(cfg.road_category), preset_label(cfg.road_category)
    return [
        f"Valeur personnalisée : {name} = {getattr(cfg, name):g} "
        f"({label} : {getattr(preset, name):g})"
        for name in REFT_FIGURES
        if getattr(cfg, name) != getattr(preset, name)
    ]


# ─────────────────────────────────────────────────────────────────────────────

class RoadDesign:
    """Bundle of all geometry needed by the DXF/Excel exporters."""

    # ────────────────────────────────────────────────────────────── __init__

    def __init__(
        self,
        terrain_csv: Union[str, Path],
        axe_txt: Union[str, Path],
        cfg: DesignConfig,
    ):
        self.cfg = cfg
        self.terrain = TerrainModel(terrain_csv)
        self.parser = AlignmentParser(axe_txt)
        self.segments = self.parser.parse()
        self.station_vertices = self.parser.station_points
        compute_warnings = (compute_clothoids(self.parser, cfg)
                            if cfg.clothoid_mode == "compute" else [])

        if not self.station_vertices:
            raise ValueError("No station points found in axe file.")

        # 1. Station vertices (PK, X, Y) ─────────────────────────────────
        self.vert_pks = np.array([v[0] for v in self.station_vertices])
        self.vert_x = np.array([v[1] for v in self.station_vertices])
        self.vert_y = np.array([v[2] for v in self.station_vertices])

        # 2. Plan-view rotation (drawing only — never propagates to math) ─
        dx, dy = (self.vert_x[-1] - self.vert_x[0],
                  self.vert_y[-1] - self.vert_y[0])
        self.road_angle = float(np.arctan2(dy, dx))
        self.rot_angle = -self.road_angle
        vert_rot = rotate_points(
            np.column_stack((self.vert_x, self.vert_y)), self.rot_angle
        )
        self.vert_x_rot, self.vert_y_rot = vert_rot[:, 0], vert_rot[:, 1]

        # 3. PK-based axis (Step 2 / bug C1) ──────────────────────────────
        # Independent variable for profile + table + Bruckner. Plan keeps
        # the rotated X; the two coordinate systems meet only at rappel
        # lines (see get_rappel_segments).
        #
        # Bug C8: the profile X is anchored to the rotated X of the FIRST
        # plan vertex (vert_x_rot[0]) so the profile sits horizontally
        # under the plan. Without this offset the profile lived in PK
        # coordinates (0..L) while the plan lived in rotated Lambert
        # coordinates (~10⁵), pushing the profile thousands of metres
        # away and making rappel lines look horizontal.
        self.pk0 = float(self.vert_pks[0])
        self.profile_x_offset = float(self.vert_x_rot[0])
        self.pk_axis_x = (
            self.profile_x_offset
            + (self.vert_pks - self.pk0) * cfg.h_scale
        )

        # 4. TN at vertices and at dense samples ─────────────────────────
        self.vert_ground_z = self.terrain.query_z_many(
            [x for _, x, _ in self.station_vertices],
            [y for _, _, y in self.station_vertices],
        )
        self.dense_points = self.parser.sample_points(cfg.profile_sampling)
        self.dense_pks = np.array([p[0] for p in self.dense_points])
        self.dense_ground_z = self.terrain.query_z_many(
            [x for _, x, _ in self.dense_points],
            [y for _, _, y in self.dense_points],
        )
        # Plan-view dense rotated coords (for the smooth axis polyline)
        dense_xy = np.array([[x, y] for _, x, y in self.dense_points])
        dense_rot = rotate_points(dense_xy, self.rot_angle)
        self.dense_x_rot, self.dense_y_rot = dense_rot[:, 0], dense_rot[:, 1]
        # PK-based dense X (for the smooth profile polyline) — same offset
        self.dense_pk_x = (
            self.profile_x_offset
            + (self.dense_pks - self.pk0) * cfg.h_scale
        )

        # 4b. Pre-compute road-edge polylines on the FULL dense axis ─────
        # The PDF plan renderer slices these per sheet (no per-page
        # offset_points call), eliminating the boundary-kink between
        # adjacent sheets that one-sided differencing introduced at the
        # slice endpoints.
        full_axis = np.column_stack((self.dense_x_rot, self.dense_y_rot))
        if len(full_axis) >= 2:
            self.plan_edges_left, self.plan_edges_right = offset_points(
                full_axis, cfg.road_width
            )
        else:
            self.plan_edges_left = np.empty((0, 2))
            self.plan_edges_right = np.empty((0, 2))

        # 5. Vertical design — optimise PVIs then build the curves ───────
        pvi_points = self.generate_optimized_pvis()
        self.v_align = VerticalAlignment(
            pvi_points,
            min_summit=cfg.r_summit,
            min_sag=cfg.r_sag,
            safety_factor=cfg.safety_factor,
            target_mode="max",
            max_radius=cfg.max_radius,
        )

        # C6: warn about short straight tangents between curves
        self.tangent_warnings = self.v_align.check_curve_overlap(
            cfg.min_straight_tangent
        )
        self.tangent_warnings += ifc_vertical_warnings(self.v_align)
        self.tangent_warnings += plan_radius_warnings(self.segments, cfg)
        self.tangent_warnings += self.parser.warnings
        self.tangent_warnings += compute_warnings
        self.tangent_warnings += clothoid_warnings(self.segments, cfg)
        self.devers_ramps, devers_warns = devers_transitions(self.segments, cfg)
        self.tangent_warnings += devers_warns
        self.tangent_warnings += sight_distance_warnings(self)
        custom = custom_value_warnings(cfg)
        self.custom_value_count = len(custom)
        self.tangent_warnings += custom
        self.chaussee = None  # set by build_design (§ 21.2)
        for w in self.tangent_warnings:
            print(f"REFT warning: {w}")

        # 6. Project elevations ──────────────────────────────────────────
        # Bug C2: ALWAYS via v_align.get_z(pk), never by interpolating the
        # rotated-X profile line.
        self.vert_proj_z = np.array(
            [self.v_align.get_z(pk) for pk in self.vert_pks]
        )
        self.dense_proj_z = np.array(
            [self.v_align.get_z(pk) for pk in self.dense_pks]
        )

        # 7. Per-segment lengths + datum + profile baseline ──────────────
        # Bug C8 (BET convention): the profile sits BELOW the plan, with
        # ``profile_gap_d`` of clearance between the plan's lowest point
        # and the highest TN/projet line. The baseline is computed from
        # the top-of-profile downward so the TN polyline never collides
        # with the plan.
        self.seg_lengths = np.concatenate(([0], np.diff(self.vert_pks)))
        min_el = min(self.vert_ground_z.min(), self.dense_proj_z.min())
        max_el = max(self.vert_ground_z.max(), self.dense_proj_z.max())
        self.datum = float(np.floor(min_el / 10) * 10)
        elev_range = max(0.5, max_el - self.datum)  # min 0.5 m guard
        profile_top_y = float(min(self.vert_y_rot)) - cfg.profile_gap_d
        self.profile_base_y = float(profile_top_y - elev_range * cfg.v_scale)

        # 8. Cubatures (Step 3) — filled by cubature.attach_cubatures() ──
        self.cubatures: Optional["CubatureResult"] = None

    # ────────────────────────────────────────────────────── PVI optimisation

    def generate_optimized_pvis(self) -> np.ndarray:
        """Pick PVIs from a smoothed TN, then SLSQP-optimise their elevations.

        Constraints
        -----------
        1. ``|grade| ≤ max_pente``
        2. Curve feasibility — required curve length fits the available tangent
        3. ``min_straight_tangent`` between adjacent curve ends (C6)
        """
        cfg = self.cfg
        pks = self.vert_pks
        zs = self.vert_ground_z

        # Pick PVI candidates where smoothed TN curvature exceeds threshold
        spline = UnivariateSpline(pks, zs,
                                  s=cfg.vertical_band_ratio * len(pks))
        smoothed = spline(pks)

        pvi_pks = [pks[0]]
        last_pk = pks[0]
        for i in range(1, len(pks) - 1):
            if pks[i] - last_pk < cfg.min_tangent_length:
                continue
            g_in = (smoothed[i] - smoothed[i - 1]) / (pks[i] - pks[i - 1])
            g_out = (smoothed[i + 1] - smoothed[i]) / (pks[i + 1] - pks[i])
            if abs(g_out - g_in) > cfg.max_grade_change:
                pvi_pks.append(pks[i])
                last_pk = pks[i]
        pvi_pks.append(pks[-1])

        z0 = np.interp(pvi_pks, pks, zs)
        z_amp = zs.max() - zs.min()
        delta = z_amp * cfg.vertical_band_ratio
        bounds = Bounds(z0 - delta, z0 + delta)

        constraints = self._build_grade_constraints(pvi_pks)
        result = minimize(
            self._objective,
            z0,
            args=(pvi_pks,),
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={"maxiter": 500},
        )
        if not result.success:
            print(f"Optimisation warning: {result.message}")

        return np.column_stack((pvi_pks, result.x))

    def _objective(self, z_pvi, pvi_pks):
        """Σ |Z_projet − Z_TN| at all dense sample points."""
        v_align = VerticalAlignment(
            np.column_stack((pvi_pks, z_pvi)),
            min_summit=self.cfg.r_summit,
            min_sag=self.cfg.r_sag,
            safety_factor=self.cfg.safety_factor,
            max_radius=self.cfg.max_radius,
        )
        proj = v_align.get_z_array(self.dense_pks)
        return float(np.sum(np.abs(proj - self.dense_ground_z)))

    def _build_grade_constraints(self, pvi_pks):
        cfg = self.cfg
        n = len(pvi_pks)
        cons = []

        # (1) Max grade between consecutive PVIs
        for i in range(n - 1):
            dpk = pvi_pks[i + 1] - pvi_pks[i]

            def grade_constr(z, idx=i, dpk=dpk):
                return cfg.max_pente / 100.0 - abs((z[idx + 1] - z[idx]) / dpk)

            cons.append({"type": "ineq", "fun": grade_constr})

        # (2) Curve length feasibility at each interior PVI
        # (3) C6: minimum straight tangent between adjacent curve ends
        for i in range(1, n - 1):
            dpk_left = pvi_pks[i] - pvi_pks[i - 1]
            dpk_right = pvi_pks[i + 1] - pvi_pks[i]

            def curve_constr(z, idx=i, dpk_left=dpk_left, dpk_right=dpk_right):
                g_left = (z[idx] - z[idx - 1]) / dpk_left
                g_right = (z[idx + 1] - z[idx]) / dpk_right
                delta_g = g_right - g_left
                R_needed = cfg.r_summit if delta_g < 0 else cfg.r_sag
                L_needed = abs(delta_g) * R_needed
                available = 2 * min(dpk_left, dpk_right) * cfg.safety_factor
                return available - L_needed

            cons.append({"type": "ineq", "fun": curve_constr})

            # C6 — straight-tangent constraint:
            # the available tangent between this PVI's curve end and the
            # next PVI's curve start must be ≥ min_straight_tangent.
            if i < n - 2:
                dpk_next_next = pvi_pks[i + 2] - pvi_pks[i + 1]

                def straight_constr(z, idx=i,
                                    dpk_left=dpk_left,
                                    dpk_right=dpk_right,
                                    dpk_nn=dpk_next_next):
                    g_left = (z[idx] - z[idx - 1]) / dpk_left
                    g_mid = (z[idx + 1] - z[idx]) / dpk_right
                    g_right = (z[idx + 2] - z[idx + 1]) / dpk_nn
                    L_this = abs(g_mid - g_left) * (
                        cfg.r_summit if (g_mid - g_left) < 0 else cfg.r_sag
                    )
                    L_next = abs(g_right - g_mid) * (
                        cfg.r_summit if (g_right - g_mid) < 0 else cfg.r_sag
                    )
                    straight = dpk_right - L_this / 2 - L_next / 2
                    return straight - cfg.min_straight_tangent

                cons.append({"type": "ineq", "fun": straight_constr})

        return cons

    # ──────────────────────────────────────────────────────── coordinate API

    def pk_to_x_rot(self, pk: float) -> float:
        """Plan-view X (rotated) for a given PK. Used for rappel lines."""
        return float(np.interp(pk, self.vert_pks, self.vert_x_rot))

    def pk_to_x(self, pk: float) -> float:
        """Profile/table X (PK-based, anchored to plan's first vertex)."""
        return float(
            self.profile_x_offset + (pk - self.pk0) * self.cfg.h_scale
        )

    # ─────────────────────────────────────────────────────────── plan-view API

    def get_plan_axis(self) -> np.ndarray:
        return np.column_stack((self.dense_x_rot, self.dense_y_rot))

    def get_plan_edges(self):
        axis = self.get_plan_axis()
        return offset_points(axis, self.cfg.road_width)

    def get_arc_annotations(self) -> Iterable[dict]:
        pk_to_rot = {
            pk: (x, y)
            for pk, x, y in zip(self.vert_pks, self.vert_x_rot, self.vert_y_rot)
        }
        for seg in self.segments:
            if not isinstance(seg, ArcSegment):
                continue
            start_xy_rot = pk_to_rot.get(seg.start_pk)
            end_xy_rot = pk_to_rot.get(seg.end_pk)
            dir_rot_start = (
                rotate_vector(seg.direction_at_distance(0), self.rot_angle)
                if start_xy_rot is not None else None
            )
            dir_rot_end = (
                rotate_vector(seg.direction_at_distance(seg.length),
                              self.rot_angle)
                if end_xy_rot is not None else None
            )

            arc_orig = []
            for i in range(self.cfg.arc_arrow_steps + 1):
                frac = i / self.cfg.arc_arrow_steps
                arc_orig.append(seg.point_at_distance(frac * seg.length))
            center = seg.center
            radius_abs = abs(seg.radius)
            outward = [
                pt + (pt - center) / radius_abs * self.cfg.arc_arrow_offset
                for pt in arc_orig
            ]
            outward_rot = rotate_points(np.array(outward), self.rot_angle)
            mid_rot = rotate_points(
                np.array([outward[len(outward) // 2]]), self.rot_angle
            )[0]

            yield {
                "type": "arc",
                "start_pk": seg.start_pk, "end_pk": seg.end_pk,
                "start_xy_rot": start_xy_rot, "end_xy_rot": end_xy_rot,
                "start_tangent_rot": dir_rot_start,
                "end_tangent_rot": dir_rot_end,
                "arrow_points_rot": outward_rot,
                "midpoint_rot": mid_rot,
                "label": f"R={seg.radius:.3f}  L={seg.length:.3f}",
                "radius": seg.radius, "length": seg.length,
            }

    def get_clothoid_annotations(self) -> Iterable[dict]:
        """One ``A=… L=…`` annotation per ClothoidSegment, ticked at both ends (§ 18.4).

        Same keys as an arc annotation, minus ``radius``; the arrow is offset
        to the outside of the turn (opposite the mean curvature).
        """
        pk_to_rot = {
            pk: (x, y)
            for pk, x, y in zip(self.vert_pks, self.vert_x_rot, self.vert_y_rot)
        }
        for seg in self.segments:
            if not isinstance(seg, ClothoidSegment):
                continue
            start_xy_rot = pk_to_rot.get(seg.start_pk)
            end_xy_rot = pk_to_rot.get(seg.end_pk)
            side = -1.0 if seg.k_start + seg.k_end > 0 else 1.0
            off = self.cfg.arc_arrow_offset
            outward = [
                seg.point_at_distance(d) + side * off * seg.normal_at_distance(d)
                for d in np.linspace(0.0, seg.length, self.cfg.arc_arrow_steps + 1)
            ]
            outward_rot = rotate_points(np.array(outward), self.rot_angle)
            yield {
                "type": "clothoid",
                "start_pk": seg.start_pk, "end_pk": seg.end_pk,
                "start_xy_rot": start_xy_rot, "end_xy_rot": end_xy_rot,
                "start_tangent_rot": rotate_vector(seg.direction_at_distance(0.0),
                                                   self.rot_angle),
                "end_tangent_rot": rotate_vector(seg.direction_at_distance(seg.length),
                                                 self.rot_angle),
                "arrow_points_rot": outward_rot,
                "midpoint_rot": outward_rot[len(outward_rot) // 2],
                "label": f"A={seg.A:.3f}  L={seg.length:.3f}",
                "A": seg.A, "length": seg.length,
            }

    def get_line_annotations(self) -> Iterable[dict]:
        for seg in self.segments:
            if not isinstance(seg, LineSegment):
                continue
            start_orig = np.array(seg.start)
            end_orig = np.array(seg.end)
            dir_orig = (end_orig - start_orig) / seg.length
            left_normal = np.array([-dir_orig[1], dir_orig[0]])
            off = self.cfg.straight_arrow_offset
            offset_line_rot = rotate_points(
                np.array([start_orig + left_normal * off,
                          end_orig + left_normal * off]),
                self.rot_angle,
            )
            mid_rot = rotate_points(
                np.array([(offset_line_rot[0] + offset_line_rot[1]) / 2]),
                0.0,
            )[0]
            yield {
                "type": "line",
                "start_pk": seg.start_pk,
                "end_pk": seg.end_pk,
                "offset_line_rot": offset_line_rot,
                "midpoint_rot": mid_rot,
                "label": f"L={seg.length:.3f}",
                "length": seg.length,
            }

    # ─────────────────────────────────────────────────────────── profile API

    def get_profile_data(self):
        """Return PK-based X plus TN/projet Y for the profil en long.

        Bug C1 fix: X is PK (scaled by h_scale, offset to start at 0), not
        rotated plan X.
        """
        prof_x = self.pk_axis_x
        prof_x_dense = self.dense_pk_x
        ground_y = self.profile_base_y + (self.vert_ground_z - self.datum) * self.cfg.v_scale
        proj_y = self.profile_base_y + (self.vert_proj_z - self.datum) * self.cfg.v_scale
        proj_y_dense = self.profile_base_y + (self.dense_proj_z - self.datum) * self.cfg.v_scale
        return prof_x, ground_y, proj_y, prof_x_dense, proj_y_dense, self.profile_base_y

    def get_rappel_segments(self):
        """Slanted leaders from plan vertex (rotated XY) to profile vertex
        (PK-based X, TN Y). Replaces the old vertical leaders that were
        only correct when prof_x == vert_x_rot (the C1 bug)."""
        prof_x = self.pk_axis_x
        ground_y = self.profile_base_y + (self.vert_ground_z - self.datum) * self.cfg.v_scale
        return [
            ((self.vert_x_rot[i], self.vert_y_rot[i]),
             (prof_x[i], ground_y[i]))
            for i in range(len(self.vert_pks))
        ]

    # ───────────────────────────────────────────────────────────── table API

    def get_table_data(self):
        """Data + column X positions for the table.

        Bug C1 fix: ``col_x`` is PK-based.
        Bug C2 fix: ``cote_proj`` recomputed via ``v_align.get_z(pk)``.
        """
        profile_nos = [f"P{i + 1}" for i in range(len(self.vert_pks))]
        lengths = [f"{l:.3f}" if i > 0 else "-"
                   for i, l in enumerate(self.seg_lengths)]
        pks = [f"{pk:.3f}" for pk in self.vert_pks]
        cote_tn = [f"{z:.3f}" for z in self.vert_ground_z]
        cote_proj = [f"{self.v_align.get_z(pk):.3f}"   # C2
                     for pk in self.vert_pks]
        col_x = self.pk_axis_x                          # C1
        diffs = self.vert_proj_z - self.vert_ground_z
        return profile_nos, lengths, pks, cote_tn, cote_proj, col_x, diffs


# ─────────────────────────────────────────────────────────────────────────────
# Top-level facade — what the CLI and Streamlit UI both call
# ─────────────────────────────────────────────────────────────────────────────

def build_design(
    cfg: DesignConfig,
    axe_path: Union[str, Path],
    terrain_path: Union[str, Path],
    out_dir: Union[str, Path],
    return_design: bool = False,
    *,
    progress: Optional[Callable[..., None]] = None,
) -> dict:
    """Build a full design and write DXF, XLSX, IFC and both PDFs into ``out_dir``.

    Returns a dict with paths to the generated artifacts. If
    ``return_design`` is True, the dict also carries the constructed
    ``RoadDesign`` instance under the ``"design"`` key — additive, opt-in,
    used by ``backend/app/routers/preview.py`` to build a live-preview JSON
    payload from the existing public getters (``get_plan_axis``,
    ``get_plan_edges``, ``get_profile_data``, ...) without duplicating any
    engine computation. Default behaviour/signature order for existing
    callers (CLI, Streamlit) is unchanged.

    ``progress``, when given, is called as ``progress(stage)`` at the start
    of each stage and as ``progress(stage, page, pages)`` after each PDF page
    is written (``pages`` counts the cover).
    """
    # Mandatory: company_name must be set (used as PDF page header)
    if not cfg.cartouche.company_name or not cfg.cartouche.company_name.strip():
        raise ValueError(
            "cfg.cartouche.company_name is required (it is rendered as the "
            "header on every PDF page). Fill it in the UI or pass --company "
            "on the CLI."
        )

    from .chaussee import chaussee_warnings, pavement_structure
    from .cross_section import all_sections
    from .cubature import compute_cubatures
    from .dxf_export import write_dxf
    from .excel_export import write_xlsx
    from .ifc_export import write_ifc
    from .pdf_direct import write_plan_pdf, write_pt_pdf

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    report = progress or (lambda *args: None)

    chaussee = pavement_structure(cfg)  # § 21.2 — a bad class fails before the long build

    report("tracé et ligne rouge")
    design = RoadDesign(terrain_path, axe_path, cfg)
    design.chaussee = chaussee
    design.tangent_warnings += chaussee_warnings(cfg)

    # Step 7 — precompute cross-sections so Step 7b can plug their
    # polygon areas into the cubatures.
    report("profils en travers")
    sections = all_sections(design)
    design.section_areas = {s.pk: (s.cut_area, s.fill_area) for s in sections}
    design.sections = sections

    # Step 3 + 7b — cubatures (polygon-true where sections are available)
    report("cubatures")
    design.cubatures = compute_cubatures(design)

    dxf_path = out_dir / cfg.dxf_filename
    xlsx_path = out_dir / cfg.xlsx_filename
    pdf_plan_path = out_dir / cfg.pdf_plan_filename
    pdf_pt_path = out_dir / cfg.pdf_pt_filename
    ifc_path = out_dir / cfg.ifc_filename

    report("DXF")
    write_dxf(design, dxf_path)
    report("XLSX")
    write_xlsx(design, xlsx_path)
    report("IFC")
    write_ifc(design, ifc_path)
    report("PDF plan")
    write_plan_pdf(dxf_path, pdf_plan_path, design,
                   progress=lambda page, pages: report("PDF plan", page, pages))
    report("PDF profils en travers")
    write_pt_pdf(dxf_path, pdf_pt_path, design,
                 progress=lambda page, pages: report("PDF profils en travers", page, pages))

    result = {
        "dxf": dxf_path,
        "xlsx": xlsx_path,
        "pdf_plan": pdf_plan_path,
        "pdf_pt": pdf_pt_path,
        "ifc": ifc_path,
        "warnings": design.tangent_warnings,
    }
    if return_design:
        result["design"] = design
    return result
