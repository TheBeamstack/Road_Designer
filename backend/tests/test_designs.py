"""End-to-end coverage of the /designs API: submit -> poll -> done, file
download, validation error on missing company_name, preview payload shape.

The full build (SLSQP + DXF/XLSX/PDF rendering) is expensive, so a single
job is built once per session (``done_job`` fixture) and reused across the
assertions below — same pattern as the engine suite's session-scoped
``design`` fixture in tests/conftest.py.
"""
from __future__ import annotations

import json
import time

import pytest


def _wait_until_finished(client, job_id: str, timeout: float = 240.0) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        body = client.get(f"/designs/{job_id}").json()
        if body["status"] in ("done", "error"):
            return body
        time.sleep(1.0)
    raise TimeoutError(f"job {job_id} did not finish within {timeout}s")


@pytest.fixture(scope="session")
def done_job(client, axe_path, terrain_path, valid_config_json) -> str:
    with open(axe_path, "rb") as af, open(terrain_path, "rb") as tf:
        resp = client.post(
            "/designs",
            files={
                "axe": ("sample_axe.txt", af, "text/plain"),
                "terrain": ("sample_terrain.csv", tf, "text/csv"),
            },
            data={"config": valid_config_json},
        )
    assert resp.status_code == 202, resp.text
    body = resp.json()
    assert body["status"] == "queued"
    job_id = body["job_id"]

    final = _wait_until_finished(client, job_id)
    assert final["status"] == "done", final
    return job_id


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_missing_company_name_is_rejected(client, axe_path, terrain_path):
    bad_config = json.dumps({
        "road_category": "CAT_1",
        "cartouche": {"company_name": "   "},
    })
    with open(axe_path, "rb") as af, open(terrain_path, "rb") as tf:
        resp = client.post(
            "/designs",
            files={"axe": ("a.txt", af, "text/plain"), "terrain": ("t.csv", tf, "text/csv")},
            data={"config": bad_config},
        )
    assert resp.status_code == 422


def test_no_terrain_and_no_synth_params_is_rejected(client, axe_path, valid_config_json):
    with open(axe_path, "rb") as af:
        resp = client.post(
            "/designs",
            files={"axe": ("a.txt", af, "text/plain")},
            data={"config": valid_config_json},
        )
    assert resp.status_code == 422


def test_unknown_job_id_404s(client):
    assert client.get("/designs/does-not-exist").status_code == 404
    assert client.get("/designs/does-not-exist/files/dxf").status_code == 404
    assert client.get("/designs/does-not-exist/preview").status_code == 404


def test_job_lifecycle_and_file_downloads(client, done_job):
    status = client.get(f"/designs/{done_job}").json()
    assert status["status"] == "done"
    assert status["files"] is not None
    assert status["error"] is None

    for kind, content_type_prefix in (
        ("dxf", None),
        ("xlsx", "application/vnd"),
        ("pdf_plan", "application/pdf"),
        ("pdf_pt", "application/pdf"),
        ("ifc", "application/x-step"),
    ):
        url = status["files"][kind]
        resp = client.get(url)
        assert resp.status_code == 200, (kind, resp.text)
        assert len(resp.content) > 0
        if content_type_prefix:
            assert resp.headers["content-type"].startswith(content_type_prefix)


def test_ifc_download_is_step(client, done_job):
    resp = client.get(f"/designs/{done_job}/files/ifc")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/x-step")
    assert resp.content.startswith(b"ISO-10303-21;")
    assert b"FILE_SCHEMA(('IFC4X3_ADD2'))" in resp.content


def test_unknown_file_kind_404s(client, done_job):
    assert client.get(f"/designs/{done_job}/files/nope").status_code == 404


def test_sample_axe_matches_bundled_file(client, axe_path):
    resp = client.get("/samples/axe")
    assert resp.status_code == 200
    assert resp.content == axe_path.read_bytes()


