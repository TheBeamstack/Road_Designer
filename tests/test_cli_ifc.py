# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
# SPDX-License-Identifier: LicenseRef-BCL-1.1
"""The CLI prints the IFC path beside the other outputs (INVARIANTS § 22.3)."""
from __future__ import annotations

from pathlib import Path

import main


def test_cli_prints_the_ifc_path(monkeypatch, capsys, tmp_path):
    out = {k: tmp_path / f"{k}.out" for k in ("dxf", "xlsx", "pdf_plan", "pdf_pt", "ifc")}
    monkeypatch.setattr(main, "build_design", lambda *a, **kw: {**out, "warnings": []})
    monkeypatch.setattr("sys.argv", ["main.py", "--company", "X", "--out", str(tmp_path)])
    main.main()
    lines = capsys.readouterr().out.splitlines()
    assert f"  IFC      : {out['ifc']}" in lines
    assert lines.index(f"  PDF PT   : {out['pdf_pt']}") + 1 == lines.index(f"  IFC      : {out['ifc']}")
    assert isinstance(out["ifc"], Path)
