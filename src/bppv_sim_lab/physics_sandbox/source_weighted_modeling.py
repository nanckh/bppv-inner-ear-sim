"""Source-weighted BPPV modeling map.

This module ranks local BPPV sources for model-building roles. Citation counts
are treated as current, refreshable signals, not immutable truth. Recent
simulation papers get an explicit model-similarity signal so they can shape the
runtime even before they have had time to accumulate many citations.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import log10
from typing import Final


CITATION_SNAPSHOT_DATE: Final[str] = "2026-06-07"
CITATION_PROVIDER: Final[str] = "OpenAlex cited_by_count plus local/manual review"
MAX_CITATION_COUNT: Final[int] = 798

CORE_MODEL_COMPONENTS: Final[tuple[str, ...]] = (
    "otoconium_particle_ensemble",
    "canal_geometry",
    "head_maneuver_timeline",
    "fluid_particle_coupling",
    "cupula_response",
    "nystagmus_proxy",
    "visualization_frames",
)

SUPPORT_MODEL_COMPONENTS: Final[tuple[str, ...]] = (
    "clinical_boundary",
    "diagnostic_taxonomy",
    "observation_ai_interface",
    "outcome_context",
    "source_calibration_guard",
)

ALL_MODEL_COMPONENTS: Final[tuple[str, ...]] = CORE_MODEL_COMPONENTS + SUPPORT_MODEL_COMPONENTS

EVIDENCE_CLASS_SIGNAL: Final[dict[str, float]] = {
    "mechanistic_model": 1.0,
    "modern_3d_simulation": 0.98,
    "geometry_model": 0.94,
    "biomechanics_review": 0.90,
    "in_vitro_or_in_vivo_validation": 0.88,
    "pathology_substrate": 0.82,
    "clinical_guideline_or_criteria": 0.58,
    "ai_observation_model": 0.52,
    "clinical_outcome_context": 0.36,
}

COMPONENT_ROLE_DESCRIPTIONS: Final[dict[str, str]] = {
    "otoconium_particle_ensemble": "particle count, size-class, debris substrate, dispersion, and clumping context",
    "canal_geometry": "canal centerline, orientation, morphology, and region boundary context",
    "head_maneuver_timeline": "educational pose sequence and gravity-exposure phase context",
    "fluid_particle_coupling": "particle motion to endolymph flow and pressure coupling context",
    "cupula_response": "transcupular pressure to cupula displacement context",
    "nystagmus_proxy": "cupula or vestibular response to nonclinical observation proxy context",
    "visualization_frames": "simulator display, particle path, and frame-rendering context",
    "clinical_boundary": "language, safety, nonclinical scope, and overclaim guard context",
    "diagnostic_taxonomy": "diagnostic vocabulary and subtype taxonomy boundary context",
    "observation_ai_interface": "future observation-model interface context without diagnostic authorization",
    "outcome_context": "fatigue, recurrence, or response context without prediction authorization",
    "source_calibration_guard": "future reviewed source-calibration packet guard context",
}

COMPONENT_IMPLEMENTATION_LANES: Final[dict[str, str]] = {
    "otoconium_particle_ensemble": "runtime_core",
    "canal_geometry": "runtime_core",
    "head_maneuver_timeline": "runtime_core",
    "fluid_particle_coupling": "runtime_core",
    "cupula_response": "runtime_core",
    "nystagmus_proxy": "runtime_core",
    "visualization_frames": "runtime_core",
    "clinical_boundary": "support_boundary",
    "diagnostic_taxonomy": "support_boundary",
    "observation_ai_interface": "support_boundary",
    "outcome_context": "support_boundary",
    "source_calibration_guard": "support_boundary",
}


@dataclass(frozen=True)
class WeightedBppvSource:
    """One local or locally relevant source mapped to modeling components."""

    source_key: str
    title: str
    year: int
    citation_count: int | None
    citation_status: str
    evidence_class: str
    model_similarity: float
    model_components: tuple[str, ...]
    local_status: str
    doi: str | None = None
    openalex_id: str | None = None
    note: str = ""

    def validate(self) -> "WeightedBppvSource":
        if not self.source_key:
            raise ValueError("source_key must be present")
        if not self.title:
            raise ValueError("title must be present")
        if self.year < 1900:
            raise ValueError("year must be plausible")
        if self.citation_count is not None and self.citation_count < 0:
            raise ValueError("citation_count must be nonnegative")
        if self.citation_status not in {
            "verified_current_openalex",
            "manual_or_pending_openalex_match",
            "not_prioritized_for_citation_lookup",
        }:
            raise ValueError("citation_status is unknown")
        if self.evidence_class not in EVIDENCE_CLASS_SIGNAL:
            raise ValueError("evidence_class is unknown")
        _validate_unit_interval("model_similarity", self.model_similarity)
        if not self.model_components:
            raise ValueError("model_components must not be empty")
        for component in self.model_components:
            if component not in ALL_MODEL_COMPONENTS:
                raise ValueError(f"unknown model component: {component}")
        if not self.local_status:
            raise ValueError("local_status must be present")
        return self

    def citation_signal(self) -> float:
        if self.citation_count is None:
            return 0.0
        return round(log10(self.citation_count + 1) / log10(MAX_CITATION_COUNT + 1), 6)

    def recency_signal(self) -> float:
        if self.year >= 2024:
            return 1.0
        if self.year >= 2021:
            return 0.86
        if self.year >= 2017:
            return 0.68
        if self.year >= 2010:
            return 0.52
        return 0.38

    def evidence_signal(self) -> float:
        return EVIDENCE_CLASS_SIGNAL[self.evidence_class]

    def weighted_priority(self) -> float:
        """Combined priority for source-aware modeling, not clinical authority."""

        value = (
            self.citation_signal() * 0.40
            + self.model_similarity * 0.35
            + self.recency_signal() * 0.15
            + self.evidence_signal() * 0.10
        )
        return round(value, 6)

    def is_runtime_core_source(self) -> bool:
        return any(component in CORE_MODEL_COMPONENTS for component in self.model_components)

    def as_dict(self) -> dict[str, object]:
        return {
            "source_key": self.source_key,
            "title": self.title,
            "year": self.year,
            "citation_count": self.citation_count,
            "citation_status": self.citation_status,
            "citation_snapshot_date": CITATION_SNAPSHOT_DATE,
            "citation_provider": CITATION_PROVIDER,
            "citation_signal": self.citation_signal(),
            "recency_signal": self.recency_signal(),
            "evidence_class": self.evidence_class,
            "evidence_signal": self.evidence_signal(),
            "model_similarity": self.model_similarity,
            "weighted_priority": self.weighted_priority(),
            "model_components": list(self.model_components),
            "local_status": self.local_status,
            "doi": self.doi,
            "openalex_id": self.openalex_id,
            "note": self.note,
        }


@dataclass(frozen=True)
class SourceComponentMatrixRow:
    """One source-to-component modeling matrix row."""

    component: str
    source_key: str
    source_title: str
    year: int
    citation_count: int | None
    weighted_priority: float
    component_priority: float
    implementation_lane: str
    contribution_role: str
    calibration_status: str
    runtime_use: str

    def validate(self) -> "SourceComponentMatrixRow":
        if self.component not in ALL_MODEL_COMPONENTS:
            raise ValueError("unknown source-component matrix component")
        if not self.source_key:
            raise ValueError("source_key must be present")
        if not self.source_title:
            raise ValueError("source_title must be present")
        if self.year < 1900:
            raise ValueError("year must be plausible")
        if self.citation_count is not None and self.citation_count < 0:
            raise ValueError("citation_count must be nonnegative")
        _validate_unit_interval("weighted_priority", self.weighted_priority)
        _validate_unit_interval("component_priority", self.component_priority)
        if self.implementation_lane not in {"runtime_core", "support_boundary"}:
            raise ValueError("implementation_lane must be known")
        if not self.contribution_role:
            raise ValueError("contribution_role must be present")
        if self.calibration_status not in {
            "architecture_context_only",
            "candidate_for_future_reviewed_calibration",
            "boundary_context_only",
        }:
            raise ValueError("calibration_status must be known")
        if self.runtime_use not in {
            "active_synthetic_runtime_context",
            "future_reviewed_calibration_only",
            "nonruntime_boundary_only",
        }:
            raise ValueError("runtime_use must be known")
        return self

    def as_dict(self) -> dict[str, object]:
        return {
            "component": self.component,
            "source_key": self.source_key,
            "source_title": self.source_title,
            "year": self.year,
            "citation_count": self.citation_count,
            "weighted_priority": self.weighted_priority,
            "component_priority": self.component_priority,
            "implementation_lane": self.implementation_lane,
            "contribution_role": self.contribution_role,
            "calibration_status": self.calibration_status,
            "runtime_use": self.runtime_use,
        }


WEIGHTED_BPPV_SOURCES: Final[tuple[WeightedBppvSource, ...]] = (
    WeightedBppvSource(
        "bhattacharyya_2017_guideline",
        "Clinical Practice Guideline: Benign Paroxysmal Positional Vertigo (Update)",
        2017,
        798,
        "verified_current_openalex",
        "clinical_guideline_or_criteria",
        0.32,
        ("clinical_boundary", "source_calibration_guard"),
        "local_markdown_available",
        "https://doi.org/10.1177/0194599816689667",
        "https://openalex.org/W4293769421",
        "High-citation clinical boundary source; not a particle-fluid parameter source.",
    ),
    WeightedBppvSource(
        "von_brevern_2015_diagnostic_criteria",
        "Benign paroxysmal positional vertigo: Diagnostic criteria",
        2015,
        767,
        "verified_current_openalex",
        "clinical_guideline_or_criteria",
        0.34,
        ("diagnostic_taxonomy", "clinical_boundary", "source_calibration_guard"),
        "local_markdown_available",
        "https://doi.org/10.3233/ves-150553",
        "https://openalex.org/W2257747823",
        "High-citation diagnostic vocabulary source; blocks overclaiming, not solver calibration.",
    ),
    WeightedBppvSource(
        "parnes_1993_particle_repositioning",
        "Particle Repositioning Maneuver for Benign Paroxysmal Positional Vertigo",
        1993,
        245,
        "verified_current_openalex",
        "clinical_guideline_or_criteria",
        0.62,
        ("head_maneuver_timeline", "clinical_boundary"),
        "local_markdown_or_pdf_available",
        "https://doi.org/10.1177/000348949310200501",
        "https://openalex.org/W2162185036",
        "Historical maneuver and particle concept source; use as maneuver-context boundary.",
    ),
    WeightedBppvSource(
        "della_santina_2005_orientation",
        "Orientation of Human Semicircular Canals Measured by Three-Dimensional Multiplanar CT Reconstruction",
        2005,
        207,
        "verified_current_openalex",
        "geometry_model",
        0.88,
        ("canal_geometry", "head_maneuver_timeline", "source_calibration_guard"),
        "local_markdown_available",
        "https://doi.org/10.1007/s10162-005-0003-x",
        "https://openalex.org/W2027419975",
        "High-citation canal orientation source for future source-calibrated geometry.",
    ),
    WeightedBppvSource(
        "squires_2004_top_shelf",
        "A mathematical model for top-shelf vertigo: the role of sedimenting otoconia in BPPV",
        2004,
        126,
        "verified_current_openalex",
        "mechanistic_model",
        1.0,
        (
            "otoconium_particle_ensemble",
            "fluid_particle_coupling",
            "cupula_response",
            "nystagmus_proxy",
            "source_calibration_guard",
        ),
        "local_pdf_and_markdown_available",
        "https://doi.org/10.1016/j.jbiomech.2003.12.014",
        "https://openalex.org/W2062451155",
        "Core hydrodynamic blueprint for particle pressure, cupula displacement, and proxy eye response.",
    ),
    WeightedBppvSource(
        "house_honrubia_2003_theoretical_models",
        "Theoretical Models for the Mechanisms of Benign Paroxysmal Positional Vertigo",
        2003,
        107,
        "verified_current_openalex",
        "mechanistic_model",
        0.94,
        (
            "otoconium_particle_ensemble",
            "fluid_particle_coupling",
            "cupula_response",
            "nystagmus_proxy",
        ),
        "local_pdf_and_markdown_available",
        "https://doi.org/10.1159/000068998",
        "https://openalex.org/W2028113516",
        "Mechanism source for canalithiasis/cupulolithiasis and VOR-linked stimulus framing.",
    ),
    WeightedBppvSource(
        "bradshaw_2009_human_scc_geometry",
        "A Mathematical Model of Human Semicircular Canal Geometry",
        2009,
        105,
        "verified_current_openalex",
        "geometry_model",
        0.92,
        ("canal_geometry", "visualization_frames", "source_calibration_guard"),
        "local_markdown_available",
        "https://doi.org/10.1007/s10162-009-0195-6",
        "https://openalex.org/W2110125313",
        "Geometry model source for future centerline and morphology calibration.",
    ),
    WeightedBppvSource(
        "rajguru_2004_3d_biomechanical_model",
        "Three-Dimensional Biomechanical Model of Benign Paroxysmal Positional Vertigo",
        2004,
        93,
        "verified_current_openalex",
        "mechanistic_model",
        0.97,
        (
            "otoconium_particle_ensemble",
            "canal_geometry",
            "head_maneuver_timeline",
            "cupula_response",
            "nystagmus_proxy",
            "visualization_frames",
        ),
        "local_pdf_available",
        "https://doi.org/10.1023/b:abme.0000030259.41143.30",
        "https://openalex.org/W3022547947",
        "Core 3D biomechanical precedent for a multi-component BPPV simulator.",
    ),
    WeightedBppvSource(
        "rabbitt_2018_2019_scc_biomechanics",
        "Semicircular canal biomechanics in health and disease",
        2018,
        93,
        "verified_current_openalex",
        "biomechanics_review",
        0.86,
        ("canal_geometry", "cupula_response", "nystagmus_proxy", "source_calibration_guard"),
        "local_pdf_and_markdown_available",
        "https://doi.org/10.1152/jn.00708.2018",
        "https://openalex.org/W2903961386",
        "Review-level biomechanics context for canal morphology to sensory response.",
    ),
    WeightedBppvSource(
        "hain_2005_clinical_implications",
        "Clinical Implications of a Mathematical Model of Benign Paroxysmal Positional Vertigo",
        2005,
        81,
        "verified_current_openalex",
        "mechanistic_model",
        0.92,
        (
            "otoconium_particle_ensemble",
            "fluid_particle_coupling",
            "cupula_response",
            "nystagmus_proxy",
            "clinical_boundary",
        ),
        "local_pdf_and_markdown_available",
        "https://doi.org/10.1196/annals.1325.036",
        "https://openalex.org/W2082184040",
        "Clinical interpretation of the Squires model; useful for latency/duration concepts without clinical output.",
    ),
    WeightedBppvSource(
        "kao_parnes_chole_2016_otoconia_fragments",
        "Otoconia and otolithic membrane fragments within the posterior semicircular canal in benign paroxysmal positional vertigo",
        2016,
        81,
        "verified_current_openalex",
        "pathology_substrate",
        0.78,
        ("otoconium_particle_ensemble", "source_calibration_guard"),
        "local_markdown_available",
        "https://doi.org/10.1002/lary.26115",
        "https://openalex.org/W2530648208",
        "Substrate source for particle/debris plausibility and pathology constraints.",
    ),
    WeightedBppvSource(
        "obrist_2009_in_vitro_canalithiasis",
        "In vitro model of a semicircular canal: Design and validation of the model and its use for the study of canalithiasis",
        2009,
        51,
        "verified_current_openalex",
        "in_vitro_or_in_vivo_validation",
        0.84,
        ("fluid_particle_coupling", "cupula_response", "visualization_frames"),
        "local_pdf_and_markdown_available",
        "https://doi.org/10.1016/j.jbiomech.2009.11.027",
        "https://openalex.org/W2054062033",
        "Experimental model source for physical visualization and scaled canalithiasis behavior.",
    ),
    WeightedBppvSource(
        "quantitative_fatigue_2014_canalithiasis",
        "Quantitative analysis of benign paroxysmal positional vertigo fatigue under canalithiasis conditions",
        2014,
        48,
        "verified_current_openalex",
        "mechanistic_model",
        0.72,
        ("otoconium_particle_ensemble", "nystagmus_proxy", "outcome_context"),
        "local_pdf_available",
        "https://doi.org/10.1016/j.jbiomech.2014.03.019",
        "https://openalex.org/W1971636284",
        "Fatigue context source; do not use as clinical prediction without validation.",
    ),
    WeightedBppvSource(
        "rajguru_2005_horizontal_canal_biomechanics",
        "Biomechanics of horizontal canal benign paroxysmal positional vertigo",
        2005,
        45,
        "verified_current_openalex",
        "mechanistic_model",
        0.88,
        (
            "otoconium_particle_ensemble",
            "canal_geometry",
            "head_maneuver_timeline",
            "cupula_response",
            "nystagmus_proxy",
        ),
        "local_pdf_available",
        "https://doi.org/10.3233/ves-2005-15404",
        "https://openalex.org/W2142557857",
        "Horizontal-canal extension source for future multi-canal runtime scenarios.",
    ),
    WeightedBppvSource(
        "aran_tapia_2021_anterior_3d_simulations",
        "Diagnostic and Therapeutic Maneuvers for Anterior Canal BPPV Canalithiasis: Three-Dimensional Simulations",
        2021,
        41,
        "verified_current_openalex",
        "modern_3d_simulation",
        0.91,
        ("canal_geometry", "head_maneuver_timeline", "visualization_frames"),
        "related_local_modeling_family",
        "https://doi.org/10.3389/fneur.2021.740599",
        "https://openalex.org/W3207649290",
        "Recent 3D simulation family source; useful for canal variant expansion.",
    ),
    WeightedBppvSource(
        "rajguru_2007_afferent_canalithiasis",
        "Afferent Responses During Experimentally Induced Semicircular Canalithiasis",
        2007,
        39,
        "verified_current_openalex",
        "in_vitro_or_in_vivo_validation",
        0.76,
        ("fluid_particle_coupling", "cupula_response", "nystagmus_proxy"),
        "local_pdf_available",
        "https://doi.org/10.1152/jn.01152.2006",
        "https://openalex.org/W2093081961",
        "Validation context tying particle motion to canal afferent response.",
    ),
    WeightedBppvSource(
        "obrist_hegemann_2008_fluid_particle",
        "Fluid-particle dynamics in canalithiasis",
        2008,
        31,
        "verified_current_openalex",
        "mechanistic_model",
        0.95,
        ("fluid_particle_coupling", "cupula_response", "nystagmus_proxy"),
        "local_pdf_available",
        "https://doi.org/10.1098/rsif.2008.0047",
        "https://openalex.org/W2005654877",
        "Direct fluid-particle coupling source with dimensionless model language.",
    ),
    WeightedBppvSource(
        "bhandari_2021_bppv_simulation",
        "BPPV Simulation: A Powerful Tool to Understand and Optimize the Diagnostics and Treatment of all Possible Variants of BPPV",
        2021,
        28,
        "verified_current_openalex",
        "modern_3d_simulation",
        1.0,
        (
            "otoconium_particle_ensemble",
            "canal_geometry",
            "head_maneuver_timeline",
            "fluid_particle_coupling",
            "visualization_frames",
            "clinical_boundary",
        ),
        "local_pdf_available",
        "https://doi.org/10.3389/fneur.2021.632286",
        "https://openalex.org/W3150397407",
        "Closest product-shape reference for an educational simulator, despite moderate citation age.",
    ),
    WeightedBppvSource(
        "bhandari_2021_horizontal_3d_simulations",
        "Three-dimensional simulations of six treatment maneuvers for horizontal canal benign paroxysmal positional vertigo canalithiasis",
        2021,
        28,
        "verified_current_openalex",
        "modern_3d_simulation",
        0.88,
        ("canal_geometry", "head_maneuver_timeline", "visualization_frames"),
        "related_local_modeling_family",
        "https://doi.org/10.1111/ene.15044",
        "https://openalex.org/W3188834066",
        "Recent 3D simulation source for horizontal-canal maneuver scenario expansion.",
    ),
    WeightedBppvSource(
        "aran_tapia_2024_epley_simulations",
        "Numerical Simulations of the Epley Maneuver With Clinical Implications",
        2024,
        10,
        "verified_current_openalex",
        "modern_3d_simulation",
        1.0,
        (
            "otoconium_particle_ensemble",
            "canal_geometry",
            "head_maneuver_timeline",
            "fluid_particle_coupling",
            "visualization_frames",
            "source_calibration_guard",
        ),
        "local_markdown_available",
        "https://doi.org/10.1097/aud.0000000000001493",
        "https://openalex.org/W4392469104",
        "Very recent direct analog to the target runtime; high model-similarity compensates for low citation age.",
    ),
    WeightedBppvSource(
        "multimodal_dl_bppv_2024",
        "Multimodal deep learning-based diagnostic model for BPPV",
        2024,
        15,
        "verified_current_openalex",
        "ai_observation_model",
        0.48,
        ("observation_ai_interface", "clinical_boundary"),
        "local_pdf_available",
        "https://doi.org/10.1186/s12911-024-02438-x",
        "https://openalex.org/W4393043621",
        "Observation/AI interface source only; not a mechanistic runtime source.",
    ),
    WeightedBppvSource(
        "deep_learning_nystagmus_detection_2024",
        "Deep Learning-Based Nystagmus Detection for BPPV Diagnosis",
        2024,
        13,
        "verified_current_openalex",
        "ai_observation_model",
        0.52,
        ("observation_ai_interface", "nystagmus_proxy", "clinical_boundary"),
        "local_pdf_available",
        "https://doi.org/10.3390/s24113417",
        "https://openalex.org/W4399044145",
        "Useful future observation model reference; does not authorize diagnosis output.",
    ),
    WeightedBppvSource(
        "bhandari_2025_standardized_protocol",
        "Standardized BPPV protocol",
        2025,
        None,
        "manual_or_pending_openalex_match",
        "clinical_guideline_or_criteria",
        0.40,
        ("clinical_boundary", "diagnostic_taxonomy"),
        "local_markdown_available",
        None,
        None,
        "Recent local protocol source; citation signal pending and handled through recency/context.",
    ),
)


def build_source_weighted_modeling_report() -> dict[str, object]:
    """Build a sorted source-weighting report for modeling decisions."""

    sources = tuple(source.validate() for source in WEIGHTED_BPPV_SOURCES)
    sorted_sources = tuple(
        sorted(sources, key=lambda source: source.weighted_priority(), reverse=True)
    )
    runtime_core_sources = tuple(
        source for source in sorted_sources if source.is_runtime_core_source()
    )
    component_weights = _build_component_weights(sources)
    matrix_report = build_source_component_modeling_matrix_v02(sources)
    return {
        "status": "source_weighted_bppv_modeling_map_ready",
        "citation_snapshot_date": CITATION_SNAPSHOT_DATE,
        "citation_provider": CITATION_PROVIDER,
        "weighting_policy": {
            "citation_signal_weight": 0.40,
            "model_similarity_weight": 0.35,
            "recency_signal_weight": 0.15,
            "evidence_class_weight": 0.10,
            "recent_paper_policy": (
                "recent simulator-like papers receive model-similarity and recency credit "
                "so low citation age does not suppress them"
            ),
            "clinical_boundary_policy": (
                "high-citation guideline and diagnostic sources constrain vocabulary and "
                "safety boundaries but do not become particle-fluid parameters"
            ),
        },
        "core_model_components": list(CORE_MODEL_COMPONENTS),
        "support_model_components": list(SUPPORT_MODEL_COMPONENTS),
        "source_count": len(sources),
        "weighted_sources": [source.as_dict() for source in sorted_sources],
        "runtime_core_sources": [source.as_dict() for source in runtime_core_sources],
        "component_weights": component_weights,
        "source_component_matrix_v02": matrix_report,
        "fail_closed_boundary": {
            "source_derived_numeric_parameters_promoted": False,
            "source_derived_geometry_promoted": False,
            "clinical_diagnosis_or_laterality_output_authorized": False,
            "patient_specific_workflow_authorized": False,
            "citation_counts_are_refreshable_signals": True,
        },
    }


def build_source_component_modeling_matrix_v02(
    sources: tuple[WeightedBppvSource, ...] = WEIGHTED_BPPV_SOURCES,
) -> dict[str, object]:
    """Build explicit source-to-component rows for the BPPV model architecture."""

    validated_sources = tuple(source.validate() for source in sources)
    rows: list[SourceComponentMatrixRow] = []
    for source in validated_sources:
        for component in source.model_components:
            row = SourceComponentMatrixRow(
                component=component,
                source_key=source.source_key,
                source_title=source.title,
                year=source.year,
                citation_count=source.citation_count,
                weighted_priority=source.weighted_priority(),
                component_priority=_component_priority(source, component),
                implementation_lane=COMPONENT_IMPLEMENTATION_LANES[component],
                contribution_role=COMPONENT_ROLE_DESCRIPTIONS[component],
                calibration_status=_calibration_status_for(source, component),
                runtime_use=_runtime_use_for(source, component),
            ).validate()
            rows.append(row)
    sorted_rows = tuple(
        sorted(
            rows,
            key=lambda row: (row.implementation_lane == "runtime_core", row.component_priority),
            reverse=True,
        )
    )
    component_matrix = _group_matrix_rows_by_component(sorted_rows)
    return {
        "status": "source_component_modeling_matrix_v02_ready",
        "citation_snapshot_date": CITATION_SNAPSHOT_DATE,
        "row_count": len(sorted_rows),
        "core_component_count": len(CORE_MODEL_COMPONENTS),
        "support_component_count": len(SUPPORT_MODEL_COMPONENTS),
        "rows": [row.as_dict() for row in sorted_rows],
        "component_matrix": component_matrix,
        "runtime_core_top_rows": [
            row.as_dict()
            for row in sorted_rows
            if row.implementation_lane == "runtime_core"
        ][:12],
        "fail_closed_boundary": {
            "matrix_promotes_source_numeric_values": False,
            "matrix_promotes_source_derived_geometry": False,
            "matrix_promotes_clinical_output": False,
            "matrix_promotes_patient_specific_workflow": False,
        },
    }


def _build_component_weights(
    sources: tuple[WeightedBppvSource, ...],
) -> dict[str, dict[str, object]]:
    weights: dict[str, dict[str, object]] = {}
    for component in ALL_MODEL_COMPONENTS:
        component_sources = tuple(source for source in sources if component in source.model_components)
        total_weight = round(sum(source.weighted_priority() for source in component_sources), 6)
        top_sources = tuple(
            sorted(
                component_sources,
                key=lambda source: _component_priority(source, component),
                reverse=True,
            )[:5]
        )
        weights[component] = {
            "source_count": len(component_sources),
            "total_weight": total_weight,
            "top_source_keys": [source.source_key for source in top_sources],
        }
    return weights


def _group_matrix_rows_by_component(
    rows: tuple[SourceComponentMatrixRow, ...],
) -> dict[str, dict[str, object]]:
    matrix: dict[str, dict[str, object]] = {}
    for component in ALL_MODEL_COMPONENTS:
        component_rows = tuple(row for row in rows if row.component == component)
        matrix[component] = {
            "implementation_lane": COMPONENT_IMPLEMENTATION_LANES[component],
            "contribution_role": COMPONENT_ROLE_DESCRIPTIONS[component],
            "source_count": len(component_rows),
            "top_source_keys": [row.source_key for row in component_rows[:5]],
            "calibration_statuses": sorted({row.calibration_status for row in component_rows}),
            "runtime_uses": sorted({row.runtime_use for row in component_rows}),
        }
    return matrix


def _component_priority(source: WeightedBppvSource, component: str) -> float:
    if component in {"clinical_boundary", "diagnostic_taxonomy"}:
        value = (
            source.citation_signal() * 0.65
            + source.evidence_signal() * 0.20
            + source.recency_signal() * 0.10
            + source.model_similarity * 0.05
        )
        return round(value, 6)
    return source.weighted_priority()


def _calibration_status_for(source: WeightedBppvSource, component: str) -> str:
    if component in {"clinical_boundary", "diagnostic_taxonomy", "observation_ai_interface", "outcome_context"}:
        return "boundary_context_only"
    if component == "source_calibration_guard":
        return "candidate_for_future_reviewed_calibration"
    if source.evidence_class in {"mechanistic_model", "modern_3d_simulation", "geometry_model"}:
        return "candidate_for_future_reviewed_calibration"
    return "architecture_context_only"


def _runtime_use_for(source: WeightedBppvSource, component: str) -> str:
    if component in SUPPORT_MODEL_COMPONENTS and component != "source_calibration_guard":
        return "nonruntime_boundary_only"
    if _calibration_status_for(source, component) == "candidate_for_future_reviewed_calibration":
        return "future_reviewed_calibration_only"
    return "active_synthetic_runtime_context"


def _validate_unit_interval(name: str, value: float) -> None:
    if not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    if not 0.0 <= float(value) <= 1.0:
        raise ValueError(f"{name} must be between zero and one")
