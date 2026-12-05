# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""The written XLSX, PDF covers and DXF cartouche name the REFT edition and the custom count (§ 17.4)."""
from __future__ import annotations

from copy import deepcopy

import ezdxf
import openpyxl
import pytest
from pypdf import PdfReader

from road_designer.config import REFT_CAT_1
from road_designer.road_design import build_design

EDITION = "REFT — édition non confirmée"
MARKER = "TO-CONFIRM"
CUSTOM = "Valeurs hors REFT"


def _xlsx_text(path) -> str:
    book = openpyxl.load_workbook(path, read_only=True)
    return "\n".join(str(v) for ws in book.worksheets
                     for row in ws.iter_rows(values_only=True) for v in row if v is not None)


def _cover_text(path) -> str:
    return PdfReader(path).pages[0].extract_text()


def _cartouche_attribs(path):
    doc = ezdxf.readfile(path)
    return [a for lay in doc.layouts if lay.name.startswith("PLAN_")
            for ref in lay.query("INSERT[name=='CARTOUCHE']") for a in ref.attribs]


def _dxf_text(path) -> str:
    doc = ezdxf.readfile(path)
    spaces = [*doc.layouts, *doc.blocks]
    texts = [e.dxf.text for sp in spaces for e in sp.query("TEXT ATTDEF")]
    texts += [e.text for sp in spaces for e in sp.query("MTEXT")]
    return "\n".join(texts + [a.dxf.text for a in _cartouche_attribs(path)])


def _build(tmp_path_factory, axe_path, terrain_path, name, r_summit):
    cfg = deepcopy(REFT_CAT_1)
    cfg.cartouche.company_name = "BET Test"
    cfg.cross_section_step_pk = 10
    cfg.r_summit = r_summit
    return build_design(cfg, axe_path, terrain_path, tmp_path_factory.mktemp(name))


@pytest.fixture(scope="module")
def preset_outputs(tmp_path_factory, axe_path, terrain_path):
    return _build(tmp_path_factory, axe_path, terrain_path, "preset", REFT_CAT_1.r_summit)


@pytest.fixture(scope="module")
def custom_outputs(tmp_path_factory, axe_path, terrain_path):
    return _build(tmp_path_factory, axe_path, terrain_path, "custom", 2500.0)


def _four_texts(out):
    return {
        "xlsx": _xlsx_text(out["xlsx"]),
        "pdf_plan": _cover_text(out["pdf_plan"]),
        "pdf_pt": _cover_text(out["pdf_pt"]),
        "dxf": "\n".join(a.dxf.text for a in _cartouche_attribs(out["dxf"])),
    }


def test_unconfirmed_edition_is_named_and_marker_never_printed(preset_outputs):
    for kind, text in _four_texts(preset_outputs).items():
        assert EDITION in text, kind
        assert MARKER not in text, kind
    assert MARKER not in _dxf_text(preset_outputs["dxf"])


def test_one_custom_value_is_counted_on_every_output(custom_outputs):
    for kind, text in _four_texts(custom_outputs).items():
        assert f"{CUSTOM} : 1" in text, kind


def test_no_custom_value_prints_no_count(preset_outputs):
    for kind, text in _four_texts(preset_outputs).items():
        assert CUSTOM not in text, kind


def test_cartouche_reft_text_is_on_cartouche_layer(custom_outputs):
    reft = [a for a in _cartouche_attribs(custom_outputs["dxf"])
            if a.dxf.text in (EDITION, f"{CUSTOM} : 1")]
    assert {a.dxf.text for a in reft} == {EDITION, f"{CUSTOM} : 1"}
    assert {a.dxf.layer for a in reft} == {"CARTOUCHE"}
