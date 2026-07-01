from __future__ import annotations

import pytest

from bppv_sim_lab.physics_sandbox.source_weighted_modeling import CORE_MODEL_COMPONENTS
from bppv_sim_lab.physics_sandbox.textbook_source_map import (
    BASE_TEXTBOOK_KEYS,
    CANONICAL_SOURCE_LIBRARY_ROOT,
    KOREAN_BPPV_TEXTBOOK_KEY,
    TEXTBOOK_FAIL_CLOSED_BOUNDARY,
    TEXTBOOK_MODEL_COMPONENTS,
    VERTIGO_IMBALANCE_TEXTBOOK_KEY,
    build_textbook_foundation_source_map,
    source_library_available,
    validate_textbook_foundation_source_map,
)

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)

pytestmark = requires_source


def test_textbook_foundation_source_map_locates_canonical_surfaces() -> None:
    report = build_textbook_foundation_source_map()

    assert report["status"] == "bppv_textbook_foundation_source_map_ready"
    assert report["source_map_date"] == "2026-06-08"
    assert report["base_textbook_keys"] == list(BASE_TEXTBOOK_KEYS)
    assert report["canonical_ingestion_surfaces"] == [
        KOREAN_BPPV_TEXTBOOK_KEY,
        VERTIGO_IMBALANCE_TEXTBOOK_KEY,
    ]
    assert validate_textbook_foundation_source_map(report) == []

    surfaces = {surface["source_key"]: surface for surface in report["textbook_surfaces"]}
    korean = surfaces[KOREAN_BPPV_TEXTBOOK_KEY]
    vertigo = surfaces[VERTIGO_IMBALANCE_TEXTBOOK_KEY]
    korean_pdf = surfaces["korean_bppv_conquer_2024_pdf_image_reference"]

    assert korean["surface_kind"] == "typed_markdown_root"
    assert str(korean["path"]).startswith(str(CANONICAL_SOURCE_LIBRARY_ROOT))
    assert korean["observed_markdown_count"] == 162
    assert korean["expected_markdown_count_matches"] is True
    assert korean["ingestion_priority"] == "base_model_primary_textbook_surface"

    assert vertigo["surface_kind"] == "bppv_chapter_wiki_markdown"
    assert str(vertigo["path"]).startswith(str(CANONICAL_SOURCE_LIBRARY_ROOT))
    assert vertigo["exists"] is True
    assert vertigo["ingestion_priority"] == "base_model_primary_textbook_surface"

    assert korean_pdf["surface_kind"] == "image_pdf_reference"
    assert str(korean_pdf["path"]).startswith(str(CANONICAL_SOURCE_LIBRARY_ROOT))
    assert korean_pdf["source_role"] == "visual_original_reference_not_ocr_surface"
    assert korean_pdf["ingestion_priority"] == "pdf_cross_check_only"


def test_textbook_source_map_records_typed_markdown_mirrors_and_support_surfaces() -> None:
    report = build_textbook_foundation_source_map()
    surfaces = {surface["source_key"]: surface for surface in report["textbook_surfaces"]}

    assert surfaces["korean_bppv_conquer_2024_openclaw_mirror"][
        "observed_markdown_count"
    ] == 162
    assert surfaces["korean_bppv_conquer_2024_clinical_experts_mirror"][
        "observed_markdown_count"
    ] == 162
    assert surfaces["oxford_vertigo_imbalance_content_chunks"][
        "observed_markdown_count"
    ] == 39
    assert surfaces["korean_vertigo_qa_markdown"]["observed_markdown_count"] == 312

    assert report["absorption_policy"] == {
        "base_model_layer": "papers_plus_textbooks",
        "advanced_layer": "clinician_experience_deferred",
        "korean_textbook_pdf_role": "visual_original_reference_not_ocr_surface",
        "typed_markdown_role": "canonical_korean_textbook_extraction_surface",
        "textbook_body_text_storage": "not_embedded_in_repo_source_map",
    }


def test_textbook_component_matrix_covers_runtime_and_bppv_foundation_components() -> None:
    report = build_textbook_foundation_source_map()
    component_matrix = report["component_matrix"]

    assert report["textbook_model_components"] == list(TEXTBOOK_MODEL_COMPONENTS)
    for component in CORE_MODEL_COMPONENTS:
        assert component_matrix[component]["anchor_count"] >= 1
        assert component_matrix[component]["promotion_statuses"] == [
            "no_runtime_parameter_promotion"
        ]

    assert component_matrix["posterior_single_canal_foundation"]["anchor_ids"] == [
        "korean_pscc_pathophysiology_foundation",
        "korean_pscc_criteria_and_bilateral_caution",
        "oxford_posterior_bpv_vector_context",
    ]
    assert component_matrix["horizontal_single_canal_foundation"]["anchor_ids"] == [
        "korean_lscc_roll_test_foundation",
        "korean_lscc_bow_lean_context",
    ]
    assert component_matrix["multiple_canal_taxonomy"]["anchor_ids"] == [
        "korean_atypical_multiple_canal_priority_boundary",
        "korean_bilateral_horizontal_boundary",
        "korean_multiple_canal_treatment_context",
        "korean_bilateral_suspicion_context",
        "oxford_canals_combination_nystagmus_context",
    ]
    assert "boundary_context_only" in component_matrix["central_mimic_boundary"]["runtime_uses"]


def test_textbook_anchor_rows_keep_metadata_without_embedding_body_text() -> None:
    report = build_textbook_foundation_source_map()
    rows = {row["anchor_id"]: row for row in report["anchor_rows"]}

    pscc = rows["korean_pscc_pathophysiology_foundation"]
    lscc = rows["korean_lscc_roll_test_foundation"]
    vertigo = rows["vertigo_ch19_bppv_mechanism_summary"]

    assert pscc["chunk_id"] == "content-06809"
    assert pscc["book"] == "이석증 정복하기 (1판)"
    assert pscc["canal_scope"] == "posterior"
    assert "뒤반고리관" in pscc["topic"]

    assert lscc["chunk_id"] == "content-06827"
    assert lscc["canal_scope"] == "horizontal"
    assert "수평반고리관" in lscc["topic"]

    assert vertigo["chunk_id"] == "wiki-Vertigo-and-Imbalance-ch19"
    assert vertigo["book"] == "Vertigo and Imbalance"

    for row in report["anchor_rows"]:
        assert "body_text" not in row
        assert "excerpt" not in row
        assert row["promotion_status"] == "no_runtime_parameter_promotion"


def test_textbook_foundation_source_map_stays_fail_closed() -> None:
    report = build_textbook_foundation_source_map()

    assert report["guards"] == [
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
    ]
    assert report["fail_closed_boundary"] == TEXTBOOK_FAIL_CLOSED_BOUNDARY
    assert report["fail_closed_boundary"] == {
        "textbook_body_text_embedded": False,
        "pdf_ocr_required_for_korean_textbook": False,
        "source_derived_numeric_parameters_promoted": False,
        "source_derived_geometry_promoted": False,
        "clinical_diagnosis_or_laterality_output_authorized": False,
        "treatment_recommendation_authorized": False,
        "patient_specific_workflow_authorized": False,
        "clinician_experience_layer_promoted": False,
    }
