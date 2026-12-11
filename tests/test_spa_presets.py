# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
# SPDX-License-Identifier: LicenseRef-BCL-1.1
"""The SPA's preset table equals the engine's get_preset for all nine (INVARIANTS § 20.3)."""
from __future__ import annotations

import json
from pathlib import Path

from road_designer.config import PRESET_NAMES, get_preset, standard_of

SPA_PRESETS = Path(__file__).resolve().parents[1] / "frontends/react/src/lib/presets.json"

# Every figure the SPA form prefills from the chosen preset.
FORM_FIGURES = (
    "r_summit", "r_sag", "max_radius", "max_pente", "min_tangent_length",
    "min_straight_tangent", "r_plan_min", "clothoid_l_min", "devers_max",
    "r_devers_min", "r_non_deverse", "d_arret", "h_oeil", "h_obstacle",
)


def test_spa_preset_table_equals_the_engine():
    table = json.loads(SPA_PRESETS.read_text(encoding="utf-8"))
    names = [name for group in table.values() for name in group]
    assert tuple(names) == PRESET_NAMES
    for standard, group in table.items():
        for name, figures in group.items():
            assert standard_of(name) == standard, name
            assert tuple(figures) == FORM_FIGURES, name
            preset = get_preset(name)
            for figure, value in figures.items():
                assert value == getattr(preset, figure), (name, figure)
