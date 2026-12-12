"""Design configuration for Road Designer V 1.0.

All design constants live here as a typed dataclass. **Never** introduce
module-level constants in business modules — accept a ``DesignConfig`` instead.

REFT presets cover Moroccan Recueil d'Études Techniques Fondamentales
categories 1 / 2 / 3. The default is REFT_CAT_1 (80-100 km/h rural main road).
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, Optional, Tuple


# ─────────────────────────────────────────────────────────────────────────────
# Sub-configs
# ─────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class SoftwareLink:
    """Public BeamStack software link shown in the Streamlit footer."""
    name: str
    url: str
    description: str = ""


@dataclass(frozen=True)
class BeamStackContact:
    """BeamStack contact details shown by the Streamlit UI."""
    email: str = "Askdaoudi@gmail.com"
    software_links: Tuple[SoftwareLink, ...] = (
        SoftwareLink(
            name="Gantt-Chart-Builder V1.0",
            url="https://gantt-chart-builder.streamlit.app/",
            description="Génération de gantt-chartt telechargeable interactive offline apartir de ficher excel.",
        ),
    )


@dataclass
class TypicalSection:
    """Cross-section description (chaussée + accotements + fossés + talus)."""
    chaussee_width: float = 7.0          # m, total width of paved lanes
    crown_slope: float = 0.025           # 2.5 % crown (devers normal)
    accotement_width: float = 1.5        # m, each side
    accotement_slope: float = 0.04       # 4 %
    ditch_depth: float = 0.5             # m
    ditch_width: float = 1.0             # m
    talus_deblai_h_v: float = 2.0 / 3.0  # H/V — cut slope (default 2H:3V)
    talus_remblai_h_v: float = 3.0 / 2.0 # H/V — fill slope (default 3H:2V)


@dataclass
class CartoucheInfo:
    """Title-block fields. Filled per project via UI or CLI.

    ``company_name`` is mandatory — it appears as a professional header
    on every PDF page. The build will refuse to start if it is empty.
    """
    company_name: str = ""        # MANDATORY — header on every PDF page
    projet: str = ""
    maitre_ouvrage: str = ""
    bet: str = ""
    designer: str = ""
    plan_n: str = ""
    indice: str = "A"
    date: str = ""
    echelle_h: str = "1/1000"
    echelle_v: str = "1/100"


# ─────────────────────────────────────────────────────────────────────────────
# Main DesignConfig
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class DesignConfig:
    """Top-level config. Built by REFT presets or by the Streamlit UI."""

    # ── REFT category & speed ────────────────────────────────────────────
    design_speed: float = 90.0           # km/h
    road_category: str = "CAT_1"         # any of PRESET_NAMES (§ 20.1)

    # ── Horizontal alignment ─────────────────────────────────────────────
    road_width: float = 7.0              # total carriageway width [m]
    profile_sampling: float = 1.0        # dense sampling step along axis [m]

    # ── Vertical alignment (ligne rouge) — REFT minima for active category
    r_summit: float = 3000.0             # R_MIN_SOMMET_NORMAL — CAT 1
    r_sag: float = 1500.0                # R_MIN_CUVETTE_NORMAL — CAT 1
    max_radius: float = 6000.0           # cap on chosen vertical curve radius
    max_pente: float = 6.0               # % — absolute max grade
    r_plan_min: float = 425.0            # m — min horizontal radius, CAT 1
                                         # (TO-CONFIRM, see REFT_TABLE)
    clothoid_mode: str = "file"          # "file" | "compute" (§ 18.2)
    clothoid_l_min: float = 68.0         # m — min clothoïde length, CAT 1
    devers_max: float = 0.07             # max dévers, fraction (§ 18.3)
    r_devers_min: float = 900.0          # m — below it the outside rises
    r_non_deverse: float = 1300.0        # m — at or above it the crown stays
                                         # (the four: TO-CONFIRM, see REFT_TABLE)
    d_arret: float = 130.0               # m — stopping sight distance (§ 19.2)
    h_oeil: float = 1.00                 # m — eye height above the projet
    h_obstacle: float = 0.15             # m — obstacle height above the projet
                                         # (the three: TO-CONFIRM, see REFT_TABLE)
    min_tangent_length: float = 120.0    # m — min distance between two PVIs
    min_straight_tangent: float = 50.0   # m — min STRAIGHT length between
                                         #     two adjacent vertical curve
                                         #     ends (new in V 1.0, bug C6)
    max_grade_change: float = 0.005      # 0.5 % — PVI creation threshold on
                                         #         smoothed TN
    vertical_band_ratio: float = 0.13    # ± vertical band for SLSQP, fraction
                                         # of TN amplitude (ex-"smothing_factor"
                                         # — renamed, bug C4)
    safety_factor: float = 0.95          # fraction of available tangent
                                         # usable by a vertical curve

    # ── Chaussée structure (§ 21.2) — designed only when pl_jour or classe_trafic is set
    pl_jour: Optional[float] = None      # PL/j, loaded direction, opening year
    taux_croissance: float = 0.04        # traffic growth, fraction (TO-CONFIRM)
    duree_vie: int = 20                  # service life, years (TO-CONFIRM)
    classe_trafic: Optional[str] = None  # TC1 … TC6; overrides the computed class
    classe_plateforme: Optional[str] = None  # P1 … P4

    # ── Drawing scales ───────────────────────────────────────────────────
    h_scale: float = 1.0                 # 1:1000 plan/profile horizontal
    v_scale: float = 10.0                # 1:100 profile vertical (×10 exag.)
    profile_gap_d: float = 100.0         # gap plan ↔ profile baseline [m]

    # ── Plan-view annotations ────────────────────────────────────────────
    cutting_line_length: float = 10.0
    annotation_offset: float = 15.0
    tick_length: float = 30.0
    tick_offset: float = 2.0
    arc_arrow_steps: int = 20
    arc_arrow_offset: float = 15.0
    straight_arrow_offset: float = 15.0
    # Multiplier applied to the profile-number bubble (radius + text height)
    # in both DXF modelspace and PDF plan pages. 1.5 = the BET-readable size
    # validated post V 1.0 launch.
    plan_bubble_scale: float = 1.5

    # ── Cubature / cross-section ─────────────────────────────────────────
    typical_section: TypicalSection = field(default_factory=TypicalSection)
    cross_section_step_pk: int = 1                 # every Nth station
    # ``cross_section_extent`` is the half-width sampled perpendicular to
    # the axis. ``None`` → 1.5 × road_width per side (total drawing width
    # = 3 × road_width), the BET convention for "vue en travers serrée".
    cross_section_extent: Optional[float] = None
    cross_section_scale_h: float = 100.0           # 1:100 H on PT sheets (DXF)
    cross_section_scale_v: float = 100.0           # 1:100 V on PT sheets (DXF)

    # ── Layout / paper ──────────────────────────────────────────────────
    sheet_length_pk: float = 500.0       # m per A1 sheet
    sheet_format: str = "A1"
    cartouche: CartoucheInfo = field(default_factory=CartoucheInfo)

    # ── Bruckner diagram (Step 5) ───────────────────────────────────────
    bruckner_row_height: float = 18.0    # vertical extent of the diagram [m]
    bruckner_v_scale: float = 0.002      # m³ → drawing unit (1 m³ = 0.002 m)
    devers_row_height: float = 12.0      # DXF dévers row, above the Bruckner [m] (§ 18.4)

    # ── PDF scales (user-configurable, one set per PDF) ─────────────────
    # Denominators of 1:N. ``None`` means "use current default behaviour".
    #
    # Plan PDF: defaults preserve the auto-fit-to-page rendering the user
    # already validated. Set to e.g. ``1000`` / ``100`` to force exact
    # scales (drawing then sized in mm at the requested ratio).
    pdf_plan_h_scale: Optional[int] = None
    pdf_plan_v_scale: Optional[int] = None
    #
    # Profils en travers: defaults to **H 1:100  V 1:25** — the standard
    # BET detail scale on A4 portrait. With ``extent = 1.5 × road_width``
    # (= 21 m total for a 7 m chaussée) the drawing fills the A4 width.
    # Vertical exaggeration ≈ ×4 emphasises cut/fill while keeping the
    # typical-section break points readable. If the data is too tall
    # for A4 at V 1:25, the renderer scales the V axis down to fit and
    # reports the actually-achieved V scale in the footer.
    # Override either field with ``None`` to fall back to auto-picking.
    pdf_pt_h_scale: Optional[int] = 100      # 1:100
    pdf_pt_v_scale: Optional[int] = 25      # 1:25

    # ── Output filenames ────────────────────────────────────────────────
    dxf_filename: str = "road_design.dxf"
    xlsx_filename: str = "tableau_profil_en_long.xlsx"
    pdf_plan_filename: str = "plan_par_sections.pdf"  # Step 9 — one page per
                                                      # sheet_length_pk window
    pdf_pt_filename: str = "profils_en_travers.pdf"   # Step 9 — one page per PT
    pdf_dpi: int = 200                                 # render quality

    # ── IFC (INVARIANTS § 22.1) ─────────────────────────────────────────
    ifc_filename: str = "road_design.ifc"
    ifc_origin_round: float = 1000.0   # local origin = PK0 rounded down, m
    ifc_crs: Optional[str] = None      # IfcProjectedCRS name; None → generic name

    def to_dict(self) -> Dict[str, Any]:
        """JSON-serialisable snapshot — used by the Streamlit UI to remember
        the last session and by tests to pin a config."""
        return asdict(self)


# ─────────────────────────────────────────────────────────────────────────────
# REFT presets (Moroccan Recueil d'Études Techniques Fondamentales)
#
# REFT_TABLE is the one home of every REFT figure (INVARIANTS § 17.1): each is
# {value, source}, the source naming the edition's table or article. An
# unconfirmed edition or source is the exact string TO_CONFIRM; the owner or a
# named engineer replaces it. Values match REFT "normal" minima (not absolute).
# r_plan_min is the ARP minimum absolu at each band's top speed, a placeholder,
# not a REFT citation (§ 17.2). clothoid_l_min is 6 · r_plan_min^0.4 (ICTAAL);
# devers_max, r_devers_min and r_non_deverse are the ARP R_dm and R_nd at each
# band's top speed — placeholders too (§ 18.2, § 18.3). d_arret is the ARP distance
# d'arrêt en alignement droit at each preset's design_speed, h_oeil and h_obstacle
# the ARP eye and obstacle heights — placeholders too (§ 19.2).
# ─────────────────────────────────────────────────────────────────────────────

TO_CONFIRM = "TO-CONFIRM"

REFT_EDITION: str = TO_CONFIRM

REFT_FIGURES: Tuple[str, ...] = (
    "design_speed",
    "r_summit",
    "r_sag",
    "max_pente",
    "min_tangent_length",
    "min_straight_tangent",
    "r_plan_min",
    "clothoid_l_min",
    "devers_max",
    "r_devers_min",
    "r_non_deverse",
    "d_arret",
    "h_oeil",
    "h_obstacle",
)


def _figures(**values: float) -> Dict[str, Dict[str, Any]]:
    return {name: {"value": values[name], "source": TO_CONFIRM} for name in REFT_FIGURES}


REFT_TABLE: Dict[str, Dict[str, Dict[str, Any]]] = {
    "CAT_1": _figures(design_speed=90.0, r_summit=3000.0, r_sag=1500.0, max_pente=6.0,
                      min_tangent_length=120.0, min_straight_tangent=50.0, r_plan_min=425.0,
                      clothoid_l_min=68.0, devers_max=0.07, r_devers_min=900.0,
                      r_non_deverse=1300.0, d_arret=130.0, h_oeil=1.00, h_obstacle=0.15),
    "CAT_2": _figures(design_speed=70.0, r_summit=1500.0, r_sag=1000.0, max_pente=7.0,
                      min_tangent_length=100.0, min_straight_tangent=50.0, r_plan_min=240.0,
                      clothoid_l_min=54.0, devers_max=0.07, r_devers_min=650.0,
                      r_non_deverse=900.0, d_arret=85.0, h_oeil=1.00, h_obstacle=0.15),
    "CAT_3": _figures(design_speed=50.0, r_summit=750.0, r_sag=500.0, max_pente=8.0,
                      min_tangent_length=80.0, min_straight_tangent=30.0, r_plan_min=120.0,
                      clothoid_l_min=41.0, devers_max=0.07, r_devers_min=450.0,
                      r_non_deverse=600.0, d_arret=50.0, h_oeil=1.00, h_obstacle=0.15),
}


# ─────────────────────────────────────────────────────────────────────────────
# ICTAAL and ARP presets (INVARIANTS § 20.1), in REFT_TABLE's shape. Every edition,
# source and value is a TO-CONFIRM placeholder recalled from the ICTAAL (Cerema, 2015)
# and the ARP (SETRA, 1994), not a checked citation. clothoid_l_min is
# 6 · r_plan_min^0.4 rounded; min_tangent_length and min_straight_tangent, which
# neither document sets, are the REFT category's of the nearest design_speed.
# ─────────────────────────────────────────────────────────────────────────────

ICTAAL_EDITION: str = TO_CONFIRM
ARP_EDITION: str = TO_CONFIRM

ICTAAL_TABLE: Dict[str, Dict[str, Dict[str, Any]]] = {
    "ICTAAL_L1": _figures(design_speed=130.0, r_summit=12500.0, r_sag=4200.0, max_pente=5.0,
                          min_tangent_length=120.0, min_straight_tangent=50.0, r_plan_min=600.0,
                          clothoid_l_min=78.0, devers_max=0.07, r_devers_min=1000.0,
                          r_non_deverse=1500.0, d_arret=260.0, h_oeil=1.00, h_obstacle=0.15),
    "ICTAAL_L2": _figures(design_speed=110.0, r_summit=6000.0, r_sag=3000.0, max_pente=6.0,
                          min_tangent_length=120.0, min_straight_tangent=50.0, r_plan_min=400.0,
                          clothoid_l_min=66.0, devers_max=0.07, r_devers_min=650.0,
                          r_non_deverse=1000.0, d_arret=190.0, h_oeil=1.00, h_obstacle=0.15),
}

ARP_TABLE: Dict[str, Dict[str, Dict[str, Any]]] = {
    "ARP_R60": _figures(design_speed=60.0, r_summit=1500.0, r_sag=1500.0, max_pente=7.0,
                        min_tangent_length=80.0, min_straight_tangent=30.0, r_plan_min=120.0,
                        clothoid_l_min=41.0, devers_max=0.07, r_devers_min=450.0,
                        r_non_deverse=600.0, d_arret=70.0, h_oeil=1.00, h_obstacle=0.15),
    "ARP_R80": _figures(design_speed=80.0, r_summit=3000.0, r_sag=2200.0, max_pente=6.0,
                        min_tangent_length=100.0, min_straight_tangent=50.0, r_plan_min=240.0,
                        clothoid_l_min=54.0, devers_max=0.07, r_devers_min=650.0,
                        r_non_deverse=900.0, d_arret=105.0, h_oeil=1.00, h_obstacle=0.15),
    "ARP_T80": _figures(design_speed=80.0, r_summit=4500.0, r_sag=2200.0, max_pente=6.0,
                        min_tangent_length=100.0, min_straight_tangent=50.0, r_plan_min=240.0,
                        clothoid_l_min=54.0, devers_max=0.07, r_devers_min=650.0,
                        r_non_deverse=900.0, d_arret=105.0, h_oeil=1.00, h_obstacle=0.15),
    "ARP_T100": _figures(design_speed=100.0, r_summit=10000.0, r_sag=3000.0, max_pente=5.0,
                         min_tangent_length=120.0, min_straight_tangent=50.0, r_plan_min=425.0,
                         clothoid_l_min=68.0, devers_max=0.07, r_devers_min=900.0,
                         r_non_deverse=1300.0, d_arret=160.0, h_oeil=1.00, h_obstacle=0.15),
}

# Standard → its table; the one place a preset name is resolved to its standard.
_STANDARD_TABLES: Dict[str, Dict[str, Dict[str, Dict[str, Any]]]] = {
    "REFT": REFT_TABLE,
    "ICTAAL": ICTAAL_TABLE,
    "ARP": ARP_TABLE,
}
PRESET_NAMES: Tuple[str, ...] = tuple(n for t in _STANDARD_TABLES.values() for n in t)


def standard_of(category: str) -> str:
    """The standard of a preset name: ``REFT``, ``ICTAAL`` or ``ARP`` (§ 20.1)."""
    for standard, table in _STANDARD_TABLES.items():
        if category in table:
            return standard
    raise ValueError(f"Unknown preset '{category}'. Choose from {list(PRESET_NAMES)}.")


def preset_label(category: str) -> str:
    """``REFT CAT_1``, ``ICTAAL L1``, ``ARP R80``, … (§ 20.1)."""
    standard = standard_of(category)
    if standard == "REFT":
        return f"REFT {category}"
    return f"{standard} {category[len(standard) + 1:]}"


def edition_label(category: str) -> str:
    """The edition of the preset's standard printed on outputs; never the bare TO_CONFIRM marker (§ 20.2)."""
    standard = standard_of(category)
    edition = {"REFT": REFT_EDITION, "ICTAAL": ICTAAL_EDITION, "ARP": ARP_EDITION}[standard].strip()
    if not edition or TO_CONFIRM in edition:
        return f"{standard} — édition non confirmée"
    return edition


