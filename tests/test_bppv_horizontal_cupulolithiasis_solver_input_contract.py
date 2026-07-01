from __future__ import annotations

import ast
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox.ewald_law_source_contract import (
    EWALD_LAW_SOURCE_CONTRACT_STATUS,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_event_sequence import (
    HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_solver_input_contract import (
    DISORDER_MECHANISM_TOKEN_ORDER,
    HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_GUARDS,
    HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_STATUS,
    HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_FAIL_CLOSED_BOUNDARY,
    PARTICLE_MODE_TOKEN_ORDER,
    POLARITY_TO_EWALD_PRIMITIVE,
    POLARITY_TO_FLOW_TOKEN,
    SOLVER_INPUT_ROW_ORDER,
    HorizontalCupulolithiasisSolverInputRow,
    build_horizontal_cupulolithiasis_solver_input_contract_report,
    build_horizontal_cupulolithiasis_solver_input_rows,
    validate_horizontal_cupulolithiasis_solver_input_contract_report,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import source_library_available

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)


REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_FILE = (
    REPO_ROOT
    / "src"
    / "bppv_sim_lab"
    / "physics_sandbox"
    / "horizontal_cupulolithiasis_solver_input_contract.py"
)
ALLOWED_IMPORTS = {
    "__future__",
    "dataclasses",
    "typing",
    "bppv_sim_lab.physics_sandbox.ewald_law_source_contract",
    "bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_event_sequence",
    "bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_state_schema",
}


@requires_source
def test_horizontal_cupulolithiasis_solver_input_report_is_guarded() -> None:
    report = build_horizontal_cupulolithiasis_solver_input_contract_report()

    assert report["status"] == HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_STATUS
    assert report["contract_date"] == "2026-06-09"
    assert report["contract_id"] == (
        "horizontal_cupulolithiasis_neutral_solver_input_contract"
    )
    assert report["canal_id"] == "horizontal"
    assert report["contract_scope"] == "neutral_solver_input_tokens_only_no_solver"
    assert report["ewald_law_dependency_status"] == EWALD_LAW_SOURCE_CONTRACT_STATUS
    assert report["event_sequence_dependency_status"] == (
        HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS
    )
    assert report["solver_input_row_order"] == list(SOLVER_INPUT_ROW_ORDER)
    assert report["disorder_mechanism_token_order"] == list(
        DISORDER_MECHANISM_TOKEN_ORDER
    )
    assert report["particle_mode_token_order"] == list(PARTICLE_MODE_TOKEN_ORDER)
    assert report["polarity_to_ewald_primitive"] == dict(POLARITY_TO_EWALD_PRIMITIVE)
    assert report["polarity_to_flow_token"] == dict(POLARITY_TO_FLOW_TOKEN)
    assert report["row_count"] == 5
    assert report["guard_results"] == list(
        HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_GUARDS
    )
    assert report["fail_closed_boundary"] == dict(
        HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_FAIL_CLOSED_BOUNDARY
    )
    assert validate_horizontal_cupulolithiasis_solver_input_contract_report(report) == []


@requires_source
def test_solver_input_maps_site_down_rows_to_horizontal_inhibition() -> None:
    report = build_horizontal_cupulolithiasis_solver_input_contract_report()
    rows = {row["solver_input_key"]: row for row in report["solver_input_rows"]}

    for key in (
        "solver_input_canal_side_site_down",
        "solver_input_utricular_side_site_down",
    ):
        assert rows[key]["cupula_deflection_token"] == "toward_canal_lumen_proxy"
        assert rows[key]["flow_polarity_token"] == (
            "ampullofugal_or_utriculofugal_flow_proxy"
        )
        assert rows[key]["ewald_primitive_key"] == (
            "horizontal_ampullofugal_inhibitory_proxy"
        )
        assert rows[key]["excitation_inhibition_token"] == "inhibitory_proxy"


@requires_source
def test_solver_input_maps_site_up_rows_to_horizontal_excitation() -> None:
    report = build_horizontal_cupulolithiasis_solver_input_contract_report()
    rows = {row["solver_input_key"]: row for row in report["solver_input_rows"]}

    for key in (
        "solver_input_canal_side_site_up",
        "solver_input_utricular_side_site_up",
    ):
        assert rows[key]["cupula_deflection_token"] == "toward_utricle_proxy"
        assert rows[key]["flow_polarity_token"] == (
            "ampullopetal_or_utriculopetal_flow_proxy"
        )
        assert rows[key]["ewald_primitive_key"] == (
            "horizontal_ampullopetal_excitatory_proxy"
        )
        assert rows[key]["excitation_inhibition_token"] == "excitatory_proxy"


@requires_source
def test_solver_input_preserves_attachment_site_response_pattern_difference() -> None:
    report = build_horizontal_cupulolithiasis_solver_input_contract_report()
    rows = {row["solver_input_key"]: row for row in report["solver_input_rows"]}
    summary = report["summary"]

    canal_down = rows["solver_input_canal_side_site_down"]
    utricular_down = rows["solver_input_utricular_side_site_down"]

    assert canal_down["attachment_site_token"] == "cupula_canal_side"
    assert utricular_down["attachment_site_token"] == "cupula_utricular_side"
    assert canal_down["response_family_token"] == "apogeotropic_persistent_proxy"
    assert utricular_down["response_family_token"] == "apogeotropic_persistent_proxy"
    assert canal_down["maneuver_step_pattern_token"] == (
        "persistent_then_transient_same_direction_proxy"
    )
    assert utricular_down["maneuver_step_pattern_token"] == (
        "persistent_direction_reversal_then_transient_proxy"
    )
    assert canal_down["maneuver_step_pattern_token"] != (
        utricular_down["maneuver_step_pattern_token"]
    )
    assert summary["active_row_count"] == 4
    assert summary["boundary_row_count"] == 1
    assert summary["shared_active_response_family"] == (
        "apogeotropic_persistent_proxy"
    )


@requires_source
def test_solver_input_keeps_boundary_row_nonemitting() -> None:
    report = build_horizontal_cupulolithiasis_solver_input_contract_report()
    rows = {row["solver_input_key"]: row for row in report["solver_input_rows"]}
    boundary = rows["solver_input_boundary_unspecified"]

    assert boundary["source_event_key"] == "boundary_unspecified_event"
    assert boundary["disorder_mechanism_token"] == "boundary_or_mimic_review_proxy"
    assert boundary["particle_mode_token"] == "particle_mode_not_promoted"
    assert boundary["attachment_site_token"] == "attachment_site_unspecified"
    assert boundary["flow_polarity_token"] == "flow_polarity_not_promoted"
    assert boundary["ewald_primitive_key"] == "ewald_primitive_not_promoted"
    assert boundary["excitation_inhibition_token"] == "excitation_not_promoted"
    assert boundary["response_family_token"] == "response_family_unspecified"


@requires_source
def test_solver_input_records_sources_without_body_text_values_or_runtime_outputs() -> None:
    report = build_horizontal_cupulolithiasis_solver_input_contract_report()

    for row in report["solver_input_rows"]:
        assert "body_text" not in row
        assert "excerpt" not in row
        assert "value" not in row
        assert "numeric_value" not in row
        assert row["source_basis_tokens"]
        assert row["runtime_scope"] == "nonclinical_solver_input_contract_only"

    fail_closed = report["fail_closed_boundary"]
    assert fail_closed["runtime_physics_solver_created"] is False
    assert fail_closed["solver_step_created"] is False
    assert fail_closed["particle_trajectory_created"] is False
    assert fail_closed["gravity_projection_created"] is False
    assert fail_closed["coordinate_transform_created"] is False
    assert fail_closed["clinical_sign_output_created"] is False
    assert fail_closed["diagnostic_or_laterality_output_created"] is False
    assert fail_closed["treatment_recommendation_output_created"] is False


def test_solver_input_objects_reject_runtime_and_mapping_overreach() -> None:
    unsafe_source = HorizontalCupulolithiasisSolverInputRow(
        solver_input_key="solver_input_canal_side_site_down",
        source_event_key="canal_side_site_down_event",
        canal_id="horizontal",
        disorder_mechanism_token="horizontal_cupulolithiasis_proxy",
        particle_mode_token="cupula_adherent_particle_load_proxy",
        attachment_site_token="cupula_canal_side",
        posture_context_token="loaded_site_down_proxy",
        cupula_deflection_token="toward_canal_lumen_proxy",
        flow_polarity_token="ampullofugal_or_utriculofugal_flow_proxy",
        ewald_primitive_key="horizontal_ampullofugal_inhibitory_proxy",
        excitation_inhibition_token="inhibitory_proxy",
        response_family_token="apogeotropic_persistent_proxy",
        maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
        source_basis_tokens=("patient_specific_source",),
    )
    with pytest.raises(ValueError):
        unsafe_source.validate()

    inconsistent_ewald = HorizontalCupulolithiasisSolverInputRow(
        solver_input_key="solver_input_canal_side_site_down",
        source_event_key="canal_side_site_down_event",
        canal_id="horizontal",
        disorder_mechanism_token="horizontal_cupulolithiasis_proxy",
        particle_mode_token="cupula_adherent_particle_load_proxy",
        attachment_site_token="cupula_canal_side",
        posture_context_token="loaded_site_down_proxy",
        cupula_deflection_token="toward_canal_lumen_proxy",
        flow_polarity_token="ampullofugal_or_utriculofugal_flow_proxy",
        ewald_primitive_key="horizontal_ampullopetal_excitatory_proxy",
        excitation_inhibition_token="inhibitory_proxy",
        response_family_token="apogeotropic_persistent_proxy",
        maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
        source_basis_tokens=("ewald_law_source_contract",),
    )
    with pytest.raises(ValueError):
        inconsistent_ewald.validate()


@requires_source
def test_solver_input_builder_order_matches_contract() -> None:
    rows = build_horizontal_cupulolithiasis_solver_input_rows()

    assert tuple(row.solver_input_key for row in rows) == SOLVER_INPUT_ROW_ORDER
    assert tuple(row.source_event_key for row in rows) == (
        "canal_side_site_down_event",
        "canal_side_site_up_event",
        "utricular_side_site_down_event",
        "utricular_side_site_up_event",
        "boundary_unspecified_event",
    )


def test_solver_input_contract_import_boundary_is_explicit() -> None:
    tree = ast.parse(CODE_FILE.read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)

    assert imported <= ALLOWED_IMPORTS
