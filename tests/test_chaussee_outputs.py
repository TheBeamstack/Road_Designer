# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""The XLSX, both PDF covers and every profil en travers name the chaussée structure (INVARIANTS § 21.3)."""
from __future__ import annotations

from copy import deepcopy

import ezdxf
import openpyxl
import pytest
from pypdf import PdfReader

from road_designer.chaussee import chaussee_label
from road_designer.config import REFT_CAT_1
from road_designer.road_design import build_design

LABEL = "Chaussée TC4 / P2 : 6 EB + 12 GBB + 25 GNB (43 cm)"
EDITION = "Catalogue chaussées — édition non confirmée"
SHEET = "Structure de chaussée"


def _build(tmp_path_factory, axe_path, terrain_path, name, **chaussee):
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "BET Test"
    cfg.cross_section_step_pk = 10
    for k, v in chaussee.items():
        setattr(cfg, k, v)
    return build_design(cfg, axe_path, terrain_path, tmp_path_factory.mktemp(name),
                        return_design=True)


@pytest.fixture(scope="module")
def designed(tmp_path_factory, axe_path, terrain_path):
    return _build(tmp_path_factory, axe_path, terrain_path, "chaussee",
                  pl_jour=300, classe_plateforme="P2")


@pytest.fixture(scope="module")
def plain(tmp_path_factory, axe_path, terrain_path):
    # A plateforme class alone designs nothing (§ 21.2).
    return _build(tmp_path_factory, axe_path, terrain_path, "plain", classe_plateforme="P2")


def _pt_texts(path):
    doc = ezdxf.readfile(path)
    return [e for lay in doc.layouts if lay.name.startswith("PT_") for e in lay.query("TEXT")]


def _cover_lines(path):
    return PdfReader(path).pages[0].extract_text().splitlines()


def test_label_helper():
    from road_designer.chaussee import PavementStructure
    s = PavementStructure("TC4", "P2", None, (("EB", 6), ("GBB", 12), ("GNB", 25)), 43)
    assert chaussee_label(s) == LABEL


def test_xlsx_sheet_rows(designed):
    ws = openpyxl.load_workbook(designed["xlsx"])[SHEET]
    rows = [tuple(v for v in r if v is not None) for r in ws.iter_rows(values_only=True)]
    n = round(365 * 300 * (1.04 ** 20 - 1) / 0.04)
    assert rows == [
        ("Couche", "Matériau", "Épaisseur (cm)"),
        (1, "EB", 6), (2, "GBB", 12), (3, "GNB", 25),
        ("Total", 43),
        (),
        ("Classe de trafic", "TC4"),
        ("Classe de plateforme", "P2"),
        ("pl_jour (PL/j)", 300),
        ("taux_croissance", 0.04),
        ("duree_vie (ans)", 20),
        ("N (PL cumulés)", n),
        ("Édition", EDITION),
    ]


def test_both_covers_carry_the_chaussee_row(designed):
    for kind in ("pdf_plan", "pdf_pt"):
        lines = _cover_lines(designed[kind])
        assert any(line.startswith("Chaussée") and LABEL in line for line in lines), kind
        assert any(EDITION in line for line in lines), kind


def test_every_pt_page_and_layout_shows_the_label(designed):
    sections = designed["design"].sections
    pages = PdfReader(designed["pdf_pt"]).pages[1:]
    assert len(pages) == len(sections)
    for page, sec in zip(pages, sections):
        assert LABEL in page.extract_text(), sec.pk
    texts = [e for e in _pt_texts(designed["dxf"]) if e.dxf.text == LABEL]
    assert len(texts) == len(sections)
    assert {e.dxf.layer for e in texts} == {"PT_TEXT"}


def test_nothing_appears_without_pl_jour_or_classe_trafic(plain):
    assert plain["design"].chaussee is None
    assert SHEET not in openpyxl.load_workbook(plain["xlsx"]).sheetnames
    for kind in ("pdf_plan", "pdf_pt"):
        lines = _cover_lines(plain[kind])
        assert not any("Chaussée" in line or EDITION in line for line in lines), kind
    for page in PdfReader(plain["pdf_pt"]).pages[1:]:
        assert "Chaussée" not in page.extract_text()
    assert not any("Chaussée" in e.dxf.text for e in _pt_texts(plain["dxf"]))
