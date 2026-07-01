from __future__ import annotations

import pytest

from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_state_schema import (
    HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS,
    HORIZONTAL_CUPULOLITHIASIS_P0_GUARDS,
    HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_STATUS,
    HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS,
    HorizontalCupulolithiasisStateField,
    build_horizontal_cupulolithiasis_p0_state_schema_report,
    validate_horizontal_cupulolithiasis_p0_state_schema_report,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import source_library_available

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)


@requires_source
def test_horizontal_cupulolithiasis_p0_state_schema_is_schema_only() -> None:
    report = build_horizontal_cupulolithiasis_p0_state_schema_report()

    assert report["status"] == HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_STATUS
    assert report["schema_date"] == "2026-06-08"
    assert report["schema_id"] == "horizontal_cupulolithiasis_p0_state_schema"
    assert report["canal_id"] == "horizontal"
    assert report["implementation_priority"] == "p0"
    assert report["schema_scope"] == "state_shape_only_no_runtime_dynamics"
    assert report["design_dependency_status"] == (
        "cupulolithiasis_solver_design_ready_nonclinical_review_packet"
    )
    assert report["design_dependency_next_gate"] == (
        "cupulolithiasis_horizontal_p0_state_schema_no_source_values_no_patient_output"
    )
    assert validate_horizontal_cupulolithiasis_p0_state_schema_report(report) == []

    assert report["state_constructor_created"] is False
    assert report["runtime_step_function_created"] is False
    assert report["particle_transport_runtime_reused"] is False
    assert report["source_value_defaults_created"] is False
    assert report["clinical_experience_defaults_created"] is False


@requires_source
def test_horizontal_cupulolithiasis_schema_contains_required_fields_in_order() -> None:
    report = build_horizontal_cupulolithiasis_p0_state_schema_report()

    assert report["field_count"] == len(HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS)
    assert report["required_field_keys"] == list(HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS)
    assert [field["field_key"] for field in report["state_fields"]] == list(
        HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS
    )

    fields = {field["field_key"]: field for field in report["state_fields"]}
    assert fields["adherent_particle_load_proxy"]["component"] == (
        "cupula_adherent_particle_load"
    )
    assert fields["cupula_gravity_alignment_proxy"]["component"] == (
        "gravity_to_cupula_load_projection"
    )
    assert fields["sustained_deflection_proxy"]["component"] == (
        "sustained_cupula_deflection_state"
    )
    assert fields["persistent_nystagmus_proxy"]["source_layer"] == "all_layers"
    assert fields["clinical_refinement_status"]["source_layer"] == (
        "clinician_experience_refinement"
    )

    for field in report["state_fields"]:
        assert field["runtime_status"] == "schema_only"
        assert "body_text" not in field
        assert "excerpt" not in field


@requires_source
def test_horizontal_cupulolithiasis_schema_records_enum_domains_without_laterality() -> None:
    report = build_horizontal_cupulolithiasis_p0_state_schema_report()

    assert report["allowed_enums"] == {
        key: list(values) for key, values in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS.items()
    }
    enum_fields = report["enum_fields"]
    assert enum_fields["neutral_canal_site_token"]["allowed_values"] == [
        "horizontal_canal_site_1"
    ]
    assert enum_fields["attachment_site_token"]["allowed_values"] == [
        "cupula_canal_side",
        "cupula_utricular_side",
        "cupula_distributed",
        "attachment_site_unspecified",
    ]
    assert enum_fields["jam_boundary_token"]["allowed_values"] == [
        "jam_not_modeled",
        "jam_possible_boundary",
        "obstruction_possible_boundary",
        "second_cupula_hypothesis_boundary",
    ]
    for enum_field in enum_fields.values():
        assert enum_field["laterality_policy"] == "neutral_tokens_only"
        assert all("left" not in value for value in enum_field["allowed_values"])
        assert all("right" not in value for value in enum_field["allowed_values"])
        assert all("affected" not in value for value in enum_field["allowed_values"])


@requires_source
def test_horizontal_cupulolithiasis_schema_stays_fail_closed() -> None:
    report = build_horizontal_cupulolithiasis_p0_state_schema_report()

    assert report["guard_results"] == list(HORIZONTAL_CUPULOLITHIASIS_P0_GUARDS)
    assert report["neutral_canal_site_tokens_only"] is True
    assert report["no_left_right_laterality"] is True
    assert report["clinical_output_authorized"] is False
    assert report["diagnostic_or_laterality_output_created"] is False
    assert report["treatment_recommendation_output_created"] is False
    assert report["patient_data_included"] is False

    fail_closed = report["fail_closed_boundary"]
    assert fail_closed["horizontal_cupulolithiasis_state_schema_created"] is True
    assert fail_closed["horizontal_cupulolithiasis_runtime_solver_created"] is False
    assert fail_closed["horizontal_cupulolithiasis_step_function_created"] is False
    assert fail_closed["cupula_adherent_particle_dynamics_created"] is False
    assert fail_closed["source_derived_schema_defaults_created"] is False
    assert fail_closed["clinical_experience_defaults_created"] is False
    assert fail_closed["patient_specific_state_created"] is False
    assert fail_closed["diagnostic_or_laterality_output_created"] is False
    assert fail_closed["treatment_recommendation_output_created"] is False


def test_horizontal_cupulolithiasis_state_field_rejects_overreach_tokens() -> None:
    unsafe_fields = [
        HorizontalCupulolithiasisStateField(
            "neutral_canal_site_token",
            "left_horizontal_component",
            "enum:horizontal_canal_site_1_only",
            "textbook_foundation",
            "neutral schema",
        ),
        HorizontalCupulolithiasisStateField(
            "persistent_nystagmus_proxy",
            "persistent_nystagmus_proxy",
            "unitless_patient_default",
            "all_layers",
            "neutral schema",
        ),
        HorizontalCupulolithiasisStateField(
            "clinical_refinement_status",
            "clinical_refinement_feature_layer",
            "enum:clinical_refinement_status",
            "clinician_experience_refinement",
            "treatment recommendation status",
        ),
        HorizontalCupulolithiasisStateField(
            "adherent_particle_load_proxy",
            "cupula_adherent_particle_load",
            "unitless_symbolic_load_bucket_no_default_value",
            "textbook_plus_paper_modeling",
            "neutral schema",
            "runtime_active",
        ),
    ]

    for field in unsafe_fields:
        with pytest.raises(ValueError):
            field.validate()
