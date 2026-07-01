from __future__ import annotations

import ast
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox.particle_fluid_runtime_v1 import (
    COMMON_SINGLE_CANAL_BPPV_IDS,
    MANDATORY_COMPONENTS,
    MULTIPLE_CANAL_BPPV_TYPE_INVENTORY_V1_STATUS,
    MULTIPLE_CANAL_EPISODE_PARTICLE_FLUID_RUNTIME_V1_STATUS,
    MULTIPLE_CANAL_EPISODE_RUNTIME_V1_GUARDS,
    MULTIPLE_CANAL_MECHANISM_SLOTS,
    MULTIPLE_CANAL_TOPOLOGY_TYPES,
    MULTIPLE_CANAL_TYPE_INVENTORY_V1_GUARDS,
    MULTI_CANAL_PARTICLE_FLUID_RUNTIME_V1_STATUS,
    MULTI_CANAL_RUNTIME_V1_GUARDS,
    PARTICLE_FLUID_RUNTIME_V1_GUARDS,
    SINGLE_CANAL_TEXTBOOK_CONSTRAINT_GUARDS,
    SINGLE_CANAL_TEXTBOOK_CONSTRAINT_STATUS,
    SINGLE_CANAL_PARTICLE_FLUID_RUNTIME_V1_STATUS,
    SINGLE_CANAL_RUNTIME_V1_GUARDS,
    SUPPORTED_CANAL_IDS,
    SUPPORTED_MULTIPLE_CANAL_EPISODE_KEYS,
    CanalGeometry,
    CanalPoint,
    CanalRegion,
    ParticleFluidRuntimeV1Config,
    ParticleFluidState,
    build_default_head_maneuver_timeline,
    build_default_posterior_canal_geometry,
    build_initial_particle_ensemble,
    build_particle_fluid_runtime_v1_report,
    build_single_canal_textbook_constraint_profile,
    build_synthetic_canal_geometry,
    step_particle_fluid_state,
)
from bppv_sim_lab.physics_sandbox.particle_fluid_runtime_v1_smoke import (
    run_multi_canal_particle_fluid_runtime_v1_smoke,
    run_multiple_canal_particle_fluid_episode_v1_smoke,
    run_multiple_canal_bppv_type_inventory_v1_smoke,
    run_particle_fluid_runtime_v1_smoke,
    run_single_canal_particle_fluid_runtime_v1_smoke,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import source_library_available

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)


REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_FILES = [
    REPO_ROOT / "src" / "bppv_sim_lab" / "physics_sandbox" / "particle_fluid_runtime_v1.py",
    REPO_ROOT / "src" / "bppv_sim_lab" / "physics_sandbox" / "particle_fluid_runtime_v1_smoke.py",
]
ALLOWED_IMPORTS = {
    "__future__",
    "dataclasses",
    "json",
    "typing",
    "bppv_sim_lab.physics_sandbox.representative_bppv_scenario_design_catalog",
    "bppv_sim_lab.physics_sandbox.source_weighted_modeling",
    "bppv_sim_lab.physics_sandbox.textbook_source_map",
    "bppv_sim_lab.physics_sandbox.particle_fluid_runtime_v1",
}
FAIL_CLOSED_FALSE_FIELDS = [
    "source_values_imported",
    "source_backed_numeric_fixture_created",
    "source_derived_geometry_created",
    "physics_engine_dependency_added",
    "cfd_solver_dependency_added",
    "patient_data_included",
    "data_files_written",
    "clinical_output_authorized",
    "diagnostic_or_laterality_output_created",
    "recommendation_output_created",
    "training_code_created",
    "metric_reporting_authorized",
]


