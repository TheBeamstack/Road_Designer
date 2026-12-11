# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
# SPDX-License-Identifier: LicenseRef-BCL-1.1
"""The CLI's chaussée flags reach the DesignConfig (INVARIANTS § 21.3)."""
from __future__ import annotations

import pytest

from main import build_parser, config_from_args


def test_chaussee_flags_reach_the_design_config():
    args = build_parser().parse_args([
        "--company", "X", "--pl-jour", "300",
        "--classe-trafic", "TC3", "--classe-plateforme", "P2",
    ])
    cfg = config_from_args(args)
    assert (cfg.pl_jour, cfg.classe_trafic, cfg.classe_plateforme) == (300.0, "TC3", "P2")


def test_omitted_chaussee_flags_leave_the_fields_unset():
    cfg = config_from_args(build_parser().parse_args(["--company", "X"]))
    assert (cfg.pl_jour, cfg.classe_trafic, cfg.classe_plateforme) == (None, None, None)


@pytest.mark.parametrize("flag, value", [("--classe-trafic", "TC7"), ("--classe-plateforme", "P5")])
def test_unknown_class_is_refused(flag, value):
    with pytest.raises(SystemExit):
        build_parser().parse_args(["--company", "X", flag, value])
