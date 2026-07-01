from __future__ import annotations

import pytest

from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_transition import (
    HORIZONTAL_CUPULOLITHIASIS_P0_FAIL_CLOSED_BOUNDARY,
    HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_GUARDS,
    HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_STATUS,
    SOURCE_RATIONALE_TOKENS,
    TRANSITION_FIELD_ORDER,
    TRANSITION_SCENARIO_ORDER,
    HorizontalCupulolithiasisP0ReferenceState,
    HorizontalCupulolithiasisP0Scenario,
    HorizontalCupulolithiasisP0TransitionStep,
    advance_horizontal_cupulolithiasis_p0_reference_state,
    build_horizontal_cupulolithiasis_p0_transition_report,
    build_horizontal_cupulolithiasis_p0_transition_scenarios,
    validate_horizontal_cupulolithiasis_p0_transition_report,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import source_library_available

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)


@requires_source
def test_horizontal_cupulolithiasis_transition_report_is_python_reference_only() -> None:
    report = build_horizontal_cupulolithiasis_p0_transition_report()

    assert report["status"] == HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_STATUS
    assert report["transition_date"] == "2026-06-08"
    assert report["transition_id"] == "horizontal_cupulolithiasis_p0_reference_transition"
    assert report["transition_scope"] == "python_reference_transition_no_engine_no_source_values"
    assert report["canal_id"] == "horizontal"
    assert report["implementation_priority"] == "p0"
    assert report["engine_candidate"] == "taichi"
    assert report["engine_dependency_added"] is False
    assert report["transition_field_order"] == list(TRANSITION_FIELD_ORDER)
    assert report["scenario_order"] == list(TRANSITION_SCENARIO_ORDER)
    assert validate_horizontal_cupulolithiasis_p0_transition_report(report) == []


@requires_source
def test_transition_scenarios_separate_attachment_jam_and_mimic_boundaries() -> None:
    report = build_horizontal_cupulolithiasis_p0_transition_report()
    scenarios = {scenario["scenario_key"]: scenario for scenario in report["scenarios"]}

    assert set(scenarios) == set(TRANSITION_SCENARIO_ORDER)
    canal_side = scenarios["cupula_canal_side_adherent_proxy"]
    utricular_side = scenarios["cupula_utricular_side_adherent_proxy"]
    jam_boundary = scenarios["jam_boundary_proxy"]
    light_mimic = scenarios["light_cupula_mimic_boundary_proxy"]

    assert canal_side["attachment_site_token"] == "cupula_canal_side"
    assert canal_side["horizontal_response_family_token"] == "apogeotropic_persistent_proxy"
    assert utricular_side["attachment_site_token"] == "cupula_utricular_side"
    assert utricular_side["horizontal_response_family_token"] == "apogeotropic_persistent_proxy"
    assert jam_boundary["runtime_scope"] == "boundary_transition_only_not_cupulolithiasis_solver"
    assert light_mimic["runtime_scope"] == (
        "mimic_boundary_transition_only_not_cupulolithiasis_solver"
    )
    assert jam_boundary["final_state"]["jam_boundary_token"] in {
        "obstruction_possible_boundary",
        "second_cupula_hypothesis_boundary",
    }
    assert light_mimic["final_state"]["mimic_boundary_token"] == "light_cupula_boundary"
    assert light_mimic["final_state"]["adherent_particle_load_proxy"] == 0.0
    assert light_mimic["final_state"]["persistent_nystagmus_proxy"] == 0.0


@requires_source
def test_transition_frames_are_normalized_and_neutral() -> None:
    report = build_horizontal_cupulolithiasis_p0_transition_report()

    for scenario in report["scenarios"]:
        assert scenario["frame_count"] == len(scenario["frames"])
        assert scenario["frame_count"] >= 4
        for frame in scenario["frames"]:
            assert frame["neutral_canal_site_token"] == "horizontal_canal_site_1"
            assert frame["provenance"] == "synthetic_normalized_non_source_reference"
            assert "left" not in str(frame).lower()
            assert "right" not in str(frame).lower()
            assert "affected" not in str(frame).lower()
            assert 0.0 <= frame["adherent_particle_load_proxy"] <= 1.0
            assert -1.0 <= frame["cupula_gravity_alignment_proxy"] <= 1.0
            assert -1.0 <= frame["sustained_deflection_proxy"] <= 1.0
            assert 0.0 <= frame["adaptation_decay_proxy"] <= 1.0
            assert -1.0 <= frame["persistent_nystagmus_proxy"] <= 1.0


def test_adherent_cupula_transition_has_sustained_then_adapting_proxy() -> None:
    scenarios = {
        scenario.scenario_key: scenario
        for scenario in build_horizontal_cupulolithiasis_p0_transition_scenarios()
    }
    canal_side = scenarios["cupula_canal_side_adherent_proxy"].as_dict()
    frames = canal_side["frames"]

    assert frames[0]["persistent_nystagmus_proxy"] == 0.0
    assert frames[1]["sustained_deflection_proxy"] > 0.0
    assert frames[2]["persistent_nystagmus_proxy"] > frames[4]["persistent_nystagmus_proxy"]
    assert frames[4]["adaptation_decay_proxy"] > frames[1]["adaptation_decay_proxy"]

    utricular_side = scenarios["cupula_utricular_side_adherent_proxy"].as_dict()
    utricular_frames = utricular_side["frames"]
    assert utricular_frames[1]["sustained_deflection_proxy"] < 0.0
    assert utricular_frames[4]["persistent_nystagmus_proxy"] < 0.0