def test_particle_fluid_runtime_v1_smoke_is_executable_and_deterministic(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    report_a = run_particle_fluid_runtime_v1_smoke()
    report_b = run_particle_fluid_runtime_v1_smoke()

    assert report_a == report_b
    assert report_a["status"] == "particle_fluid_runtime_v1_ready_nonclinical_educational"
    assert report_a["step_count"] == 16
    assert report_a["particle_count"] == 64
    assert report_a["visualization_frame_count"] == 16
    assert report_a["guard_results"] == list(PARTICLE_FLUID_RUNTIME_V1_GUARDS)
    assert report_a["mandatory_component_status"] == {
        component: True for component in MANDATORY_COMPONENTS
    }
    assert report_a["source_weighted_modeling_summary"]["status"] == (
        "source_weighted_bppv_modeling_map_ready"
    )
    assert report_a["source_weighted_modeling_summary"]["source_component_matrix_status"] == (
        "source_component_modeling_matrix_v02_ready"
    )
    assert report_a["source_weighted_modeling_summary"]["source_component_matrix_row_count"] == 81
    assert sorted(path.name for path in tmp_path.iterdir()) == []


def test_particle_fluid_runtime_v1_contains_all_mandatory_bppv_simulator_structures() -> None:
    report = run_particle_fluid_runtime_v1_smoke()

    expected_true_fields = [
        "particle_fluid_runtime_v1_created",
        "otoconium_particle_ensemble_created",
        "canal_geometry_created",
        "head_maneuver_timeline_created",
        "gravity_projection_created",
        "fluid_particle_coupling_created",
        "cupula_response_created",
        "nystagmus_proxy_created",
        "visualization_frames_created",
        "synthetic_scaled_literals_used",
    ]
    for field in expected_true_fields:
        assert report[field] is True

    assert [region["label"] for region in report["canal_geometry"]["regions"]] == [
        "ampulla",
        "posterior_duct",
        "common_crus",
        "utricle",
    ]
    assert [step["phase_label"] for step in report["maneuver_timeline"]] == [
        "seated_reference",
        "seated_reference",
        "posterior_canal_loading",
        "posterior_canal_loading",
        "posterior_canal_loading",
        "posterior_canal_loading",
        "posterior_canal_loading",
        "roll_toward_exit",
        "roll_toward_exit",
        "roll_toward_exit",
        "roll_toward_exit",
        "exit_gate_hold",
        "exit_gate_hold",
        "exit_gate_hold",
        "exit_gate_hold",
        "exit_gate_hold",
    ]
    assert report["initial_particle_summary"] == {
        "particle_count": 64,
        "size_class_counts": {"small": 22, "medium": 21, "large": 21},
        "region_counts": {"ampulla": 64, "posterior_duct": 0, "common_crus": 0, "utricle": 0},
        "mean_position_norm": 0.07,
        "min_position_norm": 0.035,
        "max_position_norm": 0.105,
        "mean_velocity_norm_per_step": 0.0,
    }
    assert report["final_particle_summary"] == {
        "particle_count": 64,
        "size_class_counts": {"small": 22, "medium": 21, "large": 21},
        "region_counts": {"ampulla": 0, "posterior_duct": 43, "common_crus": 18, "utricle": 3},
        "mean_position_norm": 0.624293,
        "min_position_norm": 0.361608,
        "max_position_norm": 0.923615,
        "mean_velocity_norm_per_step": 0.027529,
    }
    assert report["final_fluid_coupling"] == {
        "bulk_flow_proxy": 0.055778,
        "transcupular_pressure_proxy": 0.04016,
    }
    assert report["final_cupula_response"] == {
        "volume_displacement_proxy": 0.08799,
        "elastic_recoil_proxy": -0.029917,
    }
    assert report["final_nystagmus_proxy"] == {
        "slow_phase_velocity_proxy": 0.144385,
        "axis_token": "posterior_canal_axis",
        "direction_token": "canal_aligned_positive",
        "proxy_policy": "educational_proxy_not_clinical_sign",
    }
    assert report["source_weighted_modeling_summary"]["top_runtime_core_source_keys"][:5] == [
        "squires_2004_top_shelf",
        "bhandari_2021_bppv_simulation",
        "della_santina_2005_orientation",
        "aran_tapia_2021_anterior_3d_simulations",
        "rajguru_2004_3d_biomechanical_model",
    ]


def test_particle_fluid_runtime_v1_step_records_carry_the_seven_structure_chain() -> None:
    report = run_particle_fluid_runtime_v1_smoke()
    step_records = report["step_records"]

    assert len(step_records) == 16
    expected_gravity = {
        0: 0.1104,
        2: 0.8944,
        7: 0.7008,
        11: 0.4208,
    }
    for step_index, expected_along_component in expected_gravity.items():
        assert step_records[step_index]["gravity_projection"]["along_canal_component"] == (
            expected_along_component
        )

    for record in step_records:
        assert record["head_pose"]["phase_label"]
        assert record["gravity_projection"]["projection_policy"] == "synthetic_canal_frame_projection"
        assert record["before_particle_summary"]["particle_count"] == 64
        assert record["after_particle_summary"]["particle_count"] == 64
        assert set(record["fluid_coupling"]) == {
            "bulk_flow_proxy",
            "transcupular_pressure_proxy",
        }
        assert set(record["cupula_response"]) == {
            "volume_displacement_proxy",
            "elastic_recoil_proxy",
        }
        assert record["nystagmus_proxy"]["axis_token"] == "posterior_canal_axis"
        assert record["nystagmus_proxy"]["proxy_policy"] == "educational_proxy_not_clinical_sign"
        frame = record["visualization_frame"]
        assert frame["step_index"] == record["step_index"]
        assert frame["phase_label"] == record["head_pose"]["phase_label"]
        assert len(frame["particle_tracks"]) == 64
        assert len(frame["particle_track_sample"]) == 12
        assert frame["region_counts"] == record["after_particle_summary"]["region_counts"]


def test_particle_fluid_runtime_v1_has_real_state_updates_across_particles_fluid_cupula_and_proxy() -> None:
    config = ParticleFluidRuntimeV1Config().validate()
    geometry = build_default_posterior_canal_geometry()
    timeline = build_default_head_maneuver_timeline()
    initial_state = ParticleFluidState(
        build_initial_particle_ensemble(config, geometry)
    ).validate(config)

    next_state, gravity_projection = step_particle_fluid_state(
        initial_state,
        timeline[2],
        geometry,
        config,
    )

    assert gravity_projection.along_canal_component == 0.8944
    assert len(next_state.particles) == 64
    assert next_state.particles[0].position_norm > initial_state.particles[0].position_norm
    assert next_state.particles[2].position_norm > next_state.particles[0].position_norm
    assert next_state.fluid.bulk_flow_proxy == 0.034061
    assert next_state.cupula.volume_displacement_proxy == 0.016676
    assert next_state.nystagmus.slow_phase_velocity_proxy == 0.01234

    full_report = build_particle_fluid_runtime_v1_report(config, geometry, timeline, initial_state)
    assert full_report.final_particle_summary["region_counts"]["common_crus"] == 18
    assert full_report.final_particle_summary["region_counts"]["utricle"] == 3


def test_particle_fluid_runtime_v1_builds_multi_canal_educational_scenarios() -> None:
    report = run_multi_canal_particle_fluid_runtime_v1_smoke()

    assert report["status"] == MULTI_CANAL_PARTICLE_FLUID_RUNTIME_V1_STATUS
    assert report["scenario_count"] == 3
    assert report["canal_ids"] == list(SUPPORTED_CANAL_IDS)
    assert report["guard_results"] == list(MULTI_CANAL_RUNTIME_V1_GUARDS)
    assert report["synthetic_canal_selection_only"] is True
    assert report["no_left_right_laterality"] is True
    assert report["clinical_output_authorized"] is False
    assert report["diagnostic_or_laterality_output_created"] is False
    assert report["recommendation_output_created"] is False
    assert report["patient_data_included"] is False
    assert report["source_weighted_modeling_summary"]["source_component_matrix_row_count"] == 81

    scenario_summaries = report["scenario_summaries"]
    assert set(scenario_summaries) == set(SUPPORTED_CANAL_IDS)
    assert scenario_summaries["posterior"]["final_particle_summary"]["region_counts"] == {
        "ampulla": 0,
        "posterior_duct": 43,
        "common_crus": 18,
        "utricle": 3,
    }
    assert scenario_summaries["horizontal"]["final_particle_summary"]["region_counts"] == {
        "ampulla": 0,
        "horizontal_duct": 43,
        "utricular_arm": 17,
        "utricle": 4,
    }
    assert scenario_summaries["anterior"]["final_particle_summary"]["region_counts"] == {
        "ampulla": 0,
        "anterior_duct": 61,
        "common_crus": 3,
        "utricle": 0,
    }
    expected_axis_tokens = {
        "posterior": "posterior_canal_axis",
        "horizontal": "horizontal_canal_axis",
        "anterior": "anterior_canal_axis",
    }
    expected_final_phases = {
        "posterior": "exit_gate_hold",
        "horizontal": "horizontal_exit_hold",
        "anterior": "anterior_exit_hold",
    }
    for canal_id, summary in scenario_summaries.items():
        assert summary["config"]["canal_id"] == canal_id
        assert summary["canal_geometry"]["canal_id"] == canal_id
        assert summary["step_count"] == 16
        assert summary["particle_count"] == 64
        assert summary["visualization_frame_count"] == 16
        assert summary["mandatory_component_status"] == {
            component: True for component in MANDATORY_COMPONENTS
        }
        assert summary["final_visualization_frame"]["particle_tracks"]
        assert summary["final_nystagmus_proxy"]["axis_token"] == expected_axis_tokens[canal_id]
        assert summary["final_nystagmus_proxy"]["proxy_policy"] == (
            "educational_proxy_not_clinical_sign"
        )
        assert summary["final_visualization_frame"]["phase_label"] == expected_final_phases[canal_id]


@requires_source
def test_particle_fluid_runtime_v1_builds_isolated_posterior_and_horizontal_scenarios() -> None:
    expected_region_counts = {
        "posterior": {"ampulla": 0, "posterior_duct": 43, "common_crus": 18, "utricle": 3},
        "horizontal": {"ampulla": 0, "horizontal_duct": 43, "utricular_arm": 17, "utricle": 4},
    }
    expected_region_labels = {
        "posterior": ["ampulla", "posterior_duct", "common_crus", "utricle"],
        "horizontal": ["ampulla", "horizontal_duct", "utricular_arm", "utricle"],
    }
    expected_axis_tokens = {
        "posterior": "posterior_canal_axis",
        "horizontal": "horizontal_canal_axis",
    }

    for canal_id in COMMON_SINGLE_CANAL_BPPV_IDS:
        report = run_single_canal_particle_fluid_runtime_v1_smoke(canal_id)
        runtime_report = report["runtime_report"]

        assert report["status"] == SINGLE_CANAL_PARTICLE_FLUID_RUNTIME_V1_STATUS
        assert report["scenario_mode"] == "isolated_common_single_canal_bppv_educational"
        assert report["canal_id"] == canal_id
        assert report["canal_ids_included"] == [canal_id]
        assert canal_id not in report["excluded_canal_ids"]
        assert report["common_single_canal_bppv_ids"] == list(COMMON_SINGLE_CANAL_BPPV_IDS)
        assert report["isolated_canal_assumption"] is True
        assert report["other_canal_states_created"] is False
        assert report["mixed_canal_episode_created"] is False
        assert report["multi_canal_output_created"] is False
        assert report["posterior_or_horizontal_standalone_only"] is True
        assert report["guard_results"] == list(SINGLE_CANAL_RUNTIME_V1_GUARDS)
        assert report["clinical_output_authorized"] is False
        assert report["diagnostic_or_laterality_output_created"] is False
        assert report["recommendation_output_created"] is False
        assert report["patient_data_included"] is False
        assert report["source_weighted_modeling_summary"]["source_component_matrix_row_count"] == 81
        assert report["textbook_constraint_status"] == SINGLE_CANAL_TEXTBOOK_CONSTRAINT_STATUS
        assert report["textbook_backed_single_canal_constraint_created"] is True
        assert report["active_runtime_mechanism"] == "canalolithiasis_particle_transport_proxy"
        assert report["cupulolithiasis_runtime_status"] == (
            "textbook_split_recorded_boundary_context_only_no_separate_solver_v1"
        )
        textbook_profile = report["textbook_constraint_profile"]
        assert textbook_profile["canal_id"] == canal_id
        assert textbook_profile["foundation_layer"] == "papers_plus_textbooks"
        assert textbook_profile["advanced_layer"] == "clinician_experience_deferred"
        assert textbook_profile["guard_results"] == list(SINGLE_CANAL_TEXTBOOK_CONSTRAINT_GUARDS)
        assert textbook_profile["required_region_labels"] == expected_region_labels[canal_id]
        assert textbook_profile["source_derived_numeric_parameters_promoted"] is False
        assert textbook_profile["source_derived_geometry_promoted"] is False
        assert textbook_profile["clinical_output_authorized"] is False

        assert runtime_report["config"]["canal_id"] == canal_id
        assert runtime_report["canal_geometry"]["canal_id"] == canal_id
        assert [region["label"] for region in runtime_report["canal_geometry"]["regions"]] == (
            expected_region_labels[canal_id]
        )
        assert runtime_report["step_count"] == 16
        assert len(runtime_report["step_records"]) == 16
        assert runtime_report["particle_count"] == 64
        assert runtime_report["final_particle_summary"]["region_counts"] == (
            expected_region_counts[canal_id]
        )
        assert report["final_particle_summary"]["region_counts"] == expected_region_counts[canal_id]
        assert report["final_nystagmus_proxy"]["axis_token"] == expected_axis_tokens[canal_id]
        assert report["final_nystagmus_proxy"]["proxy_policy"] == (
            "educational_proxy_not_clinical_sign"
        )
        assert len(report["final_visualization_frame"]["particle_tracks"]) == 64

    posterior_report = run_single_canal_particle_fluid_runtime_v1_smoke("posterior")
    horizontal_report = run_single_canal_particle_fluid_runtime_v1_smoke("horizontal")
    assert "horizontal_duct" not in posterior_report["final_particle_summary"]["region_counts"]
    assert "utricular_arm" not in posterior_report["final_particle_summary"]["region_counts"]
    assert "posterior_duct" not in horizontal_report["final_particle_summary"]["region_counts"]
    assert "common_crus" not in horizontal_report["final_particle_summary"]["region_counts"]

    with pytest.raises(ValueError):
        run_single_canal_particle_fluid_runtime_v1_smoke("anterior")


@requires_source
def test_particle_fluid_runtime_v1_builds_textbook_constraints_for_common_single_canals() -> None:
    expected_foundation_component = {
        "posterior": "posterior_single_canal_foundation",
        "horizontal": "horizontal_single_canal_foundation",
    }
    expected_key_anchors = {
        "posterior": {
            "korean_pscc_pathophysiology_foundation",
            "korean_pscc_dix_hallpike_mechanics",
            "korean_pscc_dix_hallpike_flow_to_cupula",
            "korean_pscc_upbeat_torsional_proxy",
            "oxford_positional_nystagmus_vog_context",
        },
        "horizontal": {
            "korean_lscc_roll_test_foundation",
            "korean_lscc_roll_test_timeline",
            "korean_lscc_roll_test_nystagmus_proxy",
            "korean_lscc_roll_test_visualization_context",
            "korean_lscc_head_shaking_jam_context",
        },
    }

    for canal_id in COMMON_SINGLE_CANAL_BPPV_IDS:
        profile = build_single_canal_textbook_constraint_profile(canal_id)

        assert profile["status"] == SINGLE_CANAL_TEXTBOOK_CONSTRAINT_STATUS
        assert profile["canal_id"] == canal_id
        assert profile["canal_foundation_component"] == (
            expected_foundation_component[canal_id]
        )
        assert set(expected_key_anchors[canal_id]) <= set(profile["required_anchor_ids"])
        assert set(expected_key_anchors[canal_id]) <= set(profile["canal_specific_anchor_ids"])
        assert profile["textbook_foundation_summary"]["base_textbook_keys"] == [
            "korean_bppv_conquer_2024_typed_markdown",
            "oxford_vertigo_imbalance_bppv_ch19",
        ]
        assert profile["textbook_foundation_summary"]["korean_typed_markdown_count"] == 162
        assert profile["textbook_foundation_summary"][
            "vertigo_imbalance_content_chunk_count"
        ] == 39
        assert profile["active_runtime_mechanism"] == "canalolithiasis_particle_transport_proxy"
        assert profile["cupulolithiasis_runtime_status"] == (
            "textbook_split_recorded_boundary_context_only_no_separate_solver_v1"
        )
        assert {item["mechanism_token"] for item in profile["mechanism_constraints"]} == {
            "canalolithiasis",
            "cupulolithiasis",
        }
        assert profile["runtime_constraint_flags"] == {
            "textbook_constraint_profile_created": True,
            "canalolithiasis_particle_transport_proxy_created": True,
            "cupulolithiasis_separate_solver_created": False,
        }
        assert profile["fail_closed_boundary"]["cupulolithiasis_separate_solver_created"] is False
        assert profile["fail_closed_boundary"]["clinical_output_authorized"] is False
        assert profile["fail_closed_boundary"][
            "diagnostic_or_laterality_output_created"
        ] is False
        assert profile["fail_closed_boundary"]["recommendation_output_created"] is False
        assert profile["fail_closed_boundary"]["patient_data_included"] is False

        component_anchor_ids = profile["component_anchor_ids"]
        for component in profile["required_runtime_components"]:
            assert component_anchor_ids[component]
        assert component_anchor_ids[expected_foundation_component[canal_id]]

    with pytest.raises(ValueError):
        build_single_canal_textbook_constraint_profile("right_horizontal")

    with pytest.raises(ValueError):
        build_single_canal_textbook_constraint_profile("anterior")


def test_particle_fluid_runtime_v1_exposes_multiple_canal_type_inventory() -> None:
    report = run_multiple_canal_bppv_type_inventory_v1_smoke()

    assert report["status"] == MULTIPLE_CANAL_BPPV_TYPE_INVENTORY_V1_STATUS
    assert report["taxonomy_axes"]["topology"] == list(MULTIPLE_CANAL_TOPOLOGY_TYPES)
    assert report["taxonomy_axes"]["mechanism"] == list(MULTIPLE_CANAL_MECHANISM_SLOTS)
    assert report["scenario_type_count"] == 11
    assert report["guard_results"] == list(MULTIPLE_CANAL_TYPE_INVENTORY_V1_GUARDS)
    assert report["next_runtime_starter_scenario_keys"] == [
        "same_labyrinth_posterior_horizontal",
        "dual_labyrinth_bilateral_posterior",
    ]
    assert report["runtime_design_requirement"] == (
        "multiple_canal_episode_must_build_independent_canal_site_states_under_one_"
        "neutral_nonclinical_episode"
    )
    assert report["neutral_labyrinth_site_tokens_only"] is True
    assert report["multiple_canal_episode_runtime_created"] is False
    assert report["clinical_output_authorized"] is False
    assert report["diagnostic_or_laterality_output_created"] is False
    assert report["recommendation_output_created"] is False
    assert report["patient_data_included"] is False

    scenarios = {scenario["scenario_key"]: scenario for scenario in report["scenario_types"]}
    assert set(scenarios) == {
        "same_labyrinth_posterior_horizontal",
        "dual_labyrinth_bilateral_posterior",
        "same_labyrinth_posterior_anterior",
        "same_labyrinth_horizontal_anterior",
        "same_labyrinth_posterior_horizontal_anterior",
        "dual_labyrinth_bilateral_horizontal",
        "dual_labyrinth_bilateral_anterior",
        "dual_labyrinth_crossed_posterior_horizontal",
        "dual_labyrinth_crossed_posterior_anterior",
        "dual_labyrinth_crossed_horizontal_anterior",
        "dual_labyrinth_mixed_multi_canal",
    }
    assert scenarios["same_labyrinth_posterior_horizontal"]["implementation_priority"] == "p0"
    assert scenarios["same_labyrinth_posterior_horizontal"]["canal_sites"] == [
        "labyrinth_1.posterior",
        "labyrinth_1.horizontal",
    ]
    assert scenarios["same_labyrinth_posterior_horizontal"]["canal_ids"] == [
        "posterior",
        "horizontal",
    ]
    assert scenarios["dual_labyrinth_bilateral_posterior"]["implementation_priority"] == "p0"
    assert scenarios["dual_labyrinth_bilateral_posterior"]["canal_sites"] == [
        "labyrinth_1.posterior",
        "labyrinth_2.posterior",
    ]


def test_particle_fluid_runtime_v1_multiple_canal_inventory_keeps_neutral_site_tokens() -> None:
    report = run_multiple_canal_bppv_type_inventory_v1_smoke()
    supported_canals = set(SUPPORTED_CANAL_IDS)
    source_anchor_keys = {anchor["source_key"] for anchor in report["source_anchors"]}

    assert {
        "von_brevern_2015_barany_mc_bppv_criteria",
        "tomaz_2009_concomitant_different_canals",
        "zhu_2021_objective_findings_mc_bppv",
        "alfarghal_2023_mc_bppv_systematic_review",
    } <= source_anchor_keys

    for scenario in report["scenario_types"]:
        assert len(scenario["canal_sites"]) >= 2
        assert len(scenario["canal_sites"]) == len(scenario["canal_ids"])
        assert len(scenario["mechanism_slots"]) == len(scenario["canal_ids"])
        assert set(scenario["canal_ids"]) <= supported_canals
        assert scenario["topology"] in MULTIPLE_CANAL_TOPOLOGY_TYPES
        assert scenario["implementation_priority"] in {"p0", "p1", "p2", "p3"}
        assert scenario["source_anchor_keys"]
        for canal_site, canal_id, mechanism_slot in zip(
            scenario["canal_sites"],
            scenario["canal_ids"],
            scenario["mechanism_slots"],
        ):
            assert canal_site in {
                "labyrinth_1.posterior",
                "labyrinth_1.horizontal",
                "labyrinth_1.anterior",
                "labyrinth_2.posterior",
                "labyrinth_2.horizontal",
                "labyrinth_2.anterior",
            }
            assert canal_site.endswith(f".{canal_id}")
            assert "left" not in canal_site
            assert "right" not in canal_site
            assert "canalithiasis_or_cupulolithiasis" in mechanism_slot


def test_particle_fluid_runtime_v1_builds_same_labyrinth_posterior_horizontal_episode() -> None:
    report = run_multiple_canal_particle_fluid_episode_v1_smoke()

    assert report["status"] == MULTIPLE_CANAL_EPISODE_PARTICLE_FLUID_RUNTIME_V1_STATUS
    assert report["scenario_key"] == "same_labyrinth_posterior_horizontal"
    assert report["scenario_type"]["implementation_priority"] == "p0"
    assert report["scenario_mode"] == (
        "same_labyrinth_two_canal_particle_fluid_episode_educational"
    )
    assert report["topology"] == "same_labyrinth_two_canal"
    assert report["canal_sites"] == [
        "labyrinth_1.posterior",
        "labyrinth_1.horizontal",
    ]
    assert report["canal_ids"] == ["posterior", "horizontal"]
    assert report["neutral_labyrinth_tokens"] == ["labyrinth_1"]
    assert report["canal_site_state_count"] == 2
    assert report["shared_episode_clock_step_count"] == 16
    assert report["episode_frame_count"] == 16
    assert report["particle_count_per_canal_site"] == 64
    assert report["total_particle_count"] == 128
    assert report["guard_results"] == list(MULTIPLE_CANAL_EPISODE_RUNTIME_V1_GUARDS)
    assert report["independent_canal_site_states_created"] is True
    assert report["same_labyrinth_episode_created"] is True
    assert report["dual_labyrinth_episode_created"] is False
    assert report["multiple_canal_episode_runtime_created"] is True
    assert report["shared_neutral_episode_clock_created"] is True
    assert report["axis_separated_proxy_composition_created"] is True
    assert report["single_canal_particle_count_expansion_used"] is False
    assert report["neutral_labyrinth_site_tokens_only"] is True
    assert report["no_left_right_laterality"] is True
    assert report["clinical_output_authorized"] is False
    assert report["diagnostic_or_laterality_output_created"] is False
    assert report["recommendation_output_created"] is False
    assert report["patient_data_included"] is False

    site_summaries = report["site_summaries"]
    assert set(site_summaries) == {"labyrinth_1.posterior", "labyrinth_1.horizontal"}
    assert site_summaries["labyrinth_1.posterior"]["canal_id"] == "posterior"
    assert site_summaries["labyrinth_1.horizontal"]["canal_id"] == "horizontal"
    assert site_summaries["labyrinth_1.posterior"]["final_particle_summary"]["region_counts"] == {
        "ampulla": 0,
        "posterior_duct": 43,
        "common_crus": 18,
        "utricle": 3,
    }
    assert site_summaries["labyrinth_1.horizontal"]["final_particle_summary"]["region_counts"] == {
        "ampulla": 0,
        "horizontal_duct": 43,
        "utricular_arm": 17,
        "utricle": 4,
    }
    for site_summary in site_summaries.values():
        assert site_summary["step_count"] == 16
        assert site_summary["particle_count"] == 64
        assert site_summary["independent_particle_ensemble_created"] is True
        assert site_summary["independent_fluid_coupling_created"] is True
        assert site_summary["independent_cupula_response_created"] is True
        assert site_summary["independent_nystagmus_proxy_created"] is True
        assert site_summary["mandatory_component_status"] == {
            component: True for component in MANDATORY_COMPONENTS
        }

    final_proxy = report["final_axis_separated_nystagmus_proxy"]
    assert final_proxy["composition_policy"] == (
        "axis_separated_components_not_clinical_vector_sum"
    )
    assert final_proxy["clinical_vector_sum_created"] is False
    assert final_proxy["diagnostic_laterality_inference_created"] is False
    assert final_proxy["axis_component_count"] == 2
    assert final_proxy["site_axis_components"]["labyrinth_1.posterior"]["axis_token"] == (
        "posterior_canal_axis"
    )
    assert final_proxy["site_axis_components"]["labyrinth_1.horizontal"]["axis_token"] == (
        "horizontal_canal_axis"
    )
    assert final_proxy["site_axis_components"]["labyrinth_1.posterior"][
        "slow_phase_velocity_proxy"
    ] == 0.144385
    assert final_proxy["site_axis_components"]["labyrinth_1.horizontal"][
        "slow_phase_velocity_proxy"
    ] == 0.157498


def test_particle_fluid_runtime_v1_builds_dual_labyrinth_bilateral_posterior_episode() -> None:
    report = run_multiple_canal_particle_fluid_episode_v1_smoke(
        "dual_labyrinth_bilateral_posterior"
    )

    assert report["status"] == MULTIPLE_CANAL_EPISODE_PARTICLE_FLUID_RUNTIME_V1_STATUS
    assert report["scenario_key"] == "dual_labyrinth_bilateral_posterior"
    assert report["scenario_type"]["implementation_priority"] == "p0"
    assert report["scenario_mode"] == (
        "dual_labyrinth_same_canal_particle_fluid_episode_educational"
    )
    assert report["topology"] == "dual_labyrinth_same_canal"
    assert report["canal_sites"] == [
        "labyrinth_1.posterior",
        "labyrinth_2.posterior",
    ]
    assert report["canal_ids"] == ["posterior", "posterior"]
    assert report["neutral_labyrinth_tokens"] == ["labyrinth_1", "labyrinth_2"]
    assert report["canal_site_state_count"] == 2
    assert report["shared_episode_clock_step_count"] == 16
    assert report["episode_frame_count"] == 16
    assert report["particle_count_per_canal_site"] == 64
    assert report["total_particle_count"] == 128
    assert report["guard_results"] == list(MULTIPLE_CANAL_EPISODE_RUNTIME_V1_GUARDS)
    assert report["independent_canal_site_states_created"] is True
    assert report["same_labyrinth_episode_created"] is False
    assert report["dual_labyrinth_episode_created"] is True
    assert report["multiple_canal_episode_runtime_created"] is True
    assert report["shared_neutral_episode_clock_created"] is True
    assert report["axis_separated_proxy_composition_created"] is True
    assert report["single_canal_particle_count_expansion_used"] is False
    assert report["neutral_labyrinth_site_tokens_only"] is True
    assert report["no_left_right_laterality"] is True
    assert report["clinical_output_authorized"] is False
    assert report["diagnostic_or_laterality_output_created"] is False
    assert report["recommendation_output_created"] is False
    assert report["patient_data_included"] is False

    expected_region_counts = {
        "ampulla": 0,
        "posterior_duct": 43,
        "common_crus": 18,
        "utricle": 3,
    }
    site_summaries = report["site_summaries"]
    assert set(site_summaries) == {"labyrinth_1.posterior", "labyrinth_2.posterior"}
    for canal_site, site_summary in site_summaries.items():
        assert site_summary["canal_site"] == canal_site
        assert site_summary["canal_id"] == "posterior"
        assert site_summary["neutral_labyrinth_token"] in {"labyrinth_1", "labyrinth_2"}
        assert site_summary["step_count"] == 16
        assert site_summary["particle_count"] == 64
        assert site_summary["final_particle_summary"]["region_counts"] == expected_region_counts
        assert site_summary["final_nystagmus_proxy"]["axis_token"] == "posterior_canal_axis"
        assert site_summary["independent_particle_ensemble_created"] is True
        assert site_summary["independent_fluid_coupling_created"] is True
        assert site_summary["independent_cupula_response_created"] is True
        assert site_summary["independent_nystagmus_proxy_created"] is True

    final_proxy = report["final_axis_separated_nystagmus_proxy"]
    assert final_proxy["composition_policy"] == (
        "axis_separated_components_not_clinical_vector_sum"
    )
    assert final_proxy["clinical_vector_sum_created"] is False
    assert final_proxy["diagnostic_laterality_inference_created"] is False
    assert final_proxy["axis_component_count"] == 2
    assert final_proxy["site_axis_components"] == {
        "labyrinth_1.posterior": {
            "axis_token": "posterior_canal_axis",
            "slow_phase_velocity_proxy": 0.144385,
            "direction_token": "canal_aligned_positive",
        },
        "labyrinth_2.posterior": {
            "axis_token": "posterior_canal_axis",
            "slow_phase_velocity_proxy": 0.144385,
            "direction_token": "canal_aligned_positive",
        },
    }


def test_particle_fluid_runtime_v1_multiple_canal_episode_supports_p0_starters_only() -> None:
    assert SUPPORTED_MULTIPLE_CANAL_EPISODE_KEYS == (
        "same_labyrinth_posterior_horizontal",
        "dual_labyrinth_bilateral_posterior",
    )

    with pytest.raises(ValueError):
        run_multiple_canal_particle_fluid_episode_v1_smoke("left_posterior_horizontal")

    with pytest.raises(ValueError):
        run_multiple_canal_particle_fluid_episode_v1_smoke("same_labyrinth_posterior_anterior")


def test_particle_fluid_runtime_v1_stays_fail_closed() -> None:
    report = run_particle_fluid_runtime_v1_smoke()
    config = report["config"]

    assert config["literal_provenance"] == "synthetic_scaled_non_source_nonclinical"
    assert config["source_value_policy"] == "no_source_numeric_values_imported"
    assert config["source_geometry_policy"] == "synthetic_normalized_geometry_only"
    assert config["materialization_mode"] == "in_memory_only"
    assert config["dependency_profile"] == "stdlib_only"
    assert config["patient_data_policy"] == "no_patient_data_access"
    assert config["clinical_output_policy"] == "nonclinical_proxy_only"
    for field in FAIL_CLOSED_FALSE_FIELDS:
        assert report[field] is False
    for record in report["step_records"]:
        assert record["literal_provenance"] == "synthetic_scaled_non_source_nonclinical"
        assert record["source_value_policy"] == "no_source_numeric_values_imported"
        assert record["clinical_output_policy"] == "nonclinical_proxy_only"


def test_particle_fluid_runtime_v1_rejects_unsafe_or_overreaching_inputs() -> None:
    unsafe_configs = [
        ParticleFluidRuntimeV1Config(literal_provenance="source_table_values"),
        ParticleFluidRuntimeV1Config(particle_count=15),
        ParticleFluidRuntimeV1Config(particle_count=257),
        ParticleFluidRuntimeV1Config(particle_gravity_gain=1.5),
        ParticleFluidRuntimeV1Config(source_value_policy="source_numeric_values_imported"),
        ParticleFluidRuntimeV1Config(source_geometry_policy="source_geometry_imported"),
        ParticleFluidRuntimeV1Config(dependency_profile="cfd_engine_required"),
        ParticleFluidRuntimeV1Config(patient_data_policy="patient_data_access"),
        ParticleFluidRuntimeV1Config(clinical_output_policy="clinical_recommendation"),
        ParticleFluidRuntimeV1Config(canal_id="left_posterior"),
        ParticleFluidRuntimeV1Config(canal_id="diagnostic_horizontal"),
    ]
    for config in unsafe_configs:
        with pytest.raises(ValueError):
            config.validate()

    unsafe_geometry = CanalGeometry(
        canal_id="posterior",
        centerline=(
            CanalPoint(0.0, 0.0, 0.0, 0.0),
            CanalPoint(0.2, 0.1, 0.1, 0.1),
            CanalPoint(0.4, 0.2, 0.2, 0.2),
            CanalPoint(1.0, 0.3, 0.3, 0.3),
        ),
        regions=(
            CanalRegion("ampulla", 0.0, 0.2),
            CanalRegion("common_crus", 0.2, 0.5),
            CanalRegion("posterior_duct", 0.5, 0.9),
            CanalRegion("utricle", 0.9, 1.0),
        ),
        cupula_position_norm=0.08,
        utricle_entry_norm=0.9,
    )
    with pytest.raises(ValueError):
        unsafe_geometry.validate()

    with pytest.raises(ValueError):
        build_particle_fluid_runtime_v1_report(
            config=ParticleFluidRuntimeV1Config(canal_id="horizontal"),
            geometry=build_default_posterior_canal_geometry(),
        )

    with pytest.raises(ValueError):
        build_synthetic_canal_geometry("right_anterior")


def test_particle_fluid_runtime_v1_uses_stdlib_only_imports() -> None:
    for path in CODE_FILES:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imports: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                assert node.module is not None
                imports.add(node.module)
        assert imports <= ALLOWED_IMPORTS
