from __future__ import annotations

import pytest

from bppv_sim_lab.physics_sandbox.ewald_law_source_contract import (
    EWALD_LAW_SOURCE_CONTRACT_STATUS,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_nystagmus_mapping import (
    ATTACHMENT_MAPPING_ORDER,
    HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_FAIL_CLOSED_BOUNDARY,
    HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_GUARDS,
    HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS,
    MANEUVER_PATTERN_TOKEN_ORDER,
    POLARITY_TOKEN_ORDER,
    SOURCE_ANCHORS,
    HorizontalCupulolithiasisNystagmusMapping,
    build_horizontal_cupulolithiasis_nystagmus_mapping_report,
    build_horizontal_cupulolithiasis_nystagmus_mappings,
    validate_horizontal_cupulolithiasis_nystagmus_mapping_report,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import source_library_available

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)


@requires_source
def test_horizontal_cupulolithiasis_nystagmus_mapping_report_is_guarded() -> None:
    report = build_horizontal_cupulolithiasis_nystagmus_mapping_report()

    assert report["status"] == HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS
    assert report["mapping_date"] == "2026-06-08"
    assert report["mapping_id"] == "horizontal_cupulolithiasis_attachment_nystagmus_mapping"
    assert report["canal_id"] == "horizontal"
    assert report["mapping_scope"] == (
        "attachment_site_to_polarity_and_response_family_tokens_only"
    )
    assert report["ewald_law_dependency_status"] == EWALD_LAW_SOURCE_CONTRACT_STATUS
    assert report["attachment_mapping_order"] == list(ATTACHMENT_MAPPING_ORDER)
    assert report["polarity_token_order"] == list(POLARITY_TOKEN_ORDER)
    assert report["maneuver_pattern_token_order"] == list(MANEUVER_PATTERN_TOKEN_ORDER)
    assert report["guard_results"] == list(
        HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_GUARDS
    )
    assert report["fail_closed_boundary"] == dict(
        HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_FAIL_CLOSED_BOUNDARY
    )
    assert validate_horizontal_cupulolithiasis_nystagmus_mapping_report(report) == []


@requires_source
def test_attachment_sites_are_not_collapsed_to_same_nystagmus_trajectory() -> None:
    report = build_horizontal_cupulolithiasis_nystagmus_mapping_report()
    mappings = {
        mapping["attachment_site_token"]: mapping
        for mapping in report["mappings"]
    }
    canal_side = mappings["cupula_canal_side"]
    utricular_side = mappings["cupula_utricular_side"]

    assert canal_side["response_family_token"] == "apogeotropic_persistent_proxy"
    assert utricular_side["response_family_token"] == "apogeotropic_persistent_proxy"
    assert canal_side["maneuver_step_pattern_token"] == (
        "persistent_then_transient_same_direction_proxy"
    )
    assert utricular_side["maneuver_step_pattern_token"] == (
        "persistent_direction_reversal_then_transient_proxy"
    )
    assert canal_side["maneuver_step_pattern_token"] != (
        utricular_side["maneuver_step_pattern_token"]
    )
    assert mappings["attachment_site_unspecified"]["response_family_token"] == (
        "response_family_unspecified"
    )


@requires_source
def test_utricular_side_is_not_reclassified_as_geotropic_mimic() -> None:
    report = build_horizontal_cupulolithiasis_nystagmus_mapping_report()

    response_by_scenario = report["transition_response_by_scenario"]
    assert response_by_scenario["cupula_canal_side_adherent_proxy"] == (
        "apogeotropic_persistent_proxy"
    )
    assert response_by_scenario["cupula_utricular_side_adherent_proxy"] == (
        "apogeotropic_persistent_proxy"
    )
    assert response_by_scenario["light_cupula_mimic_boundary_proxy"] == (
        "geotropic_persistent_proxy"
    )


@requires_source
def test_mapping_records_sources_without_body_text_values_or_runtime_promotion() -> None:
    report = build_horizontal_cupulolithiasis_nystagmus_mapping_report()

    assert report["source_anchors"] == [dict(anchor) for anchor in SOURCE_ANCHORS]
    source_keys = {anchor["source_key"] for anchor in report["source_anchors"]}
    assert {
        "oxford_vertigo_ch19_lc_apogeotropic_variant",
        "ewald_law_source_contract",
        "oxford_vertigo_ch19_cupulolithiasis_vs_canalolithiasis",
        "zuma_maia_2020_lateral_canal_management",
        "ramos_2019_where_are_particles",
        "korean_bppv_conquer_2024_horizontal_cupulolithiasis",
        "light_cupula_review_boundary",
    } == source_keys
    for anchor in report["source_anchors"]:
        assert "body_text" not in anchor
        assert "excerpt" not in anchor
        assert "value" not in anchor

    fail_closed = report["fail_closed_boundary"]
    assert fail_closed["clinical_sign_output_created"] is False
    assert fail_closed["fast_slow_phase_conversion_created"] is False
    assert fail_closed["observer_view_conversion_created"] is False
    assert fail_closed["source_derived_numeric_parameters_promoted"] is False
    assert fail_closed["source_derived_geometry_promoted"] is False
    assert fail_closed["patient_specific_inference_created"] is False
    assert report["diagnostic_or_laterality_output_created"] is False


def test_mapping_objects_reject_overreach_tokens_and_unknown_values() -> None:
    unsafe_mapping = HorizontalCupulolithiasisNystagmusMapping(
        attachment_site_token="cupula_canal_side",
        response_family_token="apogeotropic_persistent_proxy",
        site_down_polarity_token="utriculofugal_inhibitory_proxy",
        site_up_polarity_token="utriculopetal_excitatory_proxy",
        maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
        mapped_mechanism_token="affected_side_mapping",
        source_basis_tokens=("oxford_vertigo_ch19_lc_apogeotropic_variant",),
    )
    with pytest.raises(ValueError):
        unsafe_mapping.validate()

    unknown_mapping = HorizontalCupulolithiasisNystagmusMapping(
        attachment_site_token="cupula_canal_side",
        response_family_token="geotropic_boundary_typo",
        site_down_polarity_token="utriculofugal_inhibitory_proxy",
        site_up_polarity_token="utriculopetal_excitatory_proxy",
        maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
        mapped_mechanism_token="heavy_cupula_canal_side_attachment_proxy",
        source_basis_tokens=("oxford_vertigo_ch19_lc_apogeotropic_variant",),
    )
    with pytest.raises(ValueError):
        unknown_mapping.validate()


def test_mapping_rows_match_builder_order() -> None:
    mappings = build_horizontal_cupulolithiasis_nystagmus_mappings()

    assert tuple(mapping.attachment_site_token for mapping in mappings) == (
        ATTACHMENT_MAPPING_ORDER
    )
