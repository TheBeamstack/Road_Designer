# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""The cited ICTAAL and ARP tables and the nine presets (INVARIANTS § 20.1)."""
import pytest

import road_designer.config as config
from road_designer.config import (
    ARP_TABLE,
    ICTAAL_TABLE,
    REFT_FIGURES,
    REFT_TABLE,
    get_preset,
    preset_label,
    standard_of,
)

NEW = ("ICTAAL_L1", "ICTAAL_L2", "ARP_R60", "ARP_R80", "ARP_T80", "ARP_T100")
NINE = ("CAT_1", "CAT_2", "CAT_3") + NEW

# The § 20.1 table, one row per figure, columns in NEW's order.
TABLE_20_1 = {
    "design_speed":         (130, 110, 60, 80, 80, 100),
    "r_summit":             (12500, 6000, 1500, 3000, 4500, 10000),
    "r_sag":                (4200, 3000, 1500, 2200, 2200, 3000),
    "max_pente":            (5, 6, 7, 6, 6, 5),
    "min_tangent_length":   (120, 120, 80, 100, 100, 120),
    "min_straight_tangent": (50, 50, 30, 50, 50, 50),
    "r_plan_min":           (600, 400, 120, 240, 240, 425),
    "clothoid_l_min":       (78, 66, 41, 54, 54, 68),
    "devers_max":           (0.07, 0.07, 0.07, 0.07, 0.07, 0.07),
    "r_devers_min":         (1000, 650, 450, 650, 650, 900),
    "r_non_deverse":        (1500, 1000, 600, 900, 900, 1300),
    "d_arret":              (260, 190, 70, 105, 105, 160),
    "h_oeil":               (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    "h_obstacle":           (0.15, 0.15, 0.15, 0.15, 0.15, 0.15),
}

# The REFT values of § 17.1/§ 18/§ 19.2, pinned so the new tables cannot have moved them.
REFT_VALUES = {
    "CAT_1": (90, 3000, 1500, 6, 120, 50, 425, 68, 0.07, 900, 1300, 130, 1.00, 0.15),
    "CAT_2": (70, 1500, 1000, 7, 100, 50, 240, 54, 0.07, 650, 900, 85, 1.00, 0.15),
    "CAT_3": (50, 750, 500, 8, 80, 30, 120, 41, 0.07, 450, 600, 50, 1.00, 0.15),
}

LABELS = {
    "CAT_1": ("REFT", "REFT CAT_1"), "CAT_2": ("REFT", "REFT CAT_2"),
    "CAT_3": ("REFT", "REFT CAT_3"),
    "ICTAAL_L1": ("ICTAAL", "ICTAAL L1"), "ICTAAL_L2": ("ICTAAL", "ICTAAL L2"),
    "ARP_R60": ("ARP", "ARP R60"), "ARP_R80": ("ARP", "ARP R80"),
    "ARP_T80": ("ARP", "ARP T80"), "ARP_T100": ("ARP", "ARP T100"),
}


def test_tables_hold_their_presets_in_reft_shape():
    assert set(ICTAAL_TABLE) == {"ICTAAL_L1", "ICTAAL_L2"}
    assert set(ARP_TABLE) == {"ARP_R60", "ARP_R80", "ARP_T80", "ARP_T100"}
    for table in (ICTAAL_TABLE, ARP_TABLE):
        for figures in table.values():
            assert tuple(figures) == REFT_FIGURES
            for fig in figures.values():
                assert set(fig) == {"value", "source"}
                assert isinstance(fig["value"], float)
                assert fig["source"] == "TO-CONFIRM"


def test_editions_are_unconfirmed():
    assert config.ICTAAL_EDITION == "TO-CONFIRM"
    assert config.ARP_EDITION == "TO-CONFIRM"


@pytest.mark.parametrize("i, name", list(enumerate(NEW)))
def test_every_value_of_the_20_1_table(i, name):
    table = ICTAAL_TABLE if name.startswith("ICTAAL") else ARP_TABLE
    preset = get_preset(name)
    assert preset.road_category == name
    for figure, row in TABLE_20_1.items():
        assert table[name][figure]["value"] == row[i], (name, figure)
        assert getattr(preset, figure) == row[i], (name, figure)


def test_reft_presets_unchanged():
    assert set(REFT_TABLE) == {"CAT_1", "CAT_2", "CAT_3"}
    for cat, values in REFT_VALUES.items():
        assert tuple(REFT_TABLE[cat][f]["value"] for f in REFT_FIGURES) == values
        assert tuple(getattr(get_preset(cat), f) for f in REFT_FIGURES) == values


def test_get_preset_returns_a_copy():
    get_preset("ARP_R80").r_summit = 1.0
    assert get_preset("ARP_R80").r_summit == 3000


@pytest.mark.parametrize("name", NINE)
def test_standard_of_and_preset_label(name):
    assert (standard_of(name), preset_label(name)) == LABELS[name]


@pytest.mark.parametrize("call", [get_preset, standard_of, preset_label])
def test_unknown_name_raises_listing_the_nine(call):
    with pytest.raises(ValueError) as exc:
        call("CAT_4")
    for name in NINE:
        assert name in str(exc.value)
