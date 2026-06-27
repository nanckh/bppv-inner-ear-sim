from __future__ import annotations

import pytest

from bppv_sim_lab.physics_sandbox.physics_engine_selection import (
    ENGINE_SELECTION_SOURCE_RATIONALE,
    NEXT_IMPLEMENTATION_GATE,
    PHYSICS_ENGINE_SELECTION_FAIL_CLOSED_BOUNDARY,
    PHYSICS_ENGINE_SELECTION_GUARDS,
    PHYSICS_ENGINE_SELECTION_STATUS,
    EngineSelectionRow,
    build_physics_engine_selection_report,
    validate_physics_engine_selection_report,
)


def test_physics_engine_selection_keeps_python_reference_first_and_taichi_second() -> None:
    report = build_physics_engine_selection_report()

    assert report["status"] == PHYSICS_ENGINE_SELECTION_STATUS
    assert report["decision_date"] == "2026-06-08"
    assert report["decision_scope"] == "engine_selection_contract_no_dependency_no_runtime"
    assert report["primary_runtime_decision"] == (
        "python_reference_first_taichi_candidate_second"
    )
    assert report["selected_first_accelerator_candidate"] == "taichi"
    assert report["next_implementation_gate"] == NEXT_IMPLEMENTATION_GATE
    assert validate_physics_engine_selection_report(report) == []

    priorities = report["priority_by_engine"]
    assert priorities["python_reference_layer"] == "p0"
    assert priorities["taichi"] == "p1"
    assert priorities["nvidia_warp"] == "p2"


def test_physics_engine_selection_assigns_visualization_and_validation_roles() -> None:
    report = build_physics_engine_selection_report()
    roles = report["role_by_engine"]

    assert roles["taichi"] == (
        "first_custom_particle_fluid_cupula_physics_accelerator_candidate"
    )
    assert roles["unity_or_threejs"] == (
        "education_visualization_and_maneuver_interaction_layer"
    )
    assert roles["comsol_or_openfoam"] == (
        "high_fidelity_cfd_or_particle_tracing_benchmark_layer"
    )
    assert report["core_solver_not_selected"] == ["unity_or_threejs", "comsol_or_openfoam"]
    assert report["visualization_layer_candidates"] == ["threejs", "unity"]
    assert report["validation_benchmark_candidates"] == ["comsol", "openfoam"]


def test_physics_engine_selection_records_source_rationale_without_promoting_values() -> None:
    report = build_physics_engine_selection_report()

    assert report["source_rationale"] == [
        dict(item) for item in ENGINE_SELECTION_SOURCE_RATIONALE
    ]
    source_keys = {item["source_key"] for item in report["source_rationale"]}
    assert {
        "bhandari_2021_bppv_simulation",
        "bhandari_2021_simulator_limitation",
        "bppv_viewer_unity_anatomy_education",
        "obrist_hegemann_2008_fluid_particle_dynamics",
        "rajguru_ifediba_rabbitt_2004_3d_biomechanics",
        "comsol_particle_tracing_documentation",
        "taichi_documentation",
        "nvidia_warp_documentation",
    } == source_keys
    for item in report["source_rationale"]:
        assert "body_text" not in item
        assert "excerpt" not in item
        assert item["decision_use"]


def test_physics_engine_selection_stays_fail_closed() -> None:
    report = build_physics_engine_selection_report()

    assert report["guard_results"] == list(PHYSICS_ENGINE_SELECTION_GUARDS)
    assert report["fail_closed_boundary"] == dict(PHYSICS_ENGINE_SELECTION_FAIL_CLOSED_BOUNDARY)
    fail_closed = report["fail_closed_boundary"]
    assert fail_closed["physics_engine_selection_contract_created"] is True
    assert fail_closed["taichi_dependency_added"] is False
    assert fail_closed["warp_dependency_added"] is False
    assert fail_closed["unity_project_created"] is False
    assert fail_closed["comsol_or_openfoam_solver_created"] is False
    assert fail_closed["physics_engine_runtime_created"] is False
    assert fail_closed["source_derived_numeric_parameters_promoted"] is False
    assert fail_closed["source_derived_geometry_promoted"] is False
    assert fail_closed["patient_specific_inference_created"] is False
    assert fail_closed["diagnostic_or_laterality_output_created"] is False
    assert fail_closed["treatment_recommendation_output_created"] is False


def test_engine_selection_row_rejects_runtime_or_dependency_creation() -> None:
    unsafe_rows = [
        EngineSelectionRow(
            "taichi",
            "p1",
            "custom physics",
            "preferred",
            "taichi_runtime_created",
        ),
        EngineSelectionRow(
            "nvidia_warp",
            "p2",
            "gpu physics",
            "later",
            "warp_dependency_added",
        ),
        EngineSelectionRow(
            "unity_or_threejs",
            "p3_visualization",
            "visualization",
            "later",
            "unity_project_created",
        ),
    ]

    for row in unsafe_rows:
        with pytest.raises(ValueError):
            row.validate()
