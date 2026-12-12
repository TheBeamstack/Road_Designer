# SPDX-License-Identifier: LicenseRef-BCL-1.1
# SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
"""Chaussée structure from heavy traffic and plateforme class (INVARIANTS § 21.1, § 21.2)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

from .config import (
    CHAUSSEE_EDITION, CHAUSSEE_TABLE, PLATEFORME_CLASSES, TO_CONFIRM, TRAFFIC_CLASSES, DesignConfig,
)


@dataclass
class PavementStructure:
    classe_trafic: str
    classe_plateforme: str
    trafic_cumule: Optional[float]           # N, cumulated PL; None without pl_jour
    layers: Tuple[Tuple[str, int], ...]      # top-down (matériau, épaisseur en cm)
    total_cm: int


def cumulated_traffic(pl_jour: float, taux: float, duree: float) -> float:
    """N = 365 · pl_jour · ((1 + τ)^n − 1) / τ, and 365 · pl_jour · n at τ = 0."""
    if taux == 0:
        return 365.0 * pl_jour * duree
    return 365.0 * pl_jour * ((1.0 + taux) ** duree - 1.0) / taux


def traffic_class(n: float) -> str:
    """The highest class whose lower bound N reaches."""
    reached = [name for name, fig in TRAFFIC_CLASSES.items() if n >= fig["value"]]
    return reached[-1] if reached else next(iter(TRAFFIC_CLASSES))


def _num(x: float) -> str:
    return f"{round(x, 2):g}".replace(".", ",")


def check_traffic_inputs(cfg: DesignConfig) -> None:
    """Raise ValueError naming the field and its range for an out-of-range traffic input (§ 21.2)."""
    if cfg.pl_jour is not None and not cfg.pl_jour >= 0:
        raise ValueError(f"pl_jour = {cfg.pl_jour} hors plage ; valeurs acceptées : pl_jour ≥ 0")
    d = cfg.duree_vie
    if isinstance(d, bool) or not isinstance(d, (int, float)) or not float(d).is_integer() or d < 1:
        raise ValueError(f"duree_vie = {d} hors plage ; valeurs acceptées : entier ≥ 1")
    if not cfg.taux_croissance > -1:
        raise ValueError(f"taux_croissance = {cfg.taux_croissance} hors plage ; "
                         f"valeurs acceptées : taux_croissance > -1")


def _resolve(cfg: DesignConfig) -> Tuple[Optional[str], Optional[float], List[str]]:
    """(computed class or None, N or None, warnings); raises ValueError on an unknown class or
    an out-of-range traffic input."""
    if cfg.classe_trafic is not None and cfg.classe_trafic not in TRAFFIC_CLASSES:
        raise ValueError(f"classe_trafic '{cfg.classe_trafic}' inconnue ; "
                         f"valeurs acceptées : {list(TRAFFIC_CLASSES)}")
    if cfg.classe_plateforme not in PLATEFORME_CLASSES:
        given = "absente" if cfg.classe_plateforme is None else f"'{cfg.classe_plateforme}' inconnue"
        raise ValueError(f"classe_plateforme {given} ; valeurs acceptées : {list(PLATEFORME_CLASSES)}")
    check_traffic_inputs(cfg)
    if cfg.pl_jour is None:
        return None, None, []
    n = cumulated_traffic(cfg.pl_jour, cfg.taux_croissance, cfg.duree_vie)
    computed = traffic_class(n)
    warnings = []
    if cfg.classe_trafic is not None and cfg.classe_trafic != computed:
        warnings.append(
            f"Classe de trafic imposée {cfg.classe_trafic}, calculée {computed} "
            f"({_num(cfg.pl_jour)} PL/j, {_num(cfg.taux_croissance * 100)} %, "
            f"{_num(cfg.duree_vie)} ans)")
    return computed, n, warnings


def pavement_structure(cfg: DesignConfig) -> Optional[PavementStructure]:
    """The catalogue structure, or None with neither pl_jour nor classe_trafic set."""
    if cfg.pl_jour is None and cfg.classe_trafic is None:
        return None
    computed, n, _ = _resolve(cfg)
    tc = cfg.classe_trafic or computed
    layers = tuple(CHAUSSEE_TABLE[tc][cfg.classe_plateforme]["value"])
    return PavementStructure(classe_trafic=tc, classe_plateforme=cfg.classe_plateforme,
                             trafic_cumule=n, layers=layers,
                             total_cm=sum(e for _, e in layers))


def chaussee_warnings(cfg: DesignConfig) -> List[str]:
    """The § 21.2 imposed-vs-computed traffic class warning, if any."""
    if cfg.pl_jour is None and cfg.classe_trafic is None:
        return []
    return _resolve(cfg)[2]


def chaussee_label(structure: PavementStructure) -> str:
    """``Chaussée TC4 / P2 : 6 EB + 12 GBB + 25 GNB (43 cm)`` (§ 21.3)."""
    layers = " + ".join(f"{e} {m}" for m, e in structure.layers)
    return (f"Chaussée {structure.classe_trafic} / {structure.classe_plateforme} : "
            f"{layers} ({structure.total_cm} cm)")


def chaussee_edition_label() -> str:
    """The catalogue edition printed on outputs; never the bare TO_CONFIRM marker (§ 21.1)."""
    edition = CHAUSSEE_EDITION.strip()
    if not edition or TO_CONFIRM in edition:
        return "Catalogue chaussées — édition non confirmée"
    return edition
