# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""REFT figures that depart from their category's preset warn (INVARIANTS § 17.3, § 17.4)."""
from __future__ import annotations

import pytest

from road_designer.config import get_preset
from road_designer.road_design import RoadDesign, custom_value_warnings

PREFIX = "Valeur personnalisée"


@pytest.mark.parametrize("category", ["CAT_1", "CAT_2", "CAT_3"])
def test_unchanged_preset_adds_no_custom_value_warning(category):
    assert custom_value_warnings(get_preset(category)) == []


@pytest.mark.parametrize("value", [2500.0, 3500.0])
def test_changed_r_summit_on_cat_1_adds_exactly_one_warning(value):
    cfg = get_preset("CAT_1")
    cfg.r_summit = value
    assert custom_value_warnings(cfg) == [
        f"Valeur personnalisée : r_summit = {value:g} (REFT CAT_1 : 3000)"
    ]


@pytest.mark.parametrize("name, value, ref", [
    ("clothoid_l_min", 80.0, "68"), ("devers_max", 0.05, "0.07"),
    ("r_devers_min", 700.0, "900"), ("r_non_deverse", 1500.0, "1300"),
    ("d_arret", 110.0, "130"), ("h_oeil", 1.10, "1"), ("h_obstacle", 0.20, "0.15"),
])
def test_changed_clothoid_devers_or_sight_figure_warns(name, value, ref):
    cfg = get_preset("CAT_1")
    setattr(cfg, name, value)
    assert custom_value_warnings(cfg) == [
        f"Valeur personnalisée : {name} = {value:g} (REFT CAT_1 : {ref})"
    ]


def test_field_outside_reft_table_never_warns():
    cfg = get_preset("CAT_1")
    cfg.road_width = 9.0
    cfg.max_radius = 9000.0
    cfg.clothoid_mode = "compute"
    assert custom_value_warnings(cfg) == []


def test_count_is_readable_from_the_design(axe_path, terrain_path):
    cfg = get_preset("CAT_1")
    cfg.r_summit = 2500.0
    cfg.max_pente = 5.0
    d = RoadDesign(terrain_path, axe_path, cfg)
    custom = [w for w in d.tangent_warnings if w.startswith(PREFIX)]
    assert len(custom) == 2
    assert d.custom_value_count == 2


def test_samples_preset_count_is_zero(design):
    assert design.custom_value_count == 0
    assert not [w for w in design.tangent_warnings if w.startswith(PREFIX)]
