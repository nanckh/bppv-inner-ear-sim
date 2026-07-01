from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox import (
    horizontal_cupulolithiasis_synthetic_solver_v1 as solver,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import source_library_available

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)

pytestmark = requires_source


REPO_ROOT = Path(__file__).resolve().parents[1]


def test_solver_report_is_valid_and_covers_active_rows() -> None:
    report = solver.build_horizontal_cupulolithiasis_synthetic_solver_report()

    assert report["status"] == (
        "horizontal_cupulolithiasis_synthetic_solver_v1_ready_nonclinical_educational"
    )
    assert report["canal_id"] == "horizontal"
    assert report["active_scenario_count"] == 4
    assert report["boundary_row_count"] == 1
    assert report["scaled_dimensionless_no_source_values"] is True
    assert (
        solver.validate_horizontal_cupulolithiasis_synthetic_solver_report(report) == []
    )


def test_cupulolithiasis_deflection_is_persistent_not_canalithiasis_decay() -> None:
    report = solver.build_horizontal_cupulolithiasis_synthetic_solver_report()

    for scenario in report["scenario_results"]:
        # The loaded cupula holds a sustained deflection while the posture is
        # held: the end-of-hold value stays close to the plateau (>= 0.9) and
        # far from the canalithiasis decay-to-zero steady state.
        assert scenario["is_persistent"] is True, scenario["solver_input_key"]
        assert scenario["persistence_ratio"] >= 0.9
        assert scenario["canalithiasis_contrast_gap"] >= 0.7

        deflections = [step["cupula_deflection"] for step in scenario["steps"]]
        assert deflections[0] == 0.0  # neutral pre-maneuver
        # end-of-hold magnitude must not have decayed back toward zero
        assert abs(deflections[-1]) > abs(deflections[1]) * 0.9


def test_attachment_site_produces_nystagmus_direction_reversal() -> None:
    report = solver.build_horizontal_cupulolithiasis_synthetic_solver_report()
    by_key = {s["solver_input_key"]: s for s in report["scenario_results"]}

    # Same posture, opposite attachment side -> opposite nystagmus proxy sign.
    assert (
        by_key["solver_input_canal_side_site_down"]["nystagmus_sign"]
        == -by_key["solver_input_utricular_side_site_down"]["nystagmus_sign"]
    )
    assert (
        by_key["solver_input_canal_side_site_up"]["nystagmus_sign"]
        == -by_key["solver_input_utricular_side_site_up"]["nystagmus_sign"]
    )
    verification = report["qualitative_verification"]
    assert verification["attachment_site_down_direction_reversal"] is True
    assert verification["attachment_site_up_direction_reversal"] is True
    assert verification["all_scenarios_apogeotropic_family"] is True


def test_solver_keeps_red_lane_closed() -> None:
    report = solver.build_horizontal_cupulolithiasis_synthetic_solver_report()

    assert report["runtime_physics_solver_created"] is True
    assert report["solver_step_created"] is True
    for flag in solver.RED_LANE_CLOSED_FLAGS:
        assert report["red_lane_closed"][flag] is False, flag
    assert report["red_lane_closed"]["source_derived_numeric_parameters_promoted"] is False
    assert report["red_lane_closed"]["observer_view_conversion_created"] is False
    assert report["red_lane_closed"]["fast_slow_phase_conversion_created"] is False
    assert report["clinical_output_authorized"] is False
    assert report["diagnostic_or_laterality_output_created"] is False
    assert report["treatment_recommendation_output_created"] is False
    assert report["patient_data_included"] is False


def test_solver_cli_outputs_json() -> None:
    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_synthetic_solver_v1",
        ],
        check=True,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    report = json.loads(completed.stdout)
    assert report["active_scenario_count"] == 4
    assert report["qualitative_verification"]["all_scenarios_persistent"] is True
