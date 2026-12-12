# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""The chaussée catalogue and its structure from traffic and plateforme (INVARIANTS § 21.1, § 21.2)."""
from __future__ import annotations

from copy import deepcopy

import numpy as np
import pytest

from road_designer.chaussee import chaussee_warnings, cumulated_traffic, pavement_structure
from road_designer.config import (
    CHAUSSEE_EDITION, CHAUSSEE_TABLE, REFT_CAT_1, TO_CONFIRM, TRAFFIC_CLASSES, DesignConfig,
)
from road_designer.road_design import build_design

# § 21.1's table, verbatim.
SPEC_TABLE = {
    "TC1": ["4 EB + 15 GNA + 30 GNB", "4 EB + 15 GNA + 20 GNB", "4 EB + 15 GNA + 15 GNB", "4 EB + 15 GNA"],
    "TC2": ["5 EB + 20 GNA + 30 GNB", "5 EB + 20 GNA + 20 GNB", "5 EB + 20 GNA + 15 GNB", "5 EB + 20 GNA"],
    "TC3": ["6 EB + 20 GNA + 35 GNB", "6 EB + 20 GNA + 25 GNB", "6 EB + 20 GNA + 20 GNB", "6 EB + 25 GNA"],
    "TC4": ["6 EB + 12 GBB + 30 GNB", "6 EB + 12 GBB + 25 GNB", "6 EB + 12 GBB + 20 GNB", "6 EB + 12 GBB + 15 GNB"],
    "TC5": ["6 EB + 16 GBB + 30 GNB", "6 EB + 14 GBB + 25 GNB", "6 EB + 14 GBB + 20 GNB", "6 EB + 14 GBB + 15 GNB"],
    "TC6": ["8 EB + 18 GBB + 30 GNB", "8 EB + 16 GBB + 25 GNB", "8 EB + 16 GBB + 20 GNB", "8 EB + 16 GBB + 15 GNB"],
}


def _text(layers):
    return " + ".join(f"{e} {m}" for m, e in layers)


def test_catalogue_matches_spec_table_and_is_marked():
    assert CHAUSSEE_EDITION == TO_CONFIRM
    assert list(CHAUSSEE_TABLE) == list(SPEC_TABLE)
    for tc, row in SPEC_TABLE.items():
        assert list(CHAUSSEE_TABLE[tc]) == ["P1", "P2", "P3", "P4"]
        for pf, want in zip(["P1", "P2", "P3", "P4"], row):
            entry = CHAUSSEE_TABLE[tc][pf]
            assert entry["source"] == TO_CONFIRM
            assert _text(entry["value"]) == want


def test_traffic_class_bounds():
    assert {k: v["value"] for k, v in TRAFFIC_CLASSES.items()} == {
        "TC1": 0, "TC2": 0.3e6, "TC3": 1e6, "TC4": 3e6, "TC5": 6e6, "TC6": 12e6}
    assert all(v["source"] == TO_CONFIRM for v in TRAFFIC_CLASSES.values())


def test_defaults():
    cfg = DesignConfig()
    assert (cfg.pl_jour, cfg.classe_trafic, cfg.classe_plateforme) == (None, None, None)
    assert (cfg.taux_croissance, cfg.duree_vie) == (0.04, 20)


def test_300_pl_p2_defaults_is_tc4_43cm():
    s = pavement_structure(DesignConfig(pl_jour=300, classe_plateforme="P2"))
    assert s.classe_trafic == "TC4" and s.classe_plateforme == "P2"
    assert s.layers == (("EB", 6), ("GBB", 12), ("GNB", 25))
    assert s.total_cm == 43
    assert s.trafic_cumule == pytest.approx(365 * 300 * (1.04 ** 20 - 1) / 0.04)


def test_zero_growth_is_linear():
    assert cumulated_traffic(300, 0.0, 20) == 365 * 300 * 20
    # 2 190 000 PL with τ = 0 falls in TC3; the 4 % default lifts it to TC4.
    s = pavement_structure(DesignConfig(pl_jour=300, taux_croissance=0.0, classe_plateforme="P2"))
    assert s.trafic_cumule == 2_190_000 and s.classe_trafic == "TC3"


@pytest.mark.parametrize("n, tc", [(7300, "TC1"), (0.3e6 + 1, "TC2"), (1e6 + 1, "TC3"),
                                   (12e6 + 1, "TC6"), (12e6 - 1, "TC5")])
def test_class_is_highest_bound_reached(n, tc):
    cfg = DesignConfig(pl_jour=n / 7300, taux_croissance=0.0, classe_plateforme="P1")
    assert pavement_structure(cfg).classe_trafic == tc


