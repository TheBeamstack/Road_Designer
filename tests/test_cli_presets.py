# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
# SPDX-License-Identifier: LicenseRef-BCL-1.1
"""The CLI's --category accepts the nine presets (INVARIANTS § 20.3)."""
from __future__ import annotations

import pytest

from main import build_parser
from road_designer.config import PRESET_NAMES


def test_category_accepts_the_nine_presets():
    parser = build_parser()
    assert len(PRESET_NAMES) == 9
    for name in PRESET_NAMES:
        assert parser.parse_args(["--company", "X", "--category", name]).category == name


def test_category_refuses_an_unknown_name():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["--company", "X", "--category", "CAT_4"])
