# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""Stopping sight distance on the ligne rouge (INVARIANTS § 19.2).

Only the profile is checked: plan sight lines and sag curves at night need
roadside and headlight data neither input carries.
"""
from __future__ import annotations

from typing import List

import numpy as np

from .axe_parser import format_pk
from .config import preset_label


def _sight_distances(design, pks, direction: int) -> np.ndarray:
    """``sight_distance_at_pk`` for every PK of ``pks``, vectorised."""
    cfg = design.cfg
    step = float(cfg.profile_sampling)
    n = int(np.floor(cfg.d_arret / step + 1e-9))
    pks = np.asarray(pks, dtype=float)
    if n < 1:
        return np.full(len(pks), float(cfg.d_arret))
    k = np.arange(n + 1, dtype=float)
    grid = pks[:, None] + direction * step * k[None, :]
    z = design.v_align.get_z_array(grid.ravel()).reshape(grid.shape)
    eye = z[:, :1] + cfg.h_oeil
    # The obstacle at grid step j is seen when no grid PK between rises above
    # the eye–obstacle line: the eye's slope to it beats every earlier slope to the projet.
    slope_ground = (z[:, 1:] - eye) / k[None, 1:]
    slope_target = (z[:, 1:] + cfg.h_obstacle - eye) / k[None, 1:]
    blocking = np.maximum.accumulate(slope_ground, axis=1)
    seen = np.ones_like(slope_target, dtype=bool)
    seen[:, 1:] = slope_target[:, 1:] >= blocking[:, :-1] - 1e-12
    first_hidden = np.where(seen.all(axis=1), -1, np.argmin(seen, axis=1))
    return np.where(first_hidden < 0, float(cfg.d_arret), first_hidden * step)


def sight_distance_at_pk(design, pk: float, direction: int) -> float:
    """Largest s ≤ d_arret seen from ``pk`` looking ``direction`` (+1 up-PK, −1 down-PK), § 19.2.

    For every u ≤ s on the ``profile_sampling`` grid, the line from ``h_oeil``
    above the projet at ``pk`` to ``h_obstacle`` above it at ``pk + direction·u``
    stays above the projet at every grid PK between. Distances are horizontal.
    """
    return float(_sight_distances(design, [pk], direction)[0])


def sight_distance_warnings(design) -> List[str]:
    """One warning per run of consecutive shortfalls per direction (§ 19.2).

    A grid PK is a shortfall when ``pk + direction·d_arret`` lies inside the
    alignment and its sight distance is below ``d_arret``.
    """
    cfg = design.cfg
    pks = np.asarray(design.dense_pks, dtype=float)
    lo, hi = pks[0], pks[-1]
    out: List[str] = []
    for direction, sens in ((1, "croissant"), (-1, "décroissant")):
        reach = pks + direction * cfg.d_arret
        inside = (reach >= lo - 1e-9) & (reach <= hi + 1e-9)
        dist = np.full(len(pks), float(cfg.d_arret))
        dist[inside] = _sight_distances(design, pks[inside], direction)
        short = inside & (dist < cfg.d_arret - 1e-9)
        i = 0
        while i < len(pks):
            if not short[i]:
                i += 1
                continue
            j = i
            while j + 1 < len(pks) and short[j + 1]:
                j += 1
            out.append(f"Distance de visibilité insuffisante : PK {format_pk(pks[i])} à "
                       f"{format_pk(pks[j])}, sens {sens}, {round(dist[i:j + 1].min(), 1):g} m "
                       f"< {cfg.d_arret:g} m ({preset_label(cfg.road_category)})")
            i = j + 1
    return out
