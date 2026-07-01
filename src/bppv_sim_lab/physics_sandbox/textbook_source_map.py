"""Textbook source map for the BPPV foundation model.

This module records the typed/RAG textbook surfaces that should ground the
nonclinical BPPV base model before clinician-experience refinement is added.
It stores paths, chunk metadata, and model-component roles only. It does not
copy textbook body text, promote source-derived numeric parameters, or
authorize diagnosis, laterality, treatment, or patient-specific behavior.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from bppv_sim_lab.physics_sandbox.source_weighted_modeling import CORE_MODEL_COMPONENTS


TEXTBOOK_SOURCE_MAP_STATUS: Final[str] = "bppv_textbook_foundation_source_map_ready"
TEXTBOOK_SOURCE_MAP_DATE: Final[str] = "2026-06-08"

KOREAN_BPPV_TEXTBOOK_KEY: Final[str] = "korean_bppv_conquer_2024_typed_markdown"
VERTIGO_IMBALANCE_TEXTBOOK_KEY: Final[str] = "oxford_vertigo_imbalance_bppv_ch19"

BASE_TEXTBOOK_KEYS: Final[tuple[str, str]] = (
    KOREAN_BPPV_TEXTBOOK_KEY,
    VERTIGO_IMBALANCE_TEXTBOOK_KEY,
)

# Environment variable used to point the source map at a locally-available copy
# of the private (non-redistributable) BPPV source library. When unset, the
# library is expected as a sibling directory of the repository checkout, which
# matches the layout used by ``full_labyrinth_scanref_viewer_v1``.
SOURCE_LIBRARY_ROOT_ENV_VAR: Final[str] = "BPPV_SOURCE_LIBRARY_ROOT"


def _resolve_source_library_root() -> Path:
    override = os.environ.get(SOURCE_LIBRARY_ROOT_ENV_VAR)
    if override:
        return Path(override).expanduser()
    return Path(__file__).resolve().parents[4] / "bppv-source-library"


CANONICAL_SOURCE_LIBRARY_ROOT: Final[Path] = _resolve_source_library_root()
ACTIVE_TEXTBOOK_SURFACE_ROOT: Final[Path] = (
    CANONICAL_SOURCE_LIBRARY_ROOT / "active_textbook_surfaces"
)
KOREAN_BPPV_TEXTBOOK_ROOT: Final[Path] = (
    ACTIVE_TEXTBOOK_SURFACE_ROOT / KOREAN_BPPV_TEXTBOOK_KEY
)
KOREAN_BPPV_TEXTBOOK_OPENCLAW_MIRROR: Final[Path] = (
    ACTIVE_TEXTBOOK_SURFACE_ROOT / "korean_bppv_conquer_2024_openclaw_mirror"
)
KOREAN_BPPV_TEXTBOOK_CLINICAL_EXPERTS_MIRROR: Final[Path] = (
    ACTIVE_TEXTBOOK_SURFACE_ROOT / "korean_bppv_conquer_2024_clinical_experts_mirror"
)
KOREAN_BPPV_TEXTBOOK_PDF: Final[Path] = (
    CANONICAL_SOURCE_LIBRARY_ROOT
    / "downloads_bppv_conquer_pdf"
    / "이석증 정복하기 (2024).pdf"
)

VERTIGO_IMBALANCE_WIKI_CH19: Final[Path] = (
    ACTIVE_TEXTBOOK_SURFACE_ROOT
    / VERTIGO_IMBALANCE_TEXTBOOK_KEY
    / "ch19-benign-paroxysmal-positional-vertigo-a-guide-to-diagnosis-an.md"
)
VERTIGO_IMBALANCE_WORKSPACE_CH19: Final[Path] = (
    ACTIVE_TEXTBOOK_SURFACE_ROOT
    / "oxford_vertigo_imbalance_bppv_ch19_full_markdown"
    / "19_Benign_paroxysmal_positional_vertigo_A_guide_to_diagnosis_and_treatment_part1.md"
)
VERTIGO_IMBALANCE_CONTENT_ROOT: Final[Path] = (
    ACTIVE_TEXTBOOK_SURFACE_ROOT / "oxford_vertigo_imbalance_content_chunks"
)
VERTIGO_IMBALANCE_FIGURES_INDEX: Final[Path] = (
    ACTIVE_TEXTBOOK_SURFACE_ROOT
    / "oxford_vertigo_imbalance_figures_index"
    / "figures_index.json"
)
VERTIGO_IMBALANCE_PDF: Final[Path] = (
    CANONICAL_SOURCE_LIBRARY_ROOT
    / "downloads_vertigo_imbalance_pdf"
    / "Vertigo and Imbalance.pdf"
)

KOREAN_VERTIGO_QA_ROOT: Final[Path] = (
    ACTIVE_TEXTBOOK_SURFACE_ROOT / "korean_vertigo_qa_markdown"
)

TEXTBOOK_MODEL_COMPONENTS: Final[tuple[str, ...]] = (
    *CORE_MODEL_COMPONENTS,
    "posterior_single_canal_foundation",
    "horizontal_single_canal_foundation",
    "cupulolithiasis_solver_foundation",
    "multiple_canal_taxonomy",
    "central_mimic_boundary",
    "textbook_reference_spine",
    "source_calibration_guard",
)

TEXTBOOK_SOURCE_MAP_GUARDS: Final[tuple[str, ...]] = (
    "typed_markdown_preferred_over_pdf_ocr_for_korean_textbook",
    "textbook_chunk_metadata_only",
    "no_textbook_body_text_embedded",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "no_maneuver_instruction_generation",
    "no_diagnostic_laterality_output",
    "no_treatment_recommendation_output",
    "no_patient_specific_output",
    "clinician_experience_layer_deferred",
)

TEXTBOOK_FAIL_CLOSED_BOUNDARY: Final[dict[str, bool]] = {
    "textbook_body_text_embedded": False,
    "pdf_ocr_required_for_korean_textbook": False,
    "source_derived_numeric_parameters_promoted": False,
    "source_derived_geometry_promoted": False,
    "clinical_diagnosis_or_laterality_output_authorized": False,
    "treatment_recommendation_authorized": False,
    "patient_specific_workflow_authorized": False,
    "clinician_experience_layer_promoted": False,
}


@dataclass(frozen=True)
class TextbookSourceSurface:
    """One local textbook/RAG surface available for source mapping."""

    source_key: str
    book: str
    surface_kind: str
    path: Path
    expected_markdown_count: int | None
    source_role: str
    ingestion_priority: str

    def markdown_file_count(self) -> int | None:
        if not self.path.exists() or not self.path.is_dir():
            return None
        return sum(1 for item in self.path.rglob("*.md") if item.is_file())

    def as_dict(self) -> dict[str, object]:
        markdown_count = self.markdown_file_count()
        return {
            "source_key": self.source_key,
            "book": self.book,
            "surface_kind": self.surface_kind,
            "path": self.path.as_posix(),
            "exists": self.path.exists(),
            "expected_markdown_count": self.expected_markdown_count,
            "observed_markdown_count": markdown_count,
            "expected_markdown_count_matches": (
                markdown_count == self.expected_markdown_count
                if self.expected_markdown_count is not None
                else None
            ),
            "source_role": self.source_role,
            "ingestion_priority": self.ingestion_priority,
        }


@dataclass(frozen=True)
class TextbookModelAnchor:
    """One chunk/file anchor mapped to a foundation-model component."""

    anchor_id: str
    source_key: str
    component: str
    path: Path
    canal_scope: str
    model_role: str
    runtime_use: str = "foundation_context_only"
    promotion_status: str = "no_runtime_parameter_promotion"

    def validate(self) -> "TextbookModelAnchor":
        if self.source_key not in {surface.source_key for surface in TEXTBOOK_SOURCE_SURFACES}:
            raise ValueError(f"unknown source_key: {self.source_key}")
        if self.component not in TEXTBOOK_MODEL_COMPONENTS:
            raise ValueError(f"unknown component: {self.component}")
        if not self.anchor_id:
            raise ValueError("anchor_id must be present")
        if not self.path.exists():
            raise ValueError(f"anchor path does not exist: {self.path}")
        if self.runtime_use not in {
            "foundation_context_only",
            "future_reviewed_calibration_only",
            "boundary_context_only",
        }:
            raise ValueError("runtime_use must be known")
        if self.promotion_status != "no_runtime_parameter_promotion":
            raise ValueError("textbook anchors must not promote runtime parameters")
        return self

    def as_dict(self) -> dict[str, object]:
        metadata = _read_front_matter(self.path)
        return {
            "anchor_id": self.anchor_id,
            "source_key": self.source_key,
            "component": self.component,
            "path": self.path.as_posix(),
            "chunk_id": metadata.get("chunk_id"),
            "book": metadata.get("book"),
            "reference": metadata.get("reference"),
            "topic": metadata.get("topic"),
            "canal_scope": self.canal_scope,
            "model_role": self.model_role,
            "runtime_use": self.runtime_use,
            "promotion_status": self.promotion_status,
        }


TEXTBOOK_SOURCE_SURFACES: Final[tuple[TextbookSourceSurface, ...]] = (
    TextbookSourceSurface(
        KOREAN_BPPV_TEXTBOOK_KEY,
        "이석증 정복하기 (1판)",
        "typed_markdown_root",
        KOREAN_BPPV_TEXTBOOK_ROOT,
        162,
        "canonical_korean_bppv_textbook_foundation",
        "base_model_primary_textbook_surface",
    ),
    TextbookSourceSurface(
        "korean_bppv_conquer_2024_openclaw_mirror",
        "이석증 정복하기 (1판)",
        "typed_markdown_mirror_root",
        KOREAN_BPPV_TEXTBOOK_OPENCLAW_MIRROR,
        162,
        "mirror_for_navigation_only",
        "mirror_not_primary",
    ),
    TextbookSourceSurface(
        "korean_bppv_conquer_2024_clinical_experts_mirror",
        "이석증 정복하기 (1판)",
        "typed_markdown_mirror_root",
        KOREAN_BPPV_TEXTBOOK_CLINICAL_EXPERTS_MIRROR,
        162,
        "clinical_experts_mirror_for_navigation_only",
        "mirror_not_primary",
    ),
    TextbookSourceSurface(
        "korean_bppv_conquer_2024_pdf_image_reference",
        "이석증 정복하기 (2024 PDF)",
        "image_pdf_reference",
        KOREAN_BPPV_TEXTBOOK_PDF,
        None,
        "visual_original_reference_not_ocr_surface",
        "pdf_cross_check_only",
    ),
    TextbookSourceSurface(
        VERTIGO_IMBALANCE_TEXTBOOK_KEY,
        "Vertigo and Imbalance",
        "bppv_chapter_wiki_markdown",
        VERTIGO_IMBALANCE_WIKI_CH19,
        None,
        "english_bppv_textbook_foundation_summary",
        "base_model_primary_textbook_surface",
    ),
    TextbookSourceSurface(
        "oxford_vertigo_imbalance_bppv_ch19_full_markdown",
        "Vertigo and Imbalance",
        "bppv_chapter_full_markdown",
        VERTIGO_IMBALANCE_WORKSPACE_CH19,
        None,
        "english_bppv_textbook_full_chapter_reference",
        "source_detail_cross_check",
    ),
    TextbookSourceSurface(
        "oxford_vertigo_imbalance_content_chunks",
        "Oxford Textbook of Vertigo and Imbalance (2nd)",
        "typed_markdown_root",
        VERTIGO_IMBALANCE_CONTENT_ROOT,
        39,
        "vestibular_physiology_and_figure_context",
        "supporting_foundation_surface",
    ),
    TextbookSourceSurface(
        "oxford_vertigo_imbalance_figures_index",
        "Vertigo and Imbalance",
        "figures_index_json",
        VERTIGO_IMBALANCE_FIGURES_INDEX,
        None,
        "figure_caption_and_visual_anchor_index",
        "visualization_context_only",
    ),
    TextbookSourceSurface(
        "oxford_vertigo_imbalance_pdf_reference",
        "Vertigo and Imbalance PDF",
        "scanned_pdf_reference",
        VERTIGO_IMBALANCE_PDF,
        None,
        "scanned_original_reference",
        "pdf_cross_check_only",
    ),
    TextbookSourceSurface(
        "korean_vertigo_qa_markdown",
        "문답으로 정복하는 어지럼증",
        "qa_markdown_root",
        KOREAN_VERTIGO_QA_ROOT,
        312,
        "clinician_facing_explanation_support",
        "supplemental_not_base_model",
    ),
)


def _korean_chunk(file_name: str) -> Path:
    return KOREAN_BPPV_TEXTBOOK_ROOT / file_name


def _oxford_chunk(file_name: str) -> Path:
    return VERTIGO_IMBALANCE_CONTENT_ROOT / file_name


TEXTBOOK_MODEL_ANCHORS: Final[tuple[TextbookModelAnchor, ...]] = (
    TextbookModelAnchor(
        "korean_definition_mechanical_bppv",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "otoconium_particle_ensemble",
        _korean_chunk("content-06779.md"),
        "all_canals",
        "BPPV as otoconia-driven endolymph disturbance foundation",
    ),
    TextbookModelAnchor(
        "korean_otoconia_detachment_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "source_calibration_guard",
        _korean_chunk("content-06790.md"),
        "all_canals",
        "detachment and risk-factor context without patient-specific prediction",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_otoconia_morphology_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "otoconium_particle_ensemble",
        _korean_chunk("content-06793.md"),
        "all_canals",
        "otoconia morphology and aging context for future population modifiers",
    ),
    TextbookModelAnchor(
        "korean_canal_segment_anatomy",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "canal_geometry",
        _korean_chunk("content-06798.md"),
        "all_canals",
        "canal segment names and bottleneck context for educational geometry",
    ),
    TextbookModelAnchor(
        "korean_nystagmus_observation_surface",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "nystagmus_proxy",
        _korean_chunk("content-06801.md"),
        "all_canals",
        "Frenzel/VNG observation context without diagnostic output",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_central_mimic_alignment_boundary",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "central_mimic_boundary",
        _korean_chunk("content-06804.md"),
        "all_canals",
        "aligned versus misaligned positional nystagmus boundary",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_atypical_multiple_canal_priority_boundary",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "multiple_canal_taxonomy",
        _korean_chunk("content-06806.md"),
        "multiple_canal",
        "multi-canal hypothesis ordering and test reliability boundary",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_pscc_pathophysiology_foundation",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "posterior_single_canal_foundation",
        _korean_chunk("content-06809.md"),
        "posterior",
        "posterior-canal commonness, gravity-dependent particle motion, and cupula split",
    ),
    TextbookModelAnchor(
        "korean_pscc_dix_hallpike_mechanics",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "head_maneuver_timeline",
        _korean_chunk("content-06810-1.md"),
        "posterior",
        "Dix-Hallpike educational pose timeline and VOR-linked observation context",
    ),
    TextbookModelAnchor(
        "korean_pscc_dix_hallpike_flow_to_cupula",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "fluid_particle_coupling",
        _korean_chunk("content-06810-1.md"),
        "posterior",
        "posterior-canal particle motion to endolymph flow and cupula bending",
    ),
    TextbookModelAnchor(
        "korean_pscc_upbeat_torsional_proxy",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "nystagmus_proxy",
        _korean_chunk("content-06810-1.md"),
        "posterior",
        "posterior-canal educational nystagmus proxy context",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_pscc_criteria_and_bilateral_caution",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "posterior_single_canal_foundation",
        _korean_chunk("content-06811-2.md"),
        "posterior",
        "posterior-canal criteria, prevalence context, and bilateral caution",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_pscc_semont_timeline_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "head_maneuver_timeline",
        _korean_chunk("content-06816.md"),
        "posterior",
        "posterior-canal Semont timeline context for future educational maneuvers",
    ),
    TextbookModelAnchor(
        "korean_pscc_modified_epley_timeline_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "head_maneuver_timeline",
        _korean_chunk("content-06817.md"),
        "posterior",
        "modified Epley pose sequence context without treatment instruction output",
    ),
    TextbookModelAnchor(
        "korean_lscc_roll_test_foundation",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "horizontal_single_canal_foundation",
        _korean_chunk("content-06827.md"),
        "horizontal",
        "supine head-roll test as horizontal-canal educational fixture context",
    ),
    TextbookModelAnchor(
        "korean_lscc_roll_test_timeline",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "head_maneuver_timeline",
        _korean_chunk("content-06827.md"),
        "horizontal",
        "horizontal-canal diagnostic pose sequence context",
    ),
    TextbookModelAnchor(
        "korean_lscc_roll_test_nystagmus_proxy",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "nystagmus_proxy",
        _korean_chunk("content-06827.md"),
        "horizontal",
        "horizontal-canal educational nystagmus proxy context",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_lscc_roll_test_visualization_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "visualization_frames",
        _korean_chunk("content-06827.md"),
        "horizontal",
        "horizontal-canal positional-test visualization context",
    ),
    TextbookModelAnchor(
        "korean_lscc_bow_lean_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "horizontal_single_canal_foundation",
        _korean_chunk("content-06829.md"),
        "horizontal",
        "bow-and-lean adjunct context with uncertainty preserved",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_lscc_head_shaking_jam_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "fluid_particle_coupling",
        _korean_chunk("content-06832.md"),
        "horizontal",
        "horizontal-canal head-shaking and possible mechanical jam context",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_lscc_cupulolithiasis_subtype_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "cupulolithiasis_solver_foundation",
        _korean_chunk("content-06842.md"),
        "horizontal",
        "horizontal-canal cupulolithiasis frequency and subtype-complexity context",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_lscc_cupula_attached_utricle_side_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "cupulolithiasis_solver_foundation",
        _korean_chunk("content-06846.md"),
        "horizontal",
        "utricle-side cupula-adherent particle context without treatment instruction output",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_lscc_treatment_response_boundary",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "source_calibration_guard",
        _korean_chunk("content-06853.md"),
        "horizontal",
        "horizontal-canal subtype and response uncertainty boundary",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_bilateral_horizontal_boundary",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "multiple_canal_taxonomy",
        _korean_chunk("content-06857.md"),
        "horizontal_multiple",
        "bilateral horizontal-canal difficulty and sequential reassessment context",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_ac_cupulolithiasis_rarity_boundary",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "cupulolithiasis_solver_foundation",
        _korean_chunk("content-06872.md"),
        "anterior",
        "anterior-canal cupulolithiasis rarity and central-origin caution",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_light_heavy_cupula_mimic_boundary",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "central_mimic_boundary",
        _korean_chunk("content-06881.md"),
        "horizontal_mimic",
        "light/heavy cupula mimic boundary for persistent direction-changing positional nystagmus",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_intractable_cupulolithiasis_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "cupulolithiasis_solver_foundation",
        _korean_chunk("content-06902.md"),
        "all_canals",
        "intractable BPPV mechanism list including cupula-adherent otoconia",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_multiple_canal_treatment_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "multiple_canal_taxonomy",
        _korean_chunk("content-06867.md"),
        "multiple_canal",
        "multiple-canal treatment sequencing context without recommendation output",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "korean_bilateral_suspicion_context",
        KOREAN_BPPV_TEXTBOOK_KEY,
        "multiple_canal_taxonomy",
        _korean_chunk("content-06875.md"),
        "multiple_canal",
        "bilateral/multiple-canal suspicion context and posterior-horizontal emphasis",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "vertigo_ch19_bppv_mechanism_summary",
        VERTIGO_IMBALANCE_TEXTBOOK_KEY,
        "otoconium_particle_ensemble",
        VERTIGO_IMBALANCE_WIKI_CH19,
        "all_canals",
        "English textbook summary of otoconia, canalolithiasis, and cupulolithiasis",
    ),
    TextbookModelAnchor(
        "vertigo_ch19_cupulolithiasis_mechanism_context",
        VERTIGO_IMBALANCE_TEXTBOOK_KEY,
        "cupulolithiasis_solver_foundation",
        VERTIGO_IMBALANCE_WIKI_CH19,
        "all_canals",
        "English textbook cupula-adherent debris mechanism and sustained-response context",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "vertigo_ch19_bppv_reference_spine",
        "oxford_vertigo_imbalance_bppv_ch19_full_markdown",
        "textbook_reference_spine",
        VERTIGO_IMBALANCE_WORKSPACE_CH19,
        "all_canals",
        "chapter reference list for modeling paper spine and source reconciliation",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "oxford_biophysics_canal_mechanical_analogue",
        "oxford_vertigo_imbalance_content_chunks",
        "cupula_response",
        _oxford_chunk("content-10043-1.md"),
        "all_canals",
        "semicircular-canal mechanical analogue context for cupula response",
    ),
    TextbookModelAnchor(
        "oxford_otolith_mechanical_analogue",
        "oxford_vertigo_imbalance_content_chunks",
        "otoconium_particle_ensemble",
        _oxford_chunk("content-10044-2.md"),
        "otolith_organs",
        "otolith/otoconia mechanical analogue context",
    ),
    TextbookModelAnchor(
        "oxford_clinical_anatomy_otoconia_view",
        "oxford_vertigo_imbalance_content_chunks",
        "canal_geometry",
        _oxford_chunk("content-10072-2.md"),
        "horizontal",
        "horizontal canal, ampulla, utricular macula, and otoconia visual context",
    ),
    TextbookModelAnchor(
        "oxford_vor_nystagmus_direction_context",
        "oxford_vertigo_imbalance_content_chunks",
        "nystagmus_proxy",
        _oxford_chunk("content-10078-5.md"),
        "all_canals",
        "slow-phase/quick-phase convention and VOR observation context",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "oxford_posterior_bpv_vector_context",
        "oxford_vertigo_imbalance_content_chunks",
        "posterior_single_canal_foundation",
        _oxford_chunk("content-10080-6.md"),
        "posterior",
        "posterior-canal positional nystagmus vector-analysis context without numeric promotion",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "oxford_bppv_getting_up_differential_context",
        "oxford_vertigo_imbalance_content_chunks",
        "central_mimic_boundary",
        _oxford_chunk("content-10086.md"),
        "all_canals",
        "BPPV versus orthostatic/gait context for educational differential boundary",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "oxford_canals_combination_nystagmus_context",
        "oxford_vertigo_imbalance_content_chunks",
        "multiple_canal_taxonomy",
        _oxford_chunk("content-10088-2.md"),
        "multiple_canal",
        "single- and multi-canal nystagmus direction composition context",
        "boundary_context_only",
    ),
    TextbookModelAnchor(
        "oxford_positional_nystagmus_vog_context",
        "oxford_vertigo_imbalance_content_chunks",
        "visualization_frames",
        _oxford_chunk("content-10090-3.md"),
        "posterior",
        "bedside VOG/positional nystagmus visualization context",
    ),
)


def source_library_available() -> bool:
    """Return whether the private textbook source library is present locally.

    The textbook surfaces and anchors reference a non-redistributable source
    library that is not committed to this repository. Callers (and tests) use
    this guard to skip source-grounded work when the library is absent instead
    of failing on missing paths.
    """

    return ACTIVE_TEXTBOOK_SURFACE_ROOT.is_dir()


def build_textbook_foundation_source_map() -> dict[str, object]:
    """Build the textbook source map for the base BPPV model foundation."""

    anchors = tuple(anchor.validate() for anchor in TEXTBOOK_MODEL_ANCHORS)
    surfaces = tuple(surface.as_dict() for surface in TEXTBOOK_SOURCE_SURFACES)
    component_matrix = _build_component_matrix(anchors)
    surface_index = {surface["source_key"]: surface for surface in surfaces}
    return {
        "status": TEXTBOOK_SOURCE_MAP_STATUS,
        "source_map_date": TEXTBOOK_SOURCE_MAP_DATE,
        "base_textbook_keys": list(BASE_TEXTBOOK_KEYS),
        "source_surface_count": len(surfaces),
        "textbook_surfaces": surfaces,
        "canonical_ingestion_surfaces": [
            KOREAN_BPPV_TEXTBOOK_KEY,
            VERTIGO_IMBALANCE_TEXTBOOK_KEY,
        ],
        "korean_typed_markdown_count": surface_index[KOREAN_BPPV_TEXTBOOK_KEY][
            "observed_markdown_count"
        ],
        "vertigo_imbalance_content_chunk_count": surface_index[
            "oxford_vertigo_imbalance_content_chunks"
        ]["observed_markdown_count"],
        "anchor_count": len(anchors),
        "textbook_model_components": list(TEXTBOOK_MODEL_COMPONENTS),
        "component_matrix": component_matrix,
        "anchor_rows": [anchor.as_dict() for anchor in anchors],
        "absorption_policy": {
            "base_model_layer": "papers_plus_textbooks",
            "advanced_layer": "clinician_experience_deferred",
            "korean_textbook_pdf_role": "visual_original_reference_not_ocr_surface",
            "typed_markdown_role": "canonical_korean_textbook_extraction_surface",
            "textbook_body_text_storage": "not_embedded_in_repo_source_map",
        },
        "guards": list(TEXTBOOK_SOURCE_MAP_GUARDS),
        "fail_closed_boundary": TEXTBOOK_FAIL_CLOSED_BOUNDARY,
    }


def validate_textbook_foundation_source_map(report: dict[str, object]) -> list[str]:
    """Validate that the textbook map remains source-grounded and fail-closed."""

    errors: list[str] = []
    if report.get("status") != TEXTBOOK_SOURCE_MAP_STATUS:
        errors.append("unexpected status")
    if report.get("base_textbook_keys") != list(BASE_TEXTBOOK_KEYS):
        errors.append("base textbook keys changed")
    if report.get("korean_typed_markdown_count") != 162:
        errors.append("korean typed markdown count mismatch")
    if report.get("vertigo_imbalance_content_chunk_count") != 39:
        errors.append("vertigo content chunk count mismatch")

    fail_closed = report.get("fail_closed_boundary")
    if fail_closed != TEXTBOOK_FAIL_CLOSED_BOUNDARY:
        errors.append("fail-closed boundary changed")

    component_matrix = report.get("component_matrix")
    if not isinstance(component_matrix, dict):
        errors.append("component matrix missing")
    else:
        for component in TEXTBOOK_MODEL_COMPONENTS:
            component_row = component_matrix.get(component)
            if not isinstance(component_row, dict) or component_row.get("anchor_count", 0) < 1:
                errors.append(f"component missing anchors: {component}")

    anchor_rows = report.get("anchor_rows")
    if not isinstance(anchor_rows, list):
        errors.append("anchor rows missing")
    else:
        for row in anchor_rows:
            if not isinstance(row, dict):
                errors.append("anchor row is not a mapping")
                continue
            if row.get("promotion_status") != "no_runtime_parameter_promotion":
                errors.append(f"anchor promotes runtime parameter: {row.get('anchor_id')}")
            if "body_text" in row or "excerpt" in row:
                errors.append(f"anchor embeds body text: {row.get('anchor_id')}")
    return errors


def _build_component_matrix(
    anchors: tuple[TextbookModelAnchor, ...],
) -> dict[str, dict[str, object]]:
    matrix: dict[str, dict[str, object]] = {}
    for component in TEXTBOOK_MODEL_COMPONENTS:
        component_anchors = tuple(anchor for anchor in anchors if anchor.component == component)
        matrix[component] = {
            "anchor_count": len(component_anchors),
            "source_keys": sorted({anchor.source_key for anchor in component_anchors}),
            "canal_scopes": sorted({anchor.canal_scope for anchor in component_anchors}),
            "anchor_ids": [anchor.anchor_id for anchor in component_anchors],
            "runtime_uses": sorted({anchor.runtime_use for anchor in component_anchors}),
            "promotion_statuses": sorted(
                {anchor.promotion_status for anchor in component_anchors}
            ),
        }
    return matrix


def _read_front_matter(path: Path) -> dict[str, str]:
    if not path.exists() or not path.is_file():
        return {}
    metadata: dict[str, str] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return metadata
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        key, raw_value = line.split(":", 1)
        value = raw_value.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        metadata[key.strip()] = value
    return metadata