def test_given_class_without_pl_jour():
    s = pavement_structure(DesignConfig(classe_trafic="TC6", classe_plateforme="P4"))
    assert s.classe_trafic == "TC6" and s.trafic_cumule is None and s.total_cm == 39
    assert chaussee_warnings(DesignConfig(classe_trafic="TC6", classe_plateforme="P4")) == []


def test_imposed_class_differing_from_computed_warns():
    cfg = DesignConfig(pl_jour=300, classe_trafic="TC3", classe_plateforme="P2")
    assert pavement_structure(cfg).classe_trafic == "TC3"
    assert chaussee_warnings(cfg) == [
        "Classe de trafic imposée TC3, calculée TC4 (300 PL/j, 4 %, 20 ans)"]
    cfg.classe_trafic = "TC4"
    assert chaussee_warnings(cfg) == []


def test_nothing_set_designs_nothing():
    assert pavement_structure(DesignConfig()) is None
    assert pavement_structure(DesignConfig(classe_plateforme="P2")) is None
    assert chaussee_warnings(DesignConfig()) == []


@pytest.mark.parametrize("kwargs, field", [
    ({"pl_jour": 300}, "classe_plateforme"),
    ({"pl_jour": 300, "classe_plateforme": "P5"}, "classe_plateforme"),
    ({"classe_trafic": "TC3"}, "classe_plateforme"),
    ({"classe_trafic": "TC7", "classe_plateforme": "P2"}, "classe_trafic"),
])
def test_bad_class_is_value_error_from_build_design(kwargs, field, axe_path, terrain_path, tmp_path):
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "X"
    for k, v in kwargs.items():
        setattr(cfg, k, v)
    accepted = "['P1', 'P2', 'P3', 'P4']" if field == "classe_plateforme" else str(list(TRAFFIC_CLASSES))
    with pytest.raises(ValueError, match=field) as err:
        build_design(cfg, axe_path, terrain_path, tmp_path)
    assert accepted in str(err.value)


_OUT_OF_RANGE = [
    ("pl_jour", -1.0, "pl_jour ≥ 0"),
    ("duree_vie", 0, "entier ≥ 1"),
    ("duree_vie", 2.5, "entier ≥ 1"),
    ("taux_croissance", -1.0, "taux_croissance > -1"),
]


@pytest.mark.parametrize("designed", [{"pl_jour": 300}, {"classe_trafic": "TC3"}])
@pytest.mark.parametrize("field, value, accepted", _OUT_OF_RANGE)
def test_out_of_range_traffic_input_is_value_error_from_build_design(
        field, value, accepted, designed, axe_path, terrain_path, tmp_path):
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "X"
    cfg.classe_plateforme = "P2"
    for k, v in {**designed, field: value}.items():
        setattr(cfg, k, v)
    with pytest.raises(ValueError, match=field) as err:
        build_design(cfg, axe_path, terrain_path, tmp_path)
    assert accepted in str(err.value)


@pytest.mark.parametrize("field, value", [(f, v) for f, v, _ in _OUT_OF_RANGE if f != "pl_jour"])
def test_out_of_range_traffic_input_is_ignored_without_a_structure(field, value):
    # A set pl_jour designs the structure, so only the other two can be out of range here.
    cfg = DesignConfig(classe_plateforme="P2", **{field: value})
    assert pavement_structure(cfg) is None and chaussee_warnings(cfg) == []


@pytest.fixture(scope="module")
def built(axe_path, terrain_path, tmp_path_factory):
    def run(**kwargs):
        cfg = deepcopy(REFT_CAT_1)
        cfg.cartouche.company_name = "X"
        for k, v in kwargs.items():
            setattr(cfg, k, v)
        return build_design(cfg, axe_path, terrain_path, tmp_path_factory.mktemp("b"),
                            return_design=True)["design"]
    return run


def test_build_design_sets_chaussee_and_warning(built):
    d = built(pl_jour=300, classe_trafic="TC3", classe_plateforme="P2")
    assert d.chaussee.classe_trafic == "TC3" and d.chaussee.total_cm == 51
    assert "Classe de trafic imposée TC3, calculée TC4 (300 PL/j, 4 %, 20 ans)" in d.tangent_warnings


def test_neither_field_set_changes_nothing(built, design):
    d = built()
    assert d.chaussee is None
    assert d.tangent_warnings == design.tangent_warnings
    assert [s.pk for s in d.sections] == [s.pk for s in design.sections]
    np.testing.assert_array_equal([(s.cut_area, s.fill_area) for s in d.sections],
                                  [(s.cut_area, s.fill_area) for s in design.sections])
    np.testing.assert_array_equal(d.cubatures.bruckner, design.cubatures.bruckner)