def test_sample_terrain_matches_bundled_file(client, terrain_path):
    resp = client.get("/samples/terrain")
    assert resp.status_code == 200
    assert resp.content == terrain_path.read_bytes()


def test_preview_payload_shape(client, done_job):
    resp = client.get(f"/designs/{done_job}/preview")
    assert resp.status_code == 200
    body = resp.json()

    assert set(body.keys()) == {"plan", "profile", "bruckner"}

    plan = body["plan"]
    assert set(plan.keys()) == {"axis", "edges_left", "edges_right"}
    assert len(plan["axis"]) > 0
    assert all(len(pt) == 2 for pt in plan["axis"][:5])

    profile = body["profile"]
    assert len(profile["pk"]) == len(profile["tn"]) == len(profile["projet"])
    assert len(profile["pk"]) > 0

    bruckner = body["bruckner"]
    assert len(bruckner["pk"]) == len(bruckner["m"])
    assert len(bruckner["pk"]) > 0


def test_status_reports_progress_fields(client, done_job):
    from backend.app import jobs
    from road_designer.config import REFT_CAT_1

    queued = jobs.create_job(REFT_CAT_1, b"", terrain_bytes=b"")
    body = client.get(f"/designs/{queued.id}").json()
    assert (body["stage"], body["page"], body["pages"]) == (None, None, None)

    body = client.get(f"/designs/{done_job}").json()
    assert body["stage"] == "PDF profils en travers"
    assert body["page"] == body["pages"] > 0


def test_r_plan_min_posted_reaches_the_plan_radius_warning(client, axe_path, terrain_path):
    config = json.dumps({
        "road_category": "CAT_1",
        "r_plan_min": 1000,
        "cartouche": {"company_name": "BeamStack Test"},
    })
    with open(axe_path, "rb") as af, open(terrain_path, "rb") as tf:
        resp = client.post(
            "/designs",
            files={"axe": ("a.txt", af, "text/plain"), "terrain": ("t.csv", tf, "text/csv")},
            data={"config": config},
        )
    assert resp.status_code == 202, resp.text
    final = _wait_until_finished(client, resp.json()["job_id"])
    assert final["status"] == "done", final
    assert any("Rmin 1000 m" in w for w in final["warnings"]), final["warnings"]


def test_omitted_r_plan_min_takes_the_category_preset(client, done_job):
    from backend.app import jobs
    from backend.app.schemas import DesignConfigIn
    from road_designer.config import REFT_TABLE

    # done_job's POST omits r_plan_min (valid_config_json, CAT_1).
    assert jobs.get_job(done_job).cfg.r_plan_min == REFT_TABLE["CAT_1"]["r_plan_min"]["value"]
    warnings = client.get(f"/designs/{done_job}").json()["warnings"]
    assert any("Rmin 425 m" in w for w in warnings), warnings
    for cat in ("CAT_2", "CAT_3"):
        cfg = DesignConfigIn.model_validate({
            "road_category": cat, "cartouche": {"company_name": "X"},
        }).to_design_config()
        assert cfg.r_plan_min == REFT_TABLE[cat]["r_plan_min"]["value"]


_SECTION_18_FIGURES = ("clothoid_l_min", "devers_max", "r_devers_min", "r_non_deverse")


def test_clothoid_mode_outside_file_compute_is_rejected(client, axe_path, terrain_path):
    config = json.dumps({
        "road_category": "CAT_1",
        "clothoid_mode": "auto",
        "cartouche": {"company_name": "BeamStack Test"},
    })
    with open(axe_path, "rb") as af, open(terrain_path, "rb") as tf:
        resp = client.post(
            "/designs",
            files={"axe": ("a.txt", af, "text/plain"), "terrain": ("t.csv", tf, "text/csv")},
            data={"config": config},
        )
    assert resp.status_code == 422, resp.text


