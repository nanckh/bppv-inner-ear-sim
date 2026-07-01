from __future__ import annotations

import pytest

from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_event_sequence import (
    DEFLECTION_TOKEN_ORDER,
    EVENT_SEQUENCE_ORDER,
    EXCITATION_INHIBITION_TOKEN_ORDER,
    HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_FAIL_CLOSED_BOUNDARY,
    HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_GUARDS,
    HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS,
    POSTURE_CONTEXT_TOKEN_ORDER,
    HorizontalCupulolithiasisEventSequenceStep,
    build_horizontal_cupulolithiasis_event_sequence_report,
    build_horizontal_cupulolithiasis_event_sequence_steps,
    validate_horizontal_cupulolithiasis_event_sequence_report,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_nystagmus_mapping import (
    HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import source_library_available

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)


@requires_source
def test_horizontal_cupulolithiasis_event_sequence_report_is_guarded() -> None:
    report = build_horizontal_cupulolithiasis_event_sequence_report()

    assert report["status"] == HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS
    assert report["sequence_date"] == "2026-06-08"
    assert report["sequence_id"] == "horizontal_cupulolithiasis_attachment_event_sequence"
    assert report["canal_id"] == "horizontal"
    assert report["sequence_scope"] == (
        "attachment_to_deflection_to_excitation_to_trajectory_tokens_only"
    )
    assert report["mapping_dependency_status"] == (
        HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS
    )
    assert report["event_sequence_order"] == list(EVENT_SEQUENCE_ORDER)
    assert report["posture_context_token_order"] == list(POSTURE_CONTEXT_TOKEN_ORDER)
    assert report["deflection_token_order"] == list(DEFLECTION_TOKEN_ORDER)
    assert report["excitation_inhibition_token_order"] == list(
        EXCITATION_INHIBITION_TOKEN_ORDER
    )
    assert report["event_count"] == 5
    assert report["guard_results"] == list(HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_GUARDS)
    assert report["fail_closed_boundary"] == dict(
        HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_FAIL_CLOSED_BOUNDARY
    )
    assert validate_horizontal_cupulolithiasis_event_sequence_report(report) == []


@requires_source
def test_event_sequence_connects_site_context_to_excitation_tokens() -> None:
    report = build_horizontal_cupulolithiasis_event_sequence_report()
    events = {event["event_key"]: event for event in report["events"]}

    for key in ("canal_side_site_down_event", "utricular_side_site_down_event"):
        assert events[key]["posture_context_token"] == "loaded_site_down_proxy"
        assert events[key]["gravity_loaded_cupula_deflection_token"] == (
            "toward_canal_lumen_proxy"
        )
        assert events[key]["polarity_token"] == "utriculofugal_inhibitory_proxy"
        assert events[key]["excitation_inhibition_token"] == "inhibitory_proxy"

    for key in ("canal_side_site_up_event", "utricular_side_site_up_event"):
        assert events[key]["posture_context_token"] == "loaded_site_up_proxy"
        assert events[key]["gravity_loaded_cupula_deflection_token"] == (
            "toward_utricle_proxy"
        )
        assert events[key]["polarity_token"] == "utriculopetal_excitatory_proxy"
        assert events[key]["excitation_inhibition_token"] == "excitatory_proxy"


@requires_source
def test_event_sequence_keeps_attachment_trajectory_difference() -> None:
    report = build_horizontal_cupulolithiasis_event_sequence_report()
    events = {event["event_key"]: event for event in report["events"]}
    summary = report["attachment_pair_summary"]

    canal_pattern = events["canal_side_site_down_event"]["maneuver_step_pattern_token"]
    utricular_pattern = events["utricular_side_site_down_event"][
        "maneuver_step_pattern_token"
    ]
    assert canal_pattern == "persistent_then_transient_same_direction_proxy"
    assert utricular_pattern == "persistent_direction_reversal_then_transient_proxy"
    assert canal_pattern != utricular_pattern
    assert summary["shared_response_family"] == "apogeotropic_persistent_proxy"
    assert summary["canal_side_trajectory"] == canal_pattern
    assert summary["utricular_side_trajectory"] == utricular_pattern


@requires_source
def test_event_sequence_keeps_boundary_event_nonemitting() -> None:
    report = build_horizontal_cupulolithiasis_event_sequence_report()
    events = {event["event_key"]: event for event in report["events"]}
    boundary = events["boundary_unspecified_event"]

    assert boundary["attachment_site_token"] == "attachment_site_unspecified"
    assert boundary["posture_context_token"] == "boundary_context_proxy"
    assert boundary["gravity_loaded_cupula_deflection_token"] == (
        "deflection_not_promoted"
    )
    assert boundary["polarity_token"] == "polarity_not_promoted"
    assert boundary["excitation_inhibition_token"] == "excitation_not_promoted"
    assert boundary["response_family_token"] == "response_family_unspecified"
    assert boundary["maneuver_step_pattern_token"] == "not_attachment_site_specific"


@requires_source
def test_event_sequence_records_sources_without_body_text_or_values() -> None:
    report = build_horizontal_cupulolithiasis_event_sequence_report()

    for event in report["events"]:
        assert "body_text" not in event
        assert "excerpt" not in event
        assert "value" not in event
        assert event["source_basis_tokens"]
        assert event["runtime_scope"] == "nonclinical_event_sequence_contract_only"

    fail_closed = report["fail_closed_boundary"]
    assert fail_closed["runtime_physics_solver_created"] is False
    assert fail_closed["clinical_sign_output_created"] is False
    assert fail_closed["fast_slow_phase_conversion_created"] is False
    assert fail_closed["observer_view_conversion_created"] is False
    assert fail_closed["source_derived_numeric_parameters_promoted"] is False
    assert fail_closed["source_derived_geometry_promoted"] is False
    assert fail_closed["diagnostic_or_laterality_output_created"] is False
    assert fail_closed["treatment_recommendation_output_created"] is False


def test_event_sequence_objects_reject_overreach_tokens_and_unknown_values() -> None:
    unsafe_step = HorizontalCupulolithiasisEventSequenceStep(
        event_key="canal_side_site_down_event",
        attachment_site_token="cupula_canal_side",
        posture_context_token="loaded_site_down_proxy",
        gravity_loaded_cupula_deflection_token="toward_canal_lumen_proxy",
        polarity_token="utriculofugal_inhibitory_proxy",
        excitation_inhibition_token="inhibitory_proxy",
        response_family_token="apogeotropic_persistent_proxy",
        maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
        source_basis_tokens=("affected_side_source",),
    )
    with pytest.raises(ValueError):
        unsafe_step.validate()

    unknown_step = HorizontalCupulolithiasisEventSequenceStep(
        event_key="canal_side_site_down_event",
        attachment_site_token="cupula_canal_side",
        posture_context_token="loaded_site_down_proxy",
        gravity_loaded_cupula_deflection_token="toward_canal_lumen_proxy",
        polarity_token="utriculofugal_inhibitory_proxy",
        excitation_inhibition_token="stimulus_typo",
        response_family_token="apogeotropic_persistent_proxy",
        maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
        source_basis_tokens=("oxford_vertigo_ch19_lc_apogeotropic_variant",),
    )
    with pytest.raises(ValueError):
        unknown_step.validate()


def test_event_sequence_builder_order_matches_contract() -> None:
    steps = build_horizontal_cupulolithiasis_event_sequence_steps()

    assert tuple(step.event_key for step in steps) == EVENT_SEQUENCE_ORDER
