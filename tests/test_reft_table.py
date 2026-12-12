# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""The cited REFT table (INVARIANTS § 17.1, § 17.2, § 18.2, § 18.3, § 19.2)."""
import pytest

import road_designer.config as config
from road_designer.config import (
    REFT_CAT_1,
    REFT_CAT_2,
    REFT_CAT_3,
    REFT_TABLE,
    DesignConfig,
    get_preset,
    edition_label,
)

FIGURES = {"design_speed", "r_summit", "r_sag", "max_pente",
           "min_tangent_length", "min_straight_tangent", "r_plan_min",
           "clothoid_l_min", "devers_max", "r_devers_min", "r_non_deverse",
           "d_arret", "h_oeil", "h_obstacle"}
# Fields added to DesignConfig after bccb669 (§ 17.2, § 18.2, § 18.3, § 18.4, § 19.2).
_ADDED = ("r_plan_min", "clothoid_mode", "clothoid_l_min", "devers_max", "r_devers_min",
          "r_non_deverse", "devers_row_height", "d_arret", "h_oeil", "h_obstacle",
          "pl_jour", "taux_croissance", "duree_vie", "classe_trafic", "classe_plateforme",
          "ifc_filename", "ifc_origin_round", "ifc_crs")

# Every DesignConfig field of the presets at main bccb669, before REFT_TABLE existed.
_BASE = dict(
    design_speed=90.0, road_category="CAT_1", road_width=7.0, profile_sampling=1.0,
    r_summit=3000.0, r_sag=1500.0, max_radius=6000.0, max_pente=6.0,
    min_tangent_length=120.0, min_straight_tangent=50.0, max_grade_change=0.005,
    vertical_band_ratio=0.13, safety_factor=0.95, h_scale=1.0, v_scale=10.0,
    profile_gap_d=100.0, cutting_line_length=10.0, annotation_offset=15.0,
    tick_length=30.0, tick_offset=2.0, arc_arrow_steps=20, arc_arrow_offset=15.0,
    straight_arrow_offset=15.0, plan_bubble_scale=1.5,
    typical_section=dict(chaussee_width=7.0, crown_slope=0.025, accotement_width=1.5,
                         accotement_slope=0.04, ditch_depth=0.5, ditch_width=1.0,
                         talus_deblai_h_v=2.0 / 3.0, talus_remblai_h_v=3.0 / 2.0),
    cross_section_step_pk=1, cross_section_extent=None, cross_section_scale_h=100.0,
    cross_section_scale_v=100.0, sheet_length_pk=500.0, sheet_format="A1",
    cartouche=dict(company_name="", projet="", maitre_ouvrage="", bet="", designer="",
                   plan_n="", indice="A", date="", echelle_h="1/1000", echelle_v="1/100"),
    bruckner_row_height=18.0, bruckner_v_scale=0.002, pdf_plan_h_scale=None,
    pdf_plan_v_scale=None, pdf_pt_h_scale=100, pdf_pt_v_scale=25,
    dxf_filename="road_design.dxf", xlsx_filename="tableau_profil_en_long.xlsx",
    pdf_plan_filename="plan_par_sections.pdf", pdf_pt_filename="profils_en_travers.pdf",
    pdf_dpi=200,
)
AT_BCCB669 = {
    "CAT_1": _BASE,
    "CAT_2": {**_BASE, "design_speed": 70.0, "road_category": "CAT_2", "r_summit": 1500.0,
              "r_sag": 1000.0, "max_pente": 7.0, "min_tangent_length": 100.0},
    "CAT_3": {**_BASE, "design_speed": 50.0, "road_category": "CAT_3", "r_summit": 750.0,
              "r_sag": 500.0, "max_pente": 8.0, "min_tangent_length": 80.0,
              "min_straight_tangent": 30.0},
}


def test_table_has_three_categories_with_fourteen_cited_figures():
    assert set(REFT_TABLE) == {"CAT_1", "CAT_2", "CAT_3"}
    for figures in REFT_TABLE.values():
        assert set(figures) == FIGURES
        for fig in figures.values():
            assert set(fig) == {"value", "source"}
            assert isinstance(fig["value"], float)
            assert fig["source"]  # a citation, or the exact marker below
    assert config.TO_CONFIRM == "TO-CONFIRM"


@pytest.mark.parametrize("cat, preset", [("CAT_1", REFT_CAT_1), ("CAT_2", REFT_CAT_2),
                                         ("CAT_3", REFT_CAT_3)])
def test_presets_unchanged_from_bccb669_except_added_fields(cat, preset):
    got = preset.to_dict()
    for name in _ADDED:
        got.pop(name)
    assert got == AT_BCCB669[cat]
    assert get_preset(cat).to_dict() == preset.to_dict()


def test_presets_are_built_from_the_table():
    for cat, figures in REFT_TABLE.items():
        preset = get_preset(cat)
        for name, fig in figures.items():
            assert getattr(preset, name) == fig["value"]


def test_r_plan_min_placeholders():
    assert DesignConfig().r_plan_min == 425.0
    assert [get_preset(c).r_plan_min for c in ("CAT_1", "CAT_2", "CAT_3")] == [425, 240, 120]
    for cat in REFT_TABLE:
        assert REFT_TABLE[cat]["r_plan_min"]["source"] == "TO-CONFIRM"


def test_clothoid_and_devers_placeholders():
    want = {"clothoid_l_min": [68, 54, 41], "devers_max": [0.07, 0.07, 0.07],
            "r_devers_min": [900, 650, 450], "r_non_deverse": [1300, 900, 600]}
    cats = ("CAT_1", "CAT_2", "CAT_3")
    for name, values in want.items():
        assert getattr(DesignConfig(), name) == values[0]
        assert [getattr(get_preset(c), name) for c in cats] == values
        for cat in cats:
            assert REFT_TABLE[cat][name]["source"] == "TO-CONFIRM"
    assert DesignConfig().clothoid_mode == "file"
    assert all(get_preset(c).clothoid_mode == "file" for c in cats)


def test_stopping_sight_distance_placeholders():
    want = {"d_arret": [130, 85, 50], "h_oeil": [1.00, 1.00, 1.00],
            "h_obstacle": [0.15, 0.15, 0.15]}
    cats = ("CAT_1", "CAT_2", "CAT_3")
    for name, values in want.items():
        assert getattr(DesignConfig(), name) == values[0]
        assert [getattr(get_preset(c), name) for c in cats] == values
        for cat in cats:
            assert REFT_TABLE[cat][name]["source"] == "TO-CONFIRM"


@pytest.mark.parametrize("edition", ["TO-CONFIRM", " TO-CONFIRM ", "", "REFT TO-CONFIRM"])
def test_unconfirmed_edition_never_prints_the_marker(monkeypatch, edition):
    monkeypatch.setattr(config, "REFT_EDITION", edition)
    label = edition_label("CAT_1")
    assert label == "REFT — édition non confirmée"
    assert "TO-CONFIRM" not in label


def test_confirmed_edition_is_printed(monkeypatch):
    monkeypatch.setattr(config, "REFT_EDITION", "REFT 2020, édition 3")
    assert edition_label("CAT_1") == "REFT 2020, édition 3"