def test_omitted_section_18_fields_take_the_engine_defaults():
    from backend.app.schemas import DesignConfigIn
    from road_designer.config import DesignConfig, get_preset

    assert DesignConfigIn.model_fields["clothoid_mode"].default == DesignConfig().clothoid_mode
    for cat in ("CAT_1", "CAT_2", "CAT_3"):
        cfg = DesignConfigIn.model_validate({
            "road_category": cat, "cartouche": {"company_name": "X"},
        }).to_design_config()
        preset = get_preset(cat)
        assert cfg.clothoid_mode == "file"
        for name in _SECTION_18_FIGURES:
            assert getattr(cfg, name) == getattr(preset, name), (cat, name)


def test_posted_section_18_fields_reach_the_design_config():
    from backend.app.schemas import DesignConfigIn

    posted = {"clothoid_l_min": 80.0, "devers_max": 0.06, "r_devers_min": 700.0,
              "r_non_deverse": 1100.0}
    cfg = DesignConfigIn.model_validate({
        "road_category": "CAT_2", "clothoid_mode": "compute",
        "cartouche": {"company_name": "X"}, **posted,
    }).to_design_config()
    assert cfg.clothoid_mode == "compute"
    assert {name: getattr(cfg, name) for name in posted} == posted


_SECTION_19_FIGURES = ("d_arret", "h_oeil", "h_obstacle")


def _cfg_build_design_receives(client, monkeypatch, axe_path, terrain_path, config: dict):
    """POSTs `config` and returns the DesignConfig the job hands to build_design."""
    from backend.app import jobs

    received = []

    def fake_build_design(cfg, *args, **kwargs):
        received.append(cfg)
        raise RuntimeError("captured")

    monkeypatch.setattr(jobs, "build_design", fake_build_design)
    with open(axe_path, "rb") as af, open(terrain_path, "rb") as tf:
        resp = client.post(
            "/designs",
            files={"axe": ("a.txt", af, "text/plain"), "terrain": ("t.csv", tf, "text/csv")},
            data={"config": json.dumps({"cartouche": {"company_name": "X"}, **config})},
        )
    assert resp.status_code == 202, resp.text
    final = _wait_until_finished(client, resp.json()["job_id"])
    assert final["status"] == "error", final
    assert len(received) == 1
    return received[0]


def test_posted_section_19_fields_reach_build_design(client, monkeypatch, axe_path, terrain_path):
    posted = {"d_arret": 160.0, "h_oeil": 1.10, "h_obstacle": 0.35}
    cfg = _cfg_build_design_receives(client, monkeypatch, axe_path, terrain_path,
                                     {"road_category": "CAT_2", **posted})
    assert {name: getattr(cfg, name) for name in posted} == posted


@pytest.mark.parametrize("cat", ["CAT_1", "CAT_2", "CAT_3"])
def test_omitted_section_19_fields_take_the_category_preset(
        client, monkeypatch, axe_path, terrain_path, cat):
    from backend.app.schemas import DesignConfigIn
    from road_designer.config import REFT_TABLE

    for name in _SECTION_19_FIGURES:
        assert DesignConfigIn.model_fields[name].default is None
    cfg = _cfg_build_design_receives(client, monkeypatch, axe_path, terrain_path,
                                     {"road_category": cat})
    for name in _SECTION_19_FIGURES:
        assert getattr(cfg, name) == REFT_TABLE[cat][name]["value"], (cat, name)


def test_road_category_admits_the_nine_presets():
    from typing import get_args

    from backend.app.schemas import RoadCategory
    from road_designer.config import PRESET_NAMES

    assert get_args(RoadCategory) == PRESET_NAMES


def test_arp_r80_reaches_build_design_with_its_preset_figures(
        client, monkeypatch, axe_path, terrain_path):
    from road_designer.config import ARP_TABLE, REFT_FIGURES

    cfg = _cfg_build_design_receives(client, monkeypatch, axe_path, terrain_path,
                                     {"road_category": "ARP_R80"})
    assert cfg.road_category == "ARP_R80"
    for name in REFT_FIGURES:
        assert getattr(cfg, name) == ARP_TABLE["ARP_R80"][name]["value"], name


