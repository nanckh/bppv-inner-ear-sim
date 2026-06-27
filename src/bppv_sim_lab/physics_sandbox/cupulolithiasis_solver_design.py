"""Cupulolithiasis solver design packet.

Cupulolithiasis needs a separate model from the current canalolithiasis
particle-transport proxy. This module records the source-backed solver design
surface only. It does not create a runtime solver, source-derived parameters,
clinical diagnosis, laterality inference, treatment recommendation, or
patient-specific behavior.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from bppv_sim_lab.physics_sandbox.source_weighted_modeling import (
    build_source_weighted_modeling_report,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import (
    TEXTBOOK_FAIL_CLOSED_BOUNDARY,
    build_textbook_foundation_source_map,
    validate_textbook_foundation_source_map,
)


CUPULOLITHIASIS_SOLVER_DESIGN_STATUS: Final[str] = (
    "cupulolithiasis_solver_design_ready_nonclinical_review_packet"
)
CUPULOLITHIASIS_SOLVER_DESIGN_DATE: Final[str] = "2026-06-08"

CUPULOLITHIASIS_SOLVER_DESIGN_GUARDS: Final[tuple[str, ...]] = (
    "separate_solver_design_only",
    "canalolithiasis_runtime_not_reused_as_cupulolithiasis",
    "textbook_layer_required",
    "paper_modeling_layer_required",
    "clinician_experience_advanced_layer_required",
    "horizontal_cupulolithiasis_p0",
    "posterior_cupulolithiasis_p1",
    "anterior_cupulolithiasis_deferred",
    "cupula_adherent_particle_state_required",
    "sustained_deflection_state_required",
    "adaptation_or_fatigue_proxy_required",
    "canal_jam_boundary_required",
    "mimic_boundary_required",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "no_runtime_solver_created",
    "no_diagnostic_laterality_output",
    "no_treatment_recommendation_output",
    "no_patient_specific_output",
)

CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS: Final[tuple[str, ...]] = (
    "vertigo_ch19_bppv_mechanism_summary",
    "vertigo_ch19_cupulolithiasis_mechanism_context",
    "oxford_biophysics_canal_mechanical_analogue",
    "korean_lscc_cupulolithiasis_subtype_context",
    "korean_lscc_cupula_attached_utricle_side_context",
    "korean_lscc_head_shaking_jam_context",
    "korean_bilateral_horizontal_boundary",
    "korean_ac_cupulolithiasis_rarity_boundary",
    "korean_light_heavy_cupula_mimic_boundary",
    "korean_intractable_cupulolithiasis_context",
)

CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS: Final[tuple[str, ...]] = (
    "squires_2004_top_shelf",
    "house_honrubia_2003_theoretical_models",
    "hain_2005_clinical_implications",
    "rabbitt_2018_2019_scc_biomechanics",
    "rajguru_2005_horizontal_canal_biomechanics",
    "bhandari_2021_bppv_simulation",
)

CUPULOLITHIASIS_SOURCE_CARD_PAPER_ANCHORS: Final[tuple[dict[str, str], ...]] = (
    {
        "source_key": "von_brevern_2015_barany_diagnostic_criteria",
        "source_surface": "local_bppv_ocr_batch_014_source_cards_2026-06-03",
        "model_role": "diagnostic-taxonomy boundary for horizontal and posterior cupulolithiasis",
        "runtime_use": "boundary_context_only",
    },
    {
        "source_key": "imai_2011_apogeotropic_horizontal_canal_course",
        "source_surface": "local_bppv_ocr_batch_013_top40_visual_review_packet_2026-06-03",
        "model_role": "apogeotropic horizontal-canal natural-course context",
        "runtime_use": "boundary_context_only",
    },
    {
        "source_key": "parnes_robichaud_1997_unusual_prm_observations",
        "source_surface": "local_bppv_ocr_batch_013_top40_visual_review_packet_2026-06-03",
        "model_role": "historical mechanism framing for canalithiasis versus cupulolithiasis",
        "runtime_use": "boundary_context_only",
    },
)

CUPULOLITHIASIS_SOLVER_COMPONENTS: Final[tuple[str, ...]] = (
    "cupula_adherent_particle_load",
    "gravity_to_cupula_load_projection",
    "sustained_cupula_deflection_state",
    "adaptation_decay_proxy",
    "canal_jam_boundary_state",
    "persistent_nystagmus_proxy",
    "canal_specific_subtype_policy",
    "clinical_refinement_feature_layer",
    "mimic_exclusion_boundary",
)

CUPULOLITHIASIS_CANAL_PRIORITIES: Final[tuple[dict[str, object], ...]] = (
    {
        "canal_id": "horizontal",
        "priority": "p0",
        "reason": "most important first solver target because horizontal cupulolithiasis is common enough and clinically complex",
        "initial_scope": "apogeotropic_or_persistent_horizontal_positional_response_proxy",
    },
    {
        "canal_id": "posterior",
        "priority": "p1",
        "reason": "less common than posterior canalolithiasis but must be represented for persistent posterior positional response",
        "initial_scope": "posterior_cupulolithiasis_boundary_and_half_hallpike_context_only",
    },
    {
        "canal_id": "anterior",
        "priority": "p3",
        "reason": "rare and high central-mimic risk; keep deferred until horizontal and posterior behavior is stable",
        "initial_scope": "rarity_and_central_mimic_boundary_only",
    },
)

CUPULOLITHIASIS_CLINICAL_REFINEMENT_FEATURES: Final[tuple[dict[str, str], ...]] = (
    {
        "feature_key": "persistence_pattern",
        "model_role": "advanced calibration of sustained positional response versus paroxysmal decay",
        "promotion_status": "expert_layer_design_only",
    },
    {
        "feature_key": "latency_quality",
        "model_role": "advanced calibration of immediate versus delayed response pattern",
        "promotion_status": "expert_layer_design_only",
    },
    {
        "feature_key": "fatigability_or_adaptation_pattern",
        "model_role": "advanced calibration of persistent response that gradually adapts",
        "promotion_status": "expert_layer_design_only",
    },
    {
        "feature_key": "geotropic_apogeotropic_context",
        "model_role": "horizontal-canal subtype refinement without patient-side inference",
        "promotion_status": "expert_layer_design_only",
    },
    {
        "feature_key": "head_shaking_or_jam_context",
        "model_role": "advanced distinction among adherent debris, jam, and functional canal obstruction hypotheses",
        "promotion_status": "expert_layer_design_only",
    },
    {
        "feature_key": "refractory_or_recurrent_course_context",
        "model_role": "advanced refinement for intractable-course simulation states",
        "promotion_status": "expert_layer_design_only",
    },
    {
        "feature_key": "mimic_review_context",
        "model_role": "central, light-cupula, heavy-endolymph, and other mimic boundary review",
        "promotion_status": "expert_layer_design_only",
    },
)

CUPULOLITHIASIS_STATE_REQUIREMENTS: Final[tuple[dict[str, str], ...]] = (
    {
        "state_key": "adherent_particle_load_proxy",
        "component": "cupula_adherent_particle_load",
        "source_layer": "textbook_plus_papers",
        "runtime_status": "design_only",
    },
    {
        "state_key": "cupula_gravity_alignment_proxy",
        "component": "gravity_to_cupula_load_projection",
        "source_layer": "textbook_plus_papers",
        "runtime_status": "design_only",
    },
    {
        "state_key": "sustained_deflection_proxy",
        "component": "sustained_cupula_deflection_state",
        "source_layer": "textbook_plus_papers",
        "runtime_status": "design_only",
    },
    {
        "state_key": "adaptation_decay_proxy",
        "component": "adaptation_decay_proxy",
        "source_layer": "textbook_plus_clinician_experience",
        "runtime_status": "design_only",
    },
    {
        "state_key": "jam_or_obstruction_boundary_token",
        "component": "canal_jam_boundary_state",
        "source_layer": "textbook_plus_clinician_experience",
        "runtime_status": "design_only",
    },
    {
        "state_key": "persistent_nystagmus_proxy",
        "component": "persistent_nystagmus_proxy",
        "source_layer": "textbook_plus_papers_plus_clinician_experience",
        "runtime_status": "design_only",
    },
    {
        "state_key": "mimic_exclusion_boundary_token",
        "component": "mimic_exclusion_boundary",
        "source_layer": "textbook_plus_clinician_experience",
        "runtime_status": "design_only",
    },
)

CUPULOLITHIASIS_FAIL_CLOSED_BOUNDARY: Final[dict[str, bool]] = {
    **TEXTBOOK_FAIL_CLOSED_BOUNDARY,
    "cupulolithiasis_runtime_solver_created": False,
    "cupula_adherent_particle_dynamics_created": False,
    "source_derived_timing_or_duration_parameters_promoted": False,
    "clinical_experience_parameters_promoted": False,
    "patient_specific_inference_created": False,
    "diagnostic_or_laterality_output_created": False,
    "treatment_recommendation_output_created": False,
}


@dataclass(frozen=True)
class CupulolithiasisDesignLayer:
    """One design layer for the future cupulolithiasis solver."""

    layer_id: str
    role: str
    promotion_status: str
    required_items: tuple[str, ...]

    def validate(self) -> "CupulolithiasisDesignLayer":
        if self.layer_id not in {
            "textbook_foundation",
            "paper_modeling",
            "clinician_experience_refinement",
        }:
            raise ValueError("unknown cupulolithiasis design layer")
        if not self.role:
            raise ValueError("layer role must be present")
        if self.promotion_status not in {
            "base_model_context_only",
            "future_reviewed_solver_calibration_only",
            "advanced_refinement_design_only",
        }:
            raise ValueError("unknown layer promotion status")
        if not self.required_items:
            raise ValueError("design layer requires at least one item")
        return self

    def as_dict(self) -> dict[str, object]:
        return {
            "layer_id": self.layer_id,
            "role": self.role,
            "promotion_status": self.promotion_status,
            "required_items": list(self.required_items),
        }


DESIGN_LAYERS: Final[tuple[CupulolithiasisDesignLayer, ...]] = (
    CupulolithiasisDesignLayer(
        "textbook_foundation",
        "define accepted phenotype vocabulary, subtype boundaries, and mimic boundaries",
        "base_model_context_only",
        CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS,
    ),
    CupulolithiasisDesignLayer(
        "paper_modeling",
        "define mechanics hypotheses and future calibration candidates without importing values",
        "future_reviewed_solver_calibration_only",
        CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS,
    ),
    CupulolithiasisDesignLayer(
        "clinician_experience_refinement",
        "capture expert features needed for advanced behavior refinement after the base solver exists",
        "advanced_refinement_design_only",
        tuple(feature["feature_key"] for feature in CUPULOLITHIASIS_CLINICAL_REFINEMENT_FEATURES),
    ),
)


def build_cupulolithiasis_solver_design_report() -> dict[str, object]:
    """Build the source-backed design packet for a future cupulolithiasis solver."""

    textbook_map = build_textbook_foundation_source_map()
    textbook_errors = validate_textbook_foundation_source_map(textbook_map)
    if textbook_errors:
        raise ValueError("; ".join(textbook_errors))

    anchor_rows = _textbook_anchor_rows_by_id(textbook_map)
    missing_textbook_anchors = tuple(
        anchor_id
        for anchor_id in CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS
        if anchor_id not in anchor_rows
    )
    if missing_textbook_anchors:
        raise ValueError(f"missing cupulolithiasis textbook anchors: {missing_textbook_anchors}")

    source_report = build_source_weighted_modeling_report()
    weighted_sources = {
        str(source["source_key"]): source for source in source_report["weighted_sources"]
    }
    missing_weighted_sources = tuple(
        source_key
        for source_key in CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS
        if source_key not in weighted_sources
    )
    if missing_weighted_sources:
        raise ValueError(
            f"missing cupulolithiasis weighted paper sources: {missing_weighted_sources}"
        )

    layers = tuple(layer.validate() for layer in DESIGN_LAYERS)
    component_matrix = _build_component_matrix()
    return {
        "status": CUPULOLITHIASIS_SOLVER_DESIGN_STATUS,
        "design_date": CUPULOLITHIASIS_SOLVER_DESIGN_DATE,
        "solver_created": False,
        "runtime_promotion_status": "design_packet_only_runtime_not_promoted",
        "design_layers": [layer.as_dict() for layer in layers],
        "textbook_layer": {
            "source_map_status": textbook_map["status"],
            "anchor_ids": list(CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS),
            "anchors": [
                {
                    "anchor_id": anchor_id,
                    "source_key": anchor_rows[anchor_id]["source_key"],
                    "component": anchor_rows[anchor_id]["component"],
                    "canal_scope": anchor_rows[anchor_id]["canal_scope"],
                    "runtime_use": anchor_rows[anchor_id]["runtime_use"],
                    "promotion_status": anchor_rows[anchor_id]["promotion_status"],
                }
                for anchor_id in CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS
            ],
        },
        "paper_modeling_layer": {
            "source_weighted_modeling_status": source_report["status"],
            "weighted_source_keys": list(CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS),
            "weighted_sources": [
                {
                    "source_key": source_key,
                    "title": weighted_sources[source_key]["title"],
                    "year": weighted_sources[source_key]["year"],
                    "citation_count": weighted_sources[source_key]["citation_count"],
                    "weighted_priority": weighted_sources[source_key]["weighted_priority"],
                    "model_components": weighted_sources[source_key]["model_components"],
                    "runtime_use": "future_reviewed_solver_calibration_only",
                }
                for source_key in CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS
            ],
            "source_card_only_anchors": [
                dict(anchor) for anchor in CUPULOLITHIASIS_SOURCE_CARD_PAPER_ANCHORS
            ],
        },
        "clinician_experience_layer": {
            "layer_status": "advanced_refinement_design_only",
            "base_model_dependency": "papers_plus_textbooks_first",
            "clinical_features": [
                dict(feature) for feature in CUPULOLITHIASIS_CLINICAL_REFINEMENT_FEATURES
            ],
            "patient_specific_inference_created": False,
            "diagnostic_or_laterality_output_created": False,
            "treatment_recommendation_output_created": False,
        },
        "canal_priority_order": [
            dict(item) for item in CUPULOLITHIASIS_CANAL_PRIORITIES
        ],
        "solver_state_requirements": [
            dict(requirement) for requirement in CUPULOLITHIASIS_STATE_REQUIREMENTS
        ],
        "component_matrix": component_matrix,
        "next_runtime_gate": (
            "cupulolithiasis_horizontal_p0_state_schema_no_source_values_no_patient_output"
        ),
        "guard_results": list(CUPULOLITHIASIS_SOLVER_DESIGN_GUARDS),
        "fail_closed_boundary": dict(CUPULOLITHIASIS_FAIL_CLOSED_BOUNDARY),
    }


def validate_cupulolithiasis_solver_design_report(report: dict[str, object]) -> list[str]:
    """Validate that the cupulolithiasis design stays separated and fail-closed."""

    errors: list[str] = []
    if report.get("status") != CUPULOLITHIASIS_SOLVER_DESIGN_STATUS:
        errors.append("unexpected status")
    if report.get("solver_created") is not False:
        errors.append("solver must not be created in design packet")
    if report.get("guard_results") != list(CUPULOLITHIASIS_SOLVER_DESIGN_GUARDS):
        errors.append("guard results changed")
    if report.get("fail_closed_boundary") != CUPULOLITHIASIS_FAIL_CLOSED_BOUNDARY:
        errors.append("fail-closed boundary changed")

    layers = report.get("design_layers")
    if not isinstance(layers, list) or {layer.get("layer_id") for layer in layers if isinstance(layer, dict)} != {
        "textbook_foundation",
        "paper_modeling",
        "clinician_experience_refinement",
    }:
        errors.append("design layers are incomplete")

    clinician_layer = report.get("clinician_experience_layer")
    if not isinstance(clinician_layer, dict):
        errors.append("clinician experience layer missing")
    else:
        if clinician_layer.get("layer_status") != "advanced_refinement_design_only":
            errors.append("clinician layer must stay advanced-design only")
        for field in (
            "patient_specific_inference_created",
            "diagnostic_or_laterality_output_created",
            "treatment_recommendation_output_created",
        ):
            if clinician_layer.get(field) is not False:
                errors.append(f"clinician layer overpromotes {field}")

    component_matrix = report.get("component_matrix")
    if not isinstance(component_matrix, dict):
        errors.append("component matrix missing")
    else:
        for component in CUPULOLITHIASIS_SOLVER_COMPONENTS:
            row = component_matrix.get(component)
            if not isinstance(row, dict) or row.get("state_requirement_count", 0) < 1:
                errors.append(f"component missing state requirement: {component}")
    return errors


def _textbook_anchor_rows_by_id(textbook_map: dict[str, object]) -> dict[str, dict[str, object]]:
    rows = textbook_map.get("anchor_rows")
    if not isinstance(rows, list):
        raise ValueError("textbook source map anchor_rows must be a list")
    indexed: dict[str, dict[str, object]] = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("textbook anchor row must be a mapping")
        if row.get("promotion_status") != "no_runtime_parameter_promotion":
            raise ValueError("textbook anchor row promotes parameters")
        if "body_text" in row or "excerpt" in row:
            raise ValueError("textbook anchor row embeds source text")
        indexed[str(row["anchor_id"])] = row
    return indexed


def _build_component_matrix() -> dict[str, dict[str, object]]:
    matrix: dict[str, dict[str, object]] = {}
    for component in CUPULOLITHIASIS_SOLVER_COMPONENTS:
        requirements = tuple(
            requirement
            for requirement in CUPULOLITHIASIS_STATE_REQUIREMENTS
            if requirement["component"] == component
        )
        clinical_features = tuple(
            feature["feature_key"]
            for feature in CUPULOLITHIASIS_CLINICAL_REFINEMENT_FEATURES
            if component in {"clinical_refinement_feature_layer", "canal_specific_subtype_policy"}
        )
        if component == "canal_specific_subtype_policy":
            state_keys = ("horizontal_p0", "posterior_p1", "anterior_p3_deferred")
        elif component == "clinical_refinement_feature_layer":
            state_keys = clinical_features
        else:
            state_keys = tuple(requirement["state_key"] for requirement in requirements)
        matrix[component] = {
            "state_requirement_count": len(state_keys),
            "state_keys": list(state_keys),
            "textbook_anchor_ids": list(CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS),
            "weighted_paper_source_keys": list(CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS),
            "runtime_status": "design_only",
        }
    return matrix