@requires_source
def test_transition_records_source_rationale_without_body_text_or_values() -> None:
    report = build_horizontal_cupulolithiasis_p0_transition_report()

    assert report["source_rationale"] == [dict(item) for item in SOURCE_RATIONALE_TOKENS]
    source_keys = {item["source_key"] for item in report["source_rationale"]}
    assert {
        "squires_2004_top_shelf",
        "hain_2005_clinical_implications",
        "zuma_maia_2020_lateral_canal_management",
        "ramos_2019_where_are_particles",
        "imai_2011_apogeotropic_horizontal_canal_course",
        "schubert_2020_horizontal_canal_jam",
        "light_cupula_systematic_review_2022",
        "korean_bppv_textbook_cupulolithiasis_anchors",
    } == source_keys
    for item in report["source_rationale"]:
        assert "body_text" not in item
        assert "excerpt" not in item
        assert "value" not in item


@requires_source
def test_transition_stays_fail_closed() -> None:
    report = build_horizontal_cupulolithiasis_p0_transition_report()

    assert report["guard_results"] == list(HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_GUARDS)
    assert report["fail_closed_boundary"] == dict(
        HORIZONTAL_CUPULOLITHIASIS_P0_FAIL_CLOSED_BOUNDARY
    )
    fail_closed = report["fail_closed_boundary"]
    assert fail_closed["horizontal_cupulolithiasis_reference_transition_created"] is True
    assert fail_closed["horizontal_cupulolithiasis_physics_engine_runtime_created"] is False
    assert fail_closed["taichi_dependency_added"] is False
    assert fail_closed["source_derived_numeric_parameters_promoted"] is False
    assert fail_closed["source_derived_geometry_promoted"] is False
    assert fail_closed["clinical_experience_parameters_promoted"] is False
    assert fail_closed["patient_specific_inference_created"] is False
    assert fail_closed["diagnostic_or_laterality_output_created"] is False
    assert fail_closed["treatment_recommendation_output_created"] is False


def test_transition_objects_reject_overreach_tokens_and_out_of_range_values() -> None:
    unsafe_state = HorizontalCupulolithiasisP0ReferenceState(
        state_id="left_state",
        neutral_canal_site_token="horizontal_canal_site_1",
        adherent_particle_load_proxy=0.5,
        attachment_site_token="cupula_canal_side",
        cupula_gravity_alignment_proxy=0.2,
        sustained_deflection_proxy=0.1,
        adaptation_decay_proxy=0.1,
        persistent_nystagmus_proxy=0.1,
        horizontal_response_family_token="apogeotropic_persistent_proxy",
        jam_boundary_token="jam_not_modeled",
        mimic_boundary_token="mimic_not_assessed",
    )
    with pytest.raises(ValueError):
        unsafe_state.validate()

    unsafe_step = HorizontalCupulolithiasisP0TransitionStep(
        0,
        "unsafe",
        1.2,
        0.0,
        0.0,
        ("textbook_foundation",),
    )
    with pytest.raises(ValueError):
        unsafe_step.validate()

    unsafe_scenario = HorizontalCupulolithiasisP0Scenario(
        scenario_key="cupula_canal_side_adherent_proxy",
        scenario_role="affected side scenario",
        attachment_site_token="cupula_canal_side",
        horizontal_response_family_token="apogeotropic_persistent_proxy",
        initial_load_proxy=0.5,
        transition_steps=(
            HorizontalCupulolithiasisP0TransitionStep(
                0,
                "neutral_start",
                1.0,
                0.0,
                0.0,
                ("textbook_foundation",),
            ),
        ),
        runtime_scope="reference_transition_only_not_clinical_output",
    )
    with pytest.raises(ValueError):
        unsafe_scenario.validate()


def test_advance_reference_state_does_not_create_clinical_or_engine_surface() -> None:
    state = HorizontalCupulolithiasisP0ReferenceState(
        state_id="cupula_canal_side_adherent_proxy_frame_0",
        neutral_canal_site_token="horizontal_canal_site_1",
        adherent_particle_load_proxy=0.5,
        attachment_site_token="cupula_canal_side",
        cupula_gravity_alignment_proxy=0.0,
        sustained_deflection_proxy=0.0,
        adaptation_decay_proxy=0.0,
        persistent_nystagmus_proxy=0.0,
        horizontal_response_family_token="apogeotropic_persistent_proxy",
        jam_boundary_token="jam_not_modeled",
        mimic_boundary_token="mimic_not_assessed",
    )
    step = HorizontalCupulolithiasisP0TransitionStep(
        1,
        "gravity_alignment_rise",
        1.0,
        0.5,
        0.1,
        ("squires_2004_top_shelf",),
    )

    next_state = advance_horizontal_cupulolithiasis_p0_reference_state(state, step)

    assert next_state.state_id == "cupula_canal_side_adherent_proxy_frame_1"
    assert next_state.sustained_deflection_proxy > 0.0
    assert next_state.persistent_nystagmus_proxy > 0.0
    assert next_state.clinical_refinement_status == "base_schema_only"
    assert next_state.provenance == "synthetic_normalized_non_source_reference"
