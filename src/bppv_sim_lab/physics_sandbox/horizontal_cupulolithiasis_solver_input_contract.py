"""Horizontal cupulolithiasis neutral solver-input contract.

This adapter connects source-backed law tokens and event-sequence rows into
neutral solver input rows. It is not a physics solver and does not create
source-derived values, source geometry, clinical signs, diagnosis, laterality,
treatment guidance, or patient-specific behavior.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from bppv_sim_lab.physics_sandbox.ewald_law_source_contract import (
    EWALD_LAW_PRIMITIVE_ORDER,
    EWALD_LAW_SOURCE_CONTRACT_STATUS,
    build_ewald_law_source_contract_report,
    validate_ewald_law_source_contract_report,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_event_sequence import (
    EVENT_SEQUENCE_ORDER,
    HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS,
    build_horizontal_cupulolithiasis_event_sequence_report,
    validate_horizontal_cupulolithiasis_event_sequence_report,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_state_schema import (
    HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS,
    HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS,
)


HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_STATUS: Final[str] = (
    "horizontal_cupulolithiasis_solver_input_contract_ready_nonclinical"
)
HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_DATE: Final[str] = "2026-06-09"

SOLVER_INPUT_ROW_ORDER: Final[tuple[str, ...]] = (
    "solver_input_canal_side_site_down",
    "solver_input_canal_side_site_up",
    "solver_input_utricular_side_site_down",
    "solver_input_utricular_side_site_up",
    "solver_input_boundary_unspecified",
)

DISORDER_MECHANISM_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "horizontal_cupulolithiasis_proxy",
    "boundary_or_mimic_review_proxy",
)

PARTICLE_MODE_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "cupula_adherent_particle_load_proxy",
    "particle_mode_not_promoted",
)

SOLVER_ADAPTER_SCOPE_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "nonclinical_solver_input_contract_only",
)

POLARITY_TO_EWALD_PRIMITIVE: Final[dict[str, str]] = {
    "utriculofugal_inhibitory_proxy": "horizontal_ampullofugal_inhibitory_proxy",
    "utriculopetal_excitatory_proxy": "horizontal_ampullopetal_excitatory_proxy",
    "polarity_not_promoted": "ewald_primitive_not_promoted",
}

POLARITY_TO_FLOW_TOKEN: Final[dict[str, str]] = {
    "utriculofugal_inhibitory_proxy": "ampullofugal_or_utriculofugal_flow_proxy",
    "utriculopetal_excitatory_proxy": "ampullopetal_or_utriculopetal_flow_proxy",
    "polarity_not_promoted": "flow_polarity_not_promoted",
}

HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_GUARDS: Final[tuple[str, ...]] = (
    "neutral_solver_input_contract_only",
    "ewald_law_dependency_required",
    "event_sequence_dependency_required",
    "horizontal_canal_only",
    "cupulolithiasis_separate_from_canalithiasis",
    "polarity_to_ewald_primitive_path_explicit",
    "attachment_site_to_solver_input_path_explicit",
    "canal_side_and_utricular_side_trajectory_not_collapsed",
    "boundary_rows_do_not_emit_solver_behavior",
    "no_runtime_physics_solver_created",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "no_gravity_projection_or_coordinate_transform",
    "no_particle_trajectory_created",
    "no_fast_slow_phase_conversion",
    "no_observer_view_conversion",
    "no_patient_data_or_media_access",
    "no_left_right_laterality",
    "no_affected_side_inference",
    "no_diagnostic_canal_or_side_inference",
    "no_treatment_recommendation_output",
)

HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_FAIL_CLOSED_BOUNDARY: Final[dict[str, bool]] = {
    "horizontal_cupulolithiasis_solver_input_contract_created": True,
    "runtime_physics_solver_created": False,
    "solver_step_created": False,
    "particle_trajectory_created": False,
    "gravity_projection_created": False,
    "coordinate_transform_created": False,
    "clinical_sign_output_created": False,
    "fast_slow_phase_conversion_created": False,
    "observer_view_conversion_created": False,
    "source_derived_numeric_parameters_promoted": False,
    "source_derived_geometry_promoted": False,
    "clinical_experience_parameters_promoted": False,
    "patient_specific_inference_created": False,
    "diagnostic_or_laterality_output_created": False,
    "treatment_recommendation_output_created": False,
}

BLOCKED_SOLVER_INPUT_FIELD_TOKENS: Final[tuple[str, ...]] = (
    *HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS,
    "coordinate_transform",
    "gravity_vector",
    "trajectory",
    "solver_step",
    "numeric_value",
    "parameter_value",
)


@dataclass(frozen=True)
class HorizontalCupulolithiasisSolverInputRow:
    """One nonclinical row that a future solver may consume."""

    solver_input_key: str
    source_event_key: str
    canal_id: str
    disorder_mechanism_token: str
    particle_mode_token: str
    attachment_site_token: str
    posture_context_token: str
    cupula_deflection_token: str
    flow_polarity_token: str
    ewald_primitive_key: str
    excitation_inhibition_token: str
    response_family_token: str
    maneuver_step_pattern_token: str
    source_basis_tokens: tuple[str, ...]
    runtime_scope: str = "nonclinical_solver_input_contract_only"

    def validate(self) -> "HorizontalCupulolithiasisSolverInputRow":
        if self.solver_input_key not in SOLVER_INPUT_ROW_ORDER:
            raise ValueError("unknown solver input key")
        if self.source_event_key not in EVENT_SEQUENCE_ORDER:
            raise ValueError("unknown source event key")
        if self.canal_id != "horizontal":
            raise ValueError("solver input contract must stay horizontal")
        if self.disorder_mechanism_token not in DISORDER_MECHANISM_TOKEN_ORDER:
            raise ValueError("invalid disorder mechanism token")
        if self.particle_mode_token not in PARTICLE_MODE_TOKEN_ORDER:
            raise ValueError("invalid particle mode token")
        if self.attachment_site_token not in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "attachment_site_token"
        ]:
            raise ValueError("invalid attachment site token")
        if self.ewald_primitive_key not in (
            *EWALD_LAW_PRIMITIVE_ORDER,
            "ewald_primitive_not_promoted",
        ):
            raise ValueError("invalid Ewald primitive key")
        if self.response_family_token not in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "horizontal_response_family_token"
        ]:
            raise ValueError("invalid response family token")
        if self.runtime_scope not in SOLVER_ADAPTER_SCOPE_TOKEN_ORDER:
            raise ValueError("solver input row must remain nonclinical")
        if not self.source_basis_tokens:
            raise ValueError("source basis tokens must be present")
        joined = " ".join(
            (
                self.solver_input_key,
                self.source_event_key,
                self.canal_id,
                self.disorder_mechanism_token,
                self.particle_mode_token,
                self.attachment_site_token,
                self.posture_context_token,
                self.cupula_deflection_token,
                self.flow_polarity_token,
                self.ewald_primitive_key,
                self.excitation_inhibition_token,
                self.response_family_token,
                self.maneuver_step_pattern_token,
                self.runtime_scope,
                *self.source_basis_tokens,
            )
        ).lower()
        blocked = tuple(
            token for token in BLOCKED_SOLVER_INPUT_FIELD_TOKENS if token in joined
        )
        if blocked:
            raise ValueError(f"blocked solver-input token: {blocked}")
        _validate_row_polarity_consistency(self)
        return self

    def as_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "solver_input_key": self.solver_input_key,
            "source_event_key": self.source_event_key,
            "canal_id": self.canal_id,
            "disorder_mechanism_token": self.disorder_mechanism_token,
            "particle_mode_token": self.particle_mode_token,
            "attachment_site_token": self.attachment_site_token,
            "posture_context_token": self.posture_context_token,
            "cupula_deflection_token": self.cupula_deflection_token,
            "flow_polarity_token": self.flow_polarity_token,
            "ewald_primitive_key": self.ewald_primitive_key,
            "excitation_inhibition_token": self.excitation_inhibition_token,
            "response_family_token": self.response_family_token,
            "maneuver_step_pattern_token": self.maneuver_step_pattern_token,
            "source_basis_tokens": list(self.source_basis_tokens),
            "runtime_scope": self.runtime_scope,
        }


def build_horizontal_cupulolithiasis_solver_input_rows() -> tuple[
    HorizontalCupulolithiasisSolverInputRow, ...
]:
    """Build neutral solver-input rows from the event-sequence contract."""

    event_report = build_horizontal_cupulolithiasis_event_sequence_report()
    event_errors = validate_horizontal_cupulolithiasis_event_sequence_report(
        event_report
    )
    if event_errors:
        raise ValueError("; ".join(event_errors))
    if event_report.get("status") != HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS:
        raise ValueError("horizontal cupulolithiasis event sequence is not ready")

    event_by_key = {
        str(event["event_key"]): dict(event)
        for event in event_report["events"]
        if isinstance(event, dict)
    }
    return tuple(
        _event_to_solver_input_row(event_by_key[event_key], solver_key)
        for event_key, solver_key in zip(EVENT_SEQUENCE_ORDER, SOLVER_INPUT_ROW_ORDER)
    )


def build_horizontal_cupulolithiasis_solver_input_contract_report() -> dict[str, object]:
    """Build the nonclinical solver-input adapter contract."""

    ewald_report = build_ewald_law_source_contract_report()
    ewald_errors = validate_ewald_law_source_contract_report(ewald_report)
    if ewald_errors:
        raise ValueError("; ".join(ewald_errors))
    if ewald_report.get("status") != EWALD_LAW_SOURCE_CONTRACT_STATUS:
        raise ValueError("Ewald law source contract is not ready")

    event_report = build_horizontal_cupulolithiasis_event_sequence_report()
    event_errors = validate_horizontal_cupulolithiasis_event_sequence_report(
        event_report
    )
    if event_errors:
        raise ValueError("; ".join(event_errors))
    if event_report.get("status") != HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS:
        raise ValueError("horizontal cupulolithiasis event sequence is not ready")

    rows = tuple(
        row.validate() for row in build_horizontal_cupulolithiasis_solver_input_rows()
    )
    if tuple(row.solver_input_key for row in rows) != SOLVER_INPUT_ROW_ORDER:
        raise ValueError("solver input row order changed")

    return {
        "status": HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_STATUS,
        "contract_date": HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_DATE,
        "contract_id": "horizontal_cupulolithiasis_neutral_solver_input_contract",
        "canal_id": "horizontal",
        "contract_scope": "neutral_solver_input_tokens_only_no_solver",
        "ewald_law_dependency_status": ewald_report["status"],
        "event_sequence_dependency_status": event_report["status"],
        "solver_input_row_order": list(SOLVER_INPUT_ROW_ORDER),
        "disorder_mechanism_token_order": list(DISORDER_MECHANISM_TOKEN_ORDER),
        "particle_mode_token_order": list(PARTICLE_MODE_TOKEN_ORDER),
        "polarity_to_ewald_primitive": dict(POLARITY_TO_EWALD_PRIMITIVE),
        "polarity_to_flow_token": dict(POLARITY_TO_FLOW_TOKEN),
        "row_count": len(rows),
        "solver_input_rows": [row.as_dict() for row in rows],
        "summary": _build_solver_input_summary(rows),
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "treatment_recommendation_output_created": False,
        "patient_data_included": False,
        "guard_results": list(HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_GUARDS),
        "fail_closed_boundary": dict(
            HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_FAIL_CLOSED_BOUNDARY
        ),
    }


def validate_horizontal_cupulolithiasis_solver_input_contract_report(
    report: dict[str, object],
) -> list[str]:
    """Validate solver-input adapter contract boundaries and dependencies."""

    errors: list[str] = []
    if report.get("status") != HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_STATUS:
        errors.append("unexpected solver input contract status")
    if report.get("contract_scope") != "neutral_solver_input_tokens_only_no_solver":
        errors.append("contract scope changed")
    if report.get("canal_id") != "horizontal":
        errors.append("solver input contract must stay horizontal")
    if report.get("ewald_law_dependency_status") != EWALD_LAW_SOURCE_CONTRACT_STATUS:
        errors.append("Ewald law dependency is not ready")
    if report.get("event_sequence_dependency_status") != (
        HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS
    ):
        errors.append("event sequence dependency is not ready")
    if report.get("solver_input_row_order") != list(SOLVER_INPUT_ROW_ORDER):
        errors.append("solver input row order changed")
    if report.get("disorder_mechanism_token_order") != list(
        DISORDER_MECHANISM_TOKEN_ORDER
    ):
        errors.append("disorder mechanism token order changed")
    if report.get("particle_mode_token_order") != list(PARTICLE_MODE_TOKEN_ORDER):
        errors.append("particle mode token order changed")
    if report.get("polarity_to_ewald_primitive") != POLARITY_TO_EWALD_PRIMITIVE:
        errors.append("polarity-to-Ewald primitive mapping changed")
    if report.get("polarity_to_flow_token") != POLARITY_TO_FLOW_TOKEN:
        errors.append("polarity-to-flow mapping changed")
    if report.get("row_count") != len(SOLVER_INPUT_ROW_ORDER):
        errors.append("row count mismatch")
    if report.get("guard_results") != list(
        HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_GUARDS
    ):
        errors.append("guard results changed")
    if report.get("fail_closed_boundary") != (
        HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_FAIL_CLOSED_BOUNDARY
    ):
        errors.append("fail-closed boundary changed")

    for false_field in (
        "clinical_output_authorized",
        "diagnostic_or_laterality_output_created",
        "treatment_recommendation_output_created",
        "patient_data_included",
    ):
        if report.get(false_field) is not False:
            errors.append(f"{false_field}: must be false")

    rows = report.get("solver_input_rows")
    if not isinstance(rows, list) or len(rows) != len(SOLVER_INPUT_ROW_ORDER):
        errors.append("solver input rows missing or wrong length")
    else:
        row_by_key: dict[str, dict[str, object]] = {}
        for row in rows:
            if not isinstance(row, dict):
                errors.append("solver input row must be an object")
                continue
            key = row.get("solver_input_key")
            if not isinstance(key, str):
                errors.append("solver input row missing key")
                continue
            row_by_key[key] = row
            try:
                HorizontalCupulolithiasisSolverInputRow(
                    solver_input_key=str(row.get("solver_input_key")),
                    source_event_key=str(row.get("source_event_key")),
                    canal_id=str(row.get("canal_id")),
                    disorder_mechanism_token=str(row.get("disorder_mechanism_token")),
                    particle_mode_token=str(row.get("particle_mode_token")),
                    attachment_site_token=str(row.get("attachment_site_token")),
                    posture_context_token=str(row.get("posture_context_token")),
                    cupula_deflection_token=str(row.get("cupula_deflection_token")),
                    flow_polarity_token=str(row.get("flow_polarity_token")),
                    ewald_primitive_key=str(row.get("ewald_primitive_key")),
                    excitation_inhibition_token=str(
                        row.get("excitation_inhibition_token")
                    ),
                    response_family_token=str(row.get("response_family_token")),
                    maneuver_step_pattern_token=str(
                        row.get("maneuver_step_pattern_token")
                    ),
                    source_basis_tokens=tuple(
                        str(token) for token in row.get("source_basis_tokens", ())
                    ),
                    runtime_scope=str(row.get("runtime_scope")),
                ).validate()
            except (TypeError, ValueError) as exc:
                errors.append(f"{key}: invalid solver input row: {exc}")
            for blocked in ("body_text", "excerpt", "value", "numeric_value"):
                if blocked in row:
                    errors.append(f"{key}: blocked source/value field {blocked}")
        if tuple(row_by_key) != SOLVER_INPUT_ROW_ORDER:
            errors.append("solver input row order mismatch")
        _validate_solver_input_semantics(row_by_key, errors)

    summary = report.get("summary")
    if not isinstance(summary, dict):
        errors.append("summary missing")
    else:
        if summary.get("active_row_count") != 4:
            errors.append("summary active row count changed")
        if summary.get("boundary_row_count") != 1:
            errors.append("summary boundary row count changed")
        if summary.get("shared_active_response_family") != (
            "apogeotropic_persistent_proxy"
        ):
            errors.append("active response family changed")
        if summary.get("canal_side_trajectory") != (
            "persistent_then_transient_same_direction_proxy"
        ):
            errors.append("canal-side trajectory changed")
        if summary.get("utricular_side_trajectory") != (
            "persistent_direction_reversal_then_transient_proxy"
        ):
            errors.append("utricular-side trajectory changed")
    return errors


def _event_to_solver_input_row(
    event: dict[str, object],
    solver_key: str,
) -> HorizontalCupulolithiasisSolverInputRow:
    polarity_token = str(event["polarity_token"])
    is_boundary = str(event["event_key"]) == "boundary_unspecified_event"
    return HorizontalCupulolithiasisSolverInputRow(
        solver_input_key=solver_key,
        source_event_key=str(event["event_key"]),
        canal_id="horizontal",
        disorder_mechanism_token=(
            "boundary_or_mimic_review_proxy"
            if is_boundary
            else "horizontal_cupulolithiasis_proxy"
        ),
        particle_mode_token=(
            "particle_mode_not_promoted"
            if is_boundary
            else "cupula_adherent_particle_load_proxy"
        ),
        attachment_site_token=str(event["attachment_site_token"]),
        posture_context_token=str(event["posture_context_token"]),
        cupula_deflection_token=str(event["gravity_loaded_cupula_deflection_token"]),
        flow_polarity_token=POLARITY_TO_FLOW_TOKEN[polarity_token],
        ewald_primitive_key=POLARITY_TO_EWALD_PRIMITIVE[polarity_token],
        excitation_inhibition_token=str(event["excitation_inhibition_token"]),
        response_family_token=str(event["response_family_token"]),
        maneuver_step_pattern_token=str(event["maneuver_step_pattern_token"]),
        source_basis_tokens=(
            "ewald_law_source_contract",
            "horizontal_cupulolithiasis_event_sequence",
            *tuple(str(token) for token in event["source_basis_tokens"]),
        ),
    )


def _validate_row_polarity_consistency(
    row: HorizontalCupulolithiasisSolverInputRow,
) -> None:
    if row.source_event_key == "boundary_unspecified_event":
        if row.flow_polarity_token != "flow_polarity_not_promoted":
            raise ValueError("boundary row must not promote flow polarity")
        if row.ewald_primitive_key != "ewald_primitive_not_promoted":
            raise ValueError("boundary row must not promote an Ewald primitive")
        if row.excitation_inhibition_token != "excitation_not_promoted":
            raise ValueError("boundary row must not promote excitation/inhibition")
        return

    expected_flow = {
        "inhibitory_proxy": "ampullofugal_or_utriculofugal_flow_proxy",
        "excitatory_proxy": "ampullopetal_or_utriculopetal_flow_proxy",
    }[row.excitation_inhibition_token]
    expected_ewald = {
        "inhibitory_proxy": "horizontal_ampullofugal_inhibitory_proxy",
        "excitatory_proxy": "horizontal_ampullopetal_excitatory_proxy",
    }[row.excitation_inhibition_token]
    if row.flow_polarity_token != expected_flow:
        raise ValueError("solver input row flow polarity is inconsistent")
    if row.ewald_primitive_key != expected_ewald:
        raise ValueError("solver input row Ewald primitive is inconsistent")


def _build_solver_input_summary(
    rows: tuple[HorizontalCupulolithiasisSolverInputRow, ...],
) -> dict[str, object]:
    active_rows = tuple(
        row for row in rows if row.source_event_key != "boundary_unspecified_event"
    )
    boundary_rows = tuple(
        row for row in rows if row.source_event_key == "boundary_unspecified_event"
    )
    by_event = {row.source_event_key: row for row in rows}
    return {
        "active_row_count": len(active_rows),
        "boundary_row_count": len(boundary_rows),
        "shared_active_response_family": "apogeotropic_persistent_proxy",
        "canal_side_trajectory": by_event[
            "canal_side_site_down_event"
        ].maneuver_step_pattern_token,
        "utricular_side_trajectory": by_event[
            "utricular_side_site_down_event"
        ].maneuver_step_pattern_token,
        "active_ewald_primitives": sorted(
            {row.ewald_primitive_key for row in active_rows}
        ),
    }


def _validate_solver_input_semantics(
    row_by_key: dict[str, dict[str, object]],
    errors: list[str],
) -> None:
    canal_down = row_by_key.get("solver_input_canal_side_site_down")
    canal_up = row_by_key.get("solver_input_canal_side_site_up")
    utricular_down = row_by_key.get("solver_input_utricular_side_site_down")
    utricular_up = row_by_key.get("solver_input_utricular_side_site_up")
    boundary = row_by_key.get("solver_input_boundary_unspecified")
    required = (canal_down, canal_up, utricular_down, utricular_up, boundary)
    if not all(isinstance(row, dict) for row in required):
        errors.append("solver input semantics require all rows")
        return
    for row in (canal_down, utricular_down):
        if row.get("flow_polarity_token") != (
            "ampullofugal_or_utriculofugal_flow_proxy"
        ):
            errors.append(f"{row.get('solver_input_key')}: inhibitory flow changed")
        if row.get("ewald_primitive_key") != (
            "horizontal_ampullofugal_inhibitory_proxy"
        ):
            errors.append(f"{row.get('solver_input_key')}: inhibitory Ewald key changed")
    for row in (canal_up, utricular_up):
        if row.get("flow_polarity_token") != (
            "ampullopetal_or_utriculopetal_flow_proxy"
        ):
            errors.append(f"{row.get('solver_input_key')}: excitatory flow changed")
        if row.get("ewald_primitive_key") != (
            "horizontal_ampullopetal_excitatory_proxy"
        ):
            errors.append(f"{row.get('solver_input_key')}: excitatory Ewald key changed")
    if canal_down.get("maneuver_step_pattern_token") == (
        utricular_down.get("maneuver_step_pattern_token")
    ):
        errors.append("canal-side and utricular-side trajectories must differ")
    if boundary.get("ewald_primitive_key") != "ewald_primitive_not_promoted":
        errors.append("boundary row must not promote Ewald primitive")
    if boundary.get("response_family_token") != "response_family_unspecified":
        errors.append("boundary row must not emit response family")