def custom_label(category: str, count: int) -> str:
    """The custom-value line printed on outputs (§ 17.4, § 20.2); empty when no value is custom."""
    return f"Valeurs hors {standard_of(category)} : {count}" if count > 0 else ""


def _preset_from_table(category: str) -> DesignConfig:
    table = _STANDARD_TABLES[standard_of(category)]
    figures = {name: fig["value"] for name, fig in table[category].items()}
    return DesignConfig(road_category=category, **figures)


# ─────────────────────────────────────────────────────────────────────────────
# Chaussée catalogue (INVARIANTS § 21.1), in REFT_TABLE's shape. The edition, every
# source and every value is a TO-CONFIRM placeholder recalled from the Moroccan
# Catalogue des structures types de chaussées neuves (DRCR, 1995), not a checked
# citation. Layers are top-down (matériau, épaisseur en cm).
# ─────────────────────────────────────────────────────────────────────────────

CHAUSSEE_EDITION: str = TO_CONFIRM

# Lower bound of each class in cumulated PL.
TRAFFIC_CLASSES: Dict[str, Dict[str, Any]] = {
    name: {"value": bound, "source": TO_CONFIRM}
    for name, bound in (("TC1", 0.0), ("TC2", 0.3e6), ("TC3", 1e6),
                        ("TC4", 3e6), ("TC5", 6e6), ("TC6", 12e6))
}

