# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""Warnings, custom values and edition labels name the preset's own standard (INVARIANTS § 20.2)."""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pytest

import road_designer.config as config
from road_designer.axe_parser import AlignmentParser
from road_designer.config import custom_label, edition_label, get_preset
from road_designer.design_logic import VerticalAlignment
from road_designer.road_design import build_design, custom_value_warnings, plan_radius_warnings
from road_designer.visibility import sight_distance_warnings

from .test_plan_radius import _write_axe
from .test_reft_outputs import _cartouche_attribs, _cover_text, _four_texts

LABELS = {"CAT_1": "REFT CAT_1", "ICTAAL_L2": "ICTAAL L2", "ARP_R80": "ARP R80"}


@pytest.mark.parametrize("category, label", LABELS.items())
def test_plan_radius_warning_names_the_preset(tmp_path, category, label):
    segs = AlignmentParser(_write_axe(tmp_path / "axe.txt",
                                      [("D", 300.0), ("C", 200.0, 150.0), ("D", 300.0)])).parse()
    rmin = get_preset(category).r_plan_min
    assert plan_radius_warnings(segs, get_preset(category)) == [
        f"Rayon en plan R=200 m < Rmin {rmin:g} m ({label}), PK 1+300 à 1+450"]


@pytest.mark.parametrize("category, label", LABELS.items())
def test_sight_distance_warning_names_the_preset(category, label):
    cfg = get_preset(category)
    v = VerticalAlignment([(0.0, 100.0), (500.0, 120.0), (1000.0, 100.0)],
                          min_summit=750.0, min_sag=500.0, max_radius=1500.0)
    d = SimpleNamespace(cfg=cfg, v_align=v, dense_pks=np.arange(0.0, 1000.5, 1.0))
    warns = sight_distance_warnings(d)
    assert warns and all(w.endswith(f"< {cfg.d_arret:g} m ({label})") for w in warns)


@pytest.mark.parametrize("category, label, ref", [
    ("CAT_1", "REFT CAT_1", "3000"), ("ICTAAL_L2", "ICTAAL L2", "6000"),
    ("ARP_R80", "ARP R80", "3000")])
def test_custom_value_compares_with_the_preset_and_names_it(category, label, ref):
    assert custom_value_warnings(get_preset(category)) == []
    cfg = get_preset(category)
    cfg.r_summit = 2500.0
    assert custom_value_warnings(cfg) == [f"Valeur personnalisée : r_summit = 2500 ({label} : {ref})"]


def test_reft_figures_on_another_preset_are_custom():
    cfg = get_preset("CAT_1")
    cfg.road_category = "ARP_R80"
    assert len(custom_value_warnings(cfg)) == 8


@pytest.mark.parametrize("category, standard", [
    ("CAT_2", "REFT"), ("ICTAAL_L1", "ICTAAL"), ("ARP_T100", "ARP")])
def test_edition_and_custom_labels_name_the_standard(monkeypatch, category, standard):
    assert edition_label(category) == f"{standard} — édition non confirmée"
    assert custom_label(category, 2) == f"Valeurs hors {standard} : 2"
    assert custom_label(category, 0) == ""
    monkeypatch.setattr(config, f"{standard}_EDITION", f"{standard} édition 2015")
    assert edition_label(category) == f"{standard} édition 2015"


@pytest.fixture(scope="module", params=["CAT_1", "ICTAAL_L1", "ARP_R80"])
def custom_outputs(request, tmp_path_factory, axe_path, terrain_path):
    cfg = get_preset(request.param)
    cfg.cartouche.company_name = "BET Test"
    cfg.cross_section_step_pk = 10
    cfg.r_summit = 2500.0
    return request.param, build_design(cfg, axe_path, terrain_path,
                                       tmp_path_factory.mktemp(request.param))


def test_outputs_name_the_standard_edition_and_custom_count(custom_outputs):
    category, out = custom_outputs
    standard = config.standard_of(category)
    for kind, text in _four_texts(out).items():
        assert f"{standard} — édition non confirmée" in text, kind
        assert f"Valeurs hors {standard} : 1" in text, kind
        assert "TO-CONFIRM" not in text, kind
    assert {a.dxf.layer for a in _cartouche_attribs(out["dxf"])
            if a.dxf.text.startswith(standard)} == {"CARTOUCHE"}


def test_cover_category_row_reads_preset_label_and_speed(custom_outputs):
    category, out = custom_outputs
    speed = get_preset(category).design_speed
    want = {"CAT_1": "REFT CAT_1", "ICTAAL_L1": "ICTAAL L1", "ARP_R80": "ARP R80"}[category]
    for kind in ("pdf_plan", "pdf_pt"):
        assert f"Catégorie {want}  ({speed:.0f} km/h)" in _cover_text(out[kind]), kind
