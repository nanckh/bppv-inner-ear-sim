from __future__ import annotations

import pytest

from bppv_sim_lab.physics_sandbox.cupulolithiasis_solver_design import (
    CUPULOLITHIASIS_SOLVER_COMPONENTS,
    CUPULOLITHIASIS_SOLVER_DESIGN_GUARDS,
    CUPULOLITHIASIS_SOLVER_DESIGN_STATUS,
    CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS,
    CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS,
    build_cupulolithiasis_solver_design_report,
    validate_cupulolithiasis_solver_design_report,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import (
    build_textbook_foundation_source_map,
    source_library_available,
)

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)

pytestmark = requires_source


def test_cupulolithiasis_solver_design_has_three_separated_layers() -> None:
    report = build_cupulolithiasis_solver_design_report()

    assert report["status"] == CUPULOLITHIASIS_SOLVER_DESIGN_STATUS
    assert report["design_date"] == "2026-06-08"
    assert report["solver_created"] is False
    assert report["runtime_promotion_status"] == "design_packet_only_runtime_not_promoted"
    assert validate_cupulolithiasis_solver_design_report(report) == []

    layers = {layer["layer_id"]: layer for layer in report["design_layers"]}
    assert set(layers) == {
        "textbook_foundation",
        "paper_modeling",
        "clinician_experience_refinement",
    }
    assert layers["textbook_foundation"]["promotion_status"] == "base_model_context_only"
    assert layers["paper_modeling"]["promotion_status"] == (
        "future_reviewed_solver_calibration_only"
    )
    assert layers["clinician_experience_refinement"]["promotion_status"] == (
        "advanced_refinement_design_only"
    )


def test_cupulolithiasis_design_uses_textbook_and_paper_anchors() -> None:
    report = build_cupulolithiasis_solver_design_report()
    textbook_layer = report["textbook_layer"]
    paper_layer = report["paper_modeling_layer"]

    assert textbook_layer["source_map_status"] == "bppv_textbook_foundation_source_map_ready"
    assert textbook_layer["anchor_ids"] == list(CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS)
    assert {
        "korean_lscc_cupulolithiasis_subtype_context",
        "korean_lscc_cupula_attached_utricle_side_context",
        "korean_lscc_head_shaking_jam_context",
        "korean_intractable_cupulolithiasis_context",
        "vertigo_ch19_cupulolithiasis_mechanism_context",
    } <= set(textbook_layer["anchor_ids"])
    for anchor in textbook_layer["anchors"]:
        assert anchor["promotion_status"] == "no_runtime_parameter_promotion"
        assert anchor["runtime_use"] in {
            "foundation_context_only",
            "future_reviewed_calibration_only",
            "boundary_context_only",
        }
        assert "body_text" not in anchor
        assert "excerpt" not in anchor

    assert paper_layer["weighted_source_keys"] == list(CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS)
    assert {
        "squires_2004_top_shelf",
        "house_honrubia_2003_theoretical_models",
        "hain_2005_clinical_implications",
        "rabbitt_2018_2019_scc_biomechanics",
        "rajguru_2005_horizontal_canal_biomechanics",
        "bhandari_2021_bppv_simulation",
    } == set(paper_layer["weighted_source_keys"])
    assert {anchor["source_key"] for anchor in paper_layer["source_card_only_anchors"]} == {
        "von_brevern_2015_barany_diagnostic_criteria",
        "imai_2011_apogeotropic_horizontal_canal_course",
        "parnes_robichaud_1997_unusual_prm_observations",
    }


def test_cupulolithiasis_design_prioritizes_horizontal_and_defers_anterior() -> None:
    report = build_cupulolithiasis_solver_design_report()

    priorities = {item["canal_id"]: item for item in report["canal_priority_order"]}
    assert priorities["horizontal"]["priority"] == "p0"
    assert priorities["posterior"]["priority"] == "p1"
    assert priorities["anterior"]["priority"] == "p3"
    assert "central" in priorities["anterior"]["reason"]
    assert report["next_runtime_gate"] == (
        "cupulolithiasis_horizontal_p0_state_schema_no_source_values_no_patient_output"
    )


def test_cupulolithiasis_design_records_clinician_experience_as_advanced_layer() -> None:
    report = build_cupulolithiasis_solver_design_report()
    clinician_layer = report["clinician_experience_layer"]

    assert clinician_layer["layer_status"] == "advanced_refinement_design_only"
    assert clinician_layer["base_model_dependency"] == "papers_plus_textbooks_first"
    feature_keys = {feature["feature_key"] for feature in clinician_layer["clinical_features"]}
    assert {
        "persistence_pattern",
        "latency_quality",
        "fatigability_or_adaptation_pattern",
        "geotropic_apogeotropic_context",
        "head_shaking_or_jam_context",
        "refractory_or_recurrent_course_context",
        "mimic_review_context",
    } <= feature_keys
    for feature in clinician_layer["clinical_features"]:
        assert feature["promotion_status"] == "expert_layer_design_only"

    assert clinician_layer["patient_specific_inference_created"] is False
    assert clinician_layer["diagnostic_or_laterality_output_created"] is False
    assert clinician_layer["treatment_recommendation_output_created"] is False


def test_cupulolithiasis_design_state_components_stay_design_only_and_fail_closed() -> None:
    report = build_cupulolithiasis_solver_design_report()

    assert report["guard_results"] == list(CUPULOLITHIASIS_SOLVER_DESIGN_GUARDS)
    assert set(report["component_matrix"]) == set(CUPULOLITHIASIS_SOLVER_COMPONENTS)
    for component, row in report["component_matrix"].items():
        assert row["state_requirement_count"] >= 1, component
        assert row["runtime_status"] == "design_only"
        assert row["textbook_anchor_ids"] == list(CUPULOLITHIASIS_TEXTBOOK_ANCHOR_IDS)
        assert row["weighted_paper_source_keys"] == list(
            CUPULOLITHIASIS_WEIGHTED_PAPER_SOURCE_KEYS
        )

    fail_closed = report["fail_closed_boundary"]
    assert fail_closed["cupulolithiasis_runtime_solver_created"] is False
    assert fail_closed["cupula_adherent_particle_dynamics_created"] is False
    assert fail_closed["source_derived_numeric_parameters_promoted"] is False
    assert fail_closed["source_derived_geometry_promoted"] is False
    assert fail_closed["clinical_experience_parameters_promoted"] is False
    assert fail_closed["patient_specific_inference_created"] is False
    assert fail_closed["diagnostic_or_laterality_output_created"] is False
    assert fail_closed["treatment_recommendation_output_created"] is False


def test_textbook_source_map_exposes_cupulolithiasis_solver_component() -> None:
    source_map = build_textbook_foundation_source_map()
    component_matrix = source_map["component_matrix"]

    assert "cupulolithiasis_solver_foundation" in source_map["textbook_model_components"]
    cupulo = component_matrix["cupulolithiasis_solver_foundation"]
    assert cupulo["anchor_count"] >= 5
    assert {
        "korean_lscc_cupulolithiasis_subtype_context",
        "korean_lscc_cupula_attached_utricle_side_context",
        "korean_ac_cupulolithiasis_rarity_boundary",
        "korean_intractable_cupulolithiasis_context",
        "vertigo_ch19_cupulolithiasis_mechanism_context",
    } <= set(cupulo["anchor_ids"])
    assert cupulo["promotion_statuses"] == ["no_runtime_parameter_promotion"]