PLATEFORME_CLASSES: Tuple[str, ...] = ("P1", "P2", "P3", "P4")


def _structures(*rows: Tuple[Tuple[str, int], ...]) -> Dict[str, Dict[str, Any]]:
    return {pf: {"value": layers, "source": TO_CONFIRM}
            for pf, layers in zip(PLATEFORME_CLASSES, rows)}


CHAUSSEE_TABLE: Dict[str, Dict[str, Dict[str, Any]]] = {
    "TC1": _structures((("EB", 4), ("GNA", 15), ("GNB", 30)), (("EB", 4), ("GNA", 15), ("GNB", 20)),
                       (("EB", 4), ("GNA", 15), ("GNB", 15)), (("EB", 4), ("GNA", 15))),
    "TC2": _structures((("EB", 5), ("GNA", 20), ("GNB", 30)), (("EB", 5), ("GNA", 20), ("GNB", 20)),
                       (("EB", 5), ("GNA", 20), ("GNB", 15)), (("EB", 5), ("GNA", 20))),
    "TC3": _structures((("EB", 6), ("GNA", 20), ("GNB", 35)), (("EB", 6), ("GNA", 20), ("GNB", 25)),
                       (("EB", 6), ("GNA", 20), ("GNB", 20)), (("EB", 6), ("GNA", 25))),
    "TC4": _structures((("EB", 6), ("GBB", 12), ("GNB", 30)), (("EB", 6), ("GBB", 12), ("GNB", 25)),
                       (("EB", 6), ("GBB", 12), ("GNB", 20)), (("EB", 6), ("GBB", 12), ("GNB", 15))),
    "TC5": _structures((("EB", 6), ("GBB", 16), ("GNB", 30)), (("EB", 6), ("GBB", 14), ("GNB", 25)),
                       (("EB", 6), ("GBB", 14), ("GNB", 20)), (("EB", 6), ("GBB", 14), ("GNB", 15))),
    "TC6": _structures((("EB", 8), ("GBB", 18), ("GNB", 30)), (("EB", 8), ("GBB", 16), ("GNB", 25)),
                       (("EB", 8), ("GBB", 16), ("GNB", 20)), (("EB", 8), ("GBB", 16), ("GNB", 15))),
}


REFT_CAT_1: DesignConfig = _preset_from_table("CAT_1")
REFT_CAT_2: DesignConfig = _preset_from_table("CAT_2")
REFT_CAT_3: DesignConfig = _preset_from_table("CAT_3")


def get_preset(name: str) -> DesignConfig:
    """A fresh copy of any of the nine presets (§ 17.1, § 20.1)."""
    standard_of(name)  # raises ValueError listing the nine
    return _preset_from_table(name)