_CHAUSSEE_FIELDS = ("pl_jour", "taux_croissance", "duree_vie", "classe_trafic", "classe_plateforme")


def test_chaussee_classes_admit_the_catalogue_classes():
    from typing import get_args

    from backend.app.schemas import ClassePlateforme, ClasseTrafic
    from road_designer.config import PLATEFORME_CLASSES, TRAFFIC_CLASSES

    assert get_args(ClasseTrafic) == tuple(TRAFFIC_CLASSES)
    assert get_args(ClassePlateforme) == PLATEFORME_CLASSES


def test_pl_jour_and_plateforme_reach_build_design(client, monkeypatch, axe_path, terrain_path):
    cfg = _cfg_build_design_receives(client, monkeypatch, axe_path, terrain_path,
                                     {"pl_jour": 300, "classe_plateforme": "P2"})
    assert (cfg.pl_jour, cfg.classe_plateforme, cfg.classe_trafic) == (300.0, "P2", None)


def test_omitted_chaussee_fields_take_the_engine_defaults():
    from backend.app.schemas import DesignConfigIn
    from road_designer.config import DesignConfig

    cfg = DesignConfigIn.model_validate({"cartouche": {"company_name": "X"}}).to_design_config()
    for name in _CHAUSSEE_FIELDS:
        assert getattr(cfg, name) == getattr(DesignConfig(), name), name


def test_posted_chaussee_fields_reach_the_design_config():
    from backend.app.schemas import DesignConfigIn

    posted = dict(pl_jour=450.0, taux_croissance=0.05, duree_vie=15,
                  classe_trafic="TC5", classe_plateforme="P3")
    cfg = DesignConfigIn.model_validate(
        dict(cartouche=dict(company_name="X"), **posted)).to_design_config()
    assert {name: getattr(cfg, name) for name in _CHAUSSEE_FIELDS} == posted


def test_duree_vie_zero_with_pl_jour_is_a_plain_422(client, axe_path, terrain_path):
    config = json.dumps({"cartouche": {"company_name": "X"}, "pl_jour": 300, "duree_vie": 0,
                         "classe_plateforme": "P2"})
    with open(axe_path, "rb") as af, open(terrain_path, "rb") as tf:
        resp = client.post(
            "/designs",
            files={"axe": ("a.txt", af, "text/plain"), "terrain": ("t.csv", tf, "text/csv")},
            data={"config": config},
        )
    assert resp.status_code == 422, resp.text
    [err] = resp.json()["detail"]
    assert set(err) == {"type", "loc", "msg"}
    assert "duree_vie" in err["msg"] and "entier ≥ 1" in err["msg"]


@pytest.mark.parametrize("field, value", [("pl_jour", -1), ("duree_vie", 0), ("taux_croissance", -1)])
def test_out_of_range_traffic_input_is_rejected_only_when_designed(field, value):
    from pydantic import ValidationError

    from backend.app.schemas import DesignConfigIn

    base = {"cartouche": {"company_name": "X"}, field: value}
    with pytest.raises(ValidationError, match=field):
        DesignConfigIn.model_validate({**base, "classe_trafic": "TC3"})
    if field != "pl_jour":  # a set pl_jour designs the structure
        DesignConfigIn.model_validate(base)


@pytest.mark.parametrize("field, value", [("classe_trafic", "TC7"), ("classe_plateforme", "P5")])
def test_unknown_chaussee_class_is_rejected(field, value):
    from pydantic import ValidationError

    from backend.app.schemas import DesignConfigIn

    with pytest.raises(ValidationError):
        DesignConfigIn.model_validate({"cartouche": {"company_name": "X"}, field: value})
