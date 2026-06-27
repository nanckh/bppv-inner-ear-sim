"""Synthetic horizontal-cupulolithiasis solver v1 (nonclinical, non-source).

The horizontal cupulolithiasis area had a fully prepared solver-input contract
(``horizontal_cupulolithiasis_solver_input_contract``) but no solver runtime:
``particle_fluid_runtime_v1`` only models canalithiasis particle transport and
explicitly records the cupulolithiasis split ``separate_solver_not_promoted``.

This module fills that gap with the defining cupulolithiasis mechanism: otoconia
adhered to the cupula make it denser than the surrounding endolymph, so gravity
drives a **persistent (non-fatiguing) cupula deflection** while a head posture is
held - unlike canalithiasis, where the free particle settles and the deflection
decays back toward baseline.

The implementation is deterministic, scaled, and dimensionless. It imports no
source-derived numeric parameters or geometry, performs no observer-frame or
fast/slow-phase clinical conversion, and emits no diagnosis, laterality, or
treatment output. It consumes the neutral solver-input rows (Ewald-law polarity
and attachment-site tokens) and produces a quantitative cupula-deflection and
canal-local nystagmus-proxy trajectory whose qualitative signature is then
validated against the contract tokens.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Final

from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_solver_input_contract import (
    HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_STATUS,
    build_horizontal_cupulolithiasis_solver_input_contract_report,
    build_horizontal_cupulolithiasis_solver_input_rows,
    validate_horizontal_cupulolithiasis_solver_input_contract_report,
)


HORIZONTAL_CUPULOLITHIASIS_SYNTHETIC_SOLVER_V1_STATUS: Final[str] = (
    "horizontal_cupulolithiasis_synthetic_solver_v1_ready_nonclinical_educational"
)
HORIZONTAL_CUPULOLITHIASIS_SYNTHETIC_SOLVER_V1_DATE: Final[str] = "2026-06-21"

ROUNDING_PLACES: Final[int] = 6

# Scaled, dimensionless model constants (no source-derived values).
HOLD_STEP_COUNT: Final[int] = 8
LOAD_FACTOR: Final[float] = 0.8  # plateau deflection magnitude for a loaded cupula
RELAXATION_ALPHA: Final[float] = 0.5  # per-step approach to the gravity steady state
ONSET_TRANSIENT_GAIN: Final[float] = 0.3  # brief flow impulse at a posture change
TRANSIENT_DECAY: Final[float] = 0.5  # per-step decay of the onset transient
NYSTAGMUS_GAIN: Final[float] = 1.0  # canal-local slow-phase proxy gain
PERSISTENCE_RATIO_FLOOR: Final[float] = 0.9  # end-of-hold vs plateau (non-fatiguing)
# A canalithiasis cupula (free particle settles) would relax toward this steady
# state during the hold; cupulolithiasis must stay far from it.
CANALITHIASIS_CONTRAST_STEADY_STATE: Final[float] = 0.0

EXCITATION_SIGN: Final[dict[str, int]] = {
    "excitatory_proxy": 1,
    "inhibitory_proxy": -1,
}
ATTACHMENT_SIGN: Final[dict[str, int]] = {
    "cupula_canal_side": 1,
    "cupula_utricular_side": -1,
}

SYNTHETIC_PHYSICS_ACTIVE_FLAGS: Final[tuple[str, ...]] = (
    "cupula_deflection_trajectory_created",
    "gravity_projection_created",
    "persistent_cupula_response_created",
    "canal_local_nystagmus_proxy_created",
)
RED_LANE_CLOSED_FLAGS: Final[tuple[str, ...]] = (
    "free_particle_trajectory_created",
    "coordinate_transform_created",
    "source_derived_numeric_parameters_promoted",
    "source_derived_geometry_promoted",
    "clinical_experience_parameters_promoted",
    "fast_slow_phase_conversion_created",
    "observer_view_conversion_created",
    "clinical_sign_output_created",
    "diagnostic_or_laterality_output_created",
    "treatment_recommendation_output_created",
    "patient_specific_inference_created",
    "patient_data_included",
)


def _round(value: float) -> float:
    return round(value, ROUNDING_PLACES)


@dataclass(frozen=True)
class CupulolithiasisSolverStep:
    """One synthetic solver step: posture drive, cupula deflection, proxy."""

    step_index: int
    time_norm: float
    posture_drive: float
    gravity_steady_state: float
    cupula_deflection: float
    onset_transient_component: float
    nystagmus_proxy: float
    phase_label: str

    def as_dict(self) -> dict[str, float | int | str]:
        return {
            "step_index": self.step_index,
            "time_norm": _round(self.time_norm),
            "posture_drive": _round(self.posture_drive),
            "gravity_steady_state": _round(self.gravity_steady_state),
            "cupula_deflection": _round(self.cupula_deflection),
            "onset_transient_component": _round(self.onset_transient_component),
            "nystagmus_proxy": _round(self.nystagmus_proxy),
            "phase_label": self.phase_label,
        }


@dataclass
class CupulolithiasisScenarioResult:
    """Solved trajectory and qualitative verification for one input row."""

    solver_input_key: str
    attachment_site_token: str
    excitation_inhibition_token: str
    response_family_token: str
    maneuver_step_pattern_token: str
    excitation_sign: int
    attachment_sign: int
    plateau_deflection: float
    end_hold_deflection: float
    persistence_ratio: float
    is_persistent: bool
    onset_transient_magnitude: float
    nystagmus_plateau: float
    nystagmus_sign: int
    canalithiasis_contrast_gap: float
    steps: tuple[CupulolithiasisSolverStep, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict[str, object]:
        return {
            "solver_input_key": self.solver_input_key,
            "attachment_site_token": self.attachment_site_token,
            "excitation_inhibition_token": self.excitation_inhibition_token,
            "response_family_token": self.response_family_token,
            "maneuver_step_pattern_token": self.maneuver_step_pattern_token,
            "excitation_sign": self.excitation_sign,
            "attachment_sign": self.attachment_sign,
            "plateau_deflection": _round(self.plateau_deflection),
            "end_hold_deflection": _round(self.end_hold_deflection),
            "persistence_ratio": _round(self.persistence_ratio),
            "is_persistent": self.is_persistent,
            "onset_transient_magnitude": _round(self.onset_transient_magnitude),
            "nystagmus_plateau": _round(self.nystagmus_plateau),
            "nystagmus_sign": self.nystagmus_sign,
            "canalithiasis_contrast_gap": _round(self.canalithiasis_contrast_gap),
            "step_count": len(self.steps),
            "steps": [step.as_dict() for step in self.steps],
        }


def _is_active_row(row: dict[str, object]) -> bool:
    return str(row.get("excitation_inhibition_token")) in EXCITATION_SIGN


def solve_cupulolithiasis_scenario(
    row: dict[str, object],
) -> CupulolithiasisScenarioResult:
    """Run the loaded-cupula dynamics for one active solver-input row."""

    excitation_token = str(row["excitation_inhibition_token"])
    attachment_token = str(row["attachment_site_token"])
    if excitation_token not in EXCITATION_SIGN:
        raise ValueError(f"non-active row routed to solver: {excitation_token}")
    if attachment_token not in ATTACHMENT_SIGN:
        raise ValueError(f"unknown attachment site token: {attachment_token}")

    excitation_sign = EXCITATION_SIGN[excitation_token]
    attachment_sign = ATTACHMENT_SIGN[attachment_token]
    plateau = excitation_sign * LOAD_FACTOR

    steps: list[CupulolithiasisSolverStep] = []
    deflection = 0.0
    transient = 0.0
    previous_drive = 0.0
    total_steps = HOLD_STEP_COUNT + 1
    for step_index in range(total_steps):
        # Step 0 is the neutral pre-maneuver posture; the rest hold the test
        # posture so the loaded cupula sees a sustained gravity component.
        posture_drive = 0.0 if step_index == 0 else 1.0
        gravity_steady_state = excitation_sign * LOAD_FACTOR * posture_drive

        drive_change = posture_drive - previous_drive
        if drive_change != 0.0:
            transient += ONSET_TRANSIENT_GAIN * excitation_sign * drive_change
        # Persistent component relaxes toward the gravity steady state and stays
        # there (non-fatiguing); the onset transient decays away on top of it.
        deflection += (gravity_steady_state - deflection) * RELAXATION_ALPHA
        transient *= TRANSIENT_DECAY

        total_deflection = deflection + transient
        nystagmus_proxy = attachment_sign * NYSTAGMUS_GAIN * total_deflection
        phase_label = "neutral_pre_maneuver" if step_index == 0 else "held_test_posture"
        steps.append(
            CupulolithiasisSolverStep(
                step_index=step_index,
                time_norm=step_index / HOLD_STEP_COUNT,
                posture_drive=posture_drive,
                gravity_steady_state=gravity_steady_state,
                cupula_deflection=total_deflection,
                onset_transient_component=transient,
                nystagmus_proxy=nystagmus_proxy,
                phase_label=phase_label,
            )
        )
        previous_drive = posture_drive

    end_hold_deflection = steps[-1].cupula_deflection
    persistence_ratio = (
        end_hold_deflection / plateau if plateau != 0.0 else 0.0
    )
    onset_transient_magnitude = max(abs(step.onset_transient_component) for step in steps)
    nystagmus_plateau = attachment_sign * NYSTAGMUS_GAIN * plateau
    nystagmus_sign = attachment_sign * excitation_sign
    canalithiasis_contrast_gap = abs(
        end_hold_deflection - CANALITHIASIS_CONTRAST_STEADY_STATE
    )
    is_persistent = persistence_ratio >= PERSISTENCE_RATIO_FLOOR

    return CupulolithiasisScenarioResult(
        solver_input_key=str(row["solver_input_key"]),
        attachment_site_token=attachment_token,
        excitation_inhibition_token=excitation_token,
        response_family_token=str(row["response_family_token"]),
        maneuver_step_pattern_token=str(row["maneuver_step_pattern_token"]),
        excitation_sign=excitation_sign,
        attachment_sign=attachment_sign,
        plateau_deflection=plateau,
        end_hold_deflection=end_hold_deflection,
        persistence_ratio=persistence_ratio,
        is_persistent=is_persistent,
        onset_transient_magnitude=onset_transient_magnitude,
        nystagmus_plateau=nystagmus_plateau,
        nystagmus_sign=nystagmus_sign,
        canalithiasis_contrast_gap=canalithiasis_contrast_gap,
        steps=tuple(steps),
    )


def _build_qualitative_verification(
    results: list[CupulolithiasisScenarioResult],
) -> dict[str, object]:
    """Check the trajectories realize the contract's qualitative tokens."""

    by_key = {result.solver_input_key: result for result in results}
    all_persistent = all(result.is_persistent for result in results)
    all_apogeotropic = all(
        result.response_family_token == "apogeotropic_persistent_proxy"
        for result in results
    )
    # Attachment-site direction reversal: canal-side and utricular-side scenarios
    # at the same posture produce opposite-sign nystagmus proxies.
    site_down_reversal = (
        "solver_input_canal_side_site_down" in by_key
        and "solver_input_utricular_side_site_down" in by_key
        and by_key["solver_input_canal_side_site_down"].nystagmus_sign
        == -by_key["solver_input_utricular_side_site_down"].nystagmus_sign
    )
    site_up_reversal = (
        "solver_input_canal_side_site_up" in by_key
        and "solver_input_utricular_side_site_up" in by_key
        and by_key["solver_input_canal_side_site_up"].nystagmus_sign
        == -by_key["solver_input_utricular_side_site_up"].nystagmus_sign
    )
    min_contrast_gap = min(
        result.canalithiasis_contrast_gap for result in results
    )
    return {
        "all_scenarios_persistent": all_persistent,
        "all_scenarios_apogeotropic_family": all_apogeotropic,
        "attachment_site_down_direction_reversal": site_down_reversal,
        "attachment_site_up_direction_reversal": site_up_reversal,
        "min_canalithiasis_contrast_gap": _round(min_contrast_gap),
        "distinct_from_canalithiasis_decay": min_contrast_gap
        >= PERSISTENCE_RATIO_FLOOR * LOAD_FACTOR,
    }


def build_horizontal_cupulolithiasis_synthetic_solver_report() -> dict[str, object]:
    """Solve all active cupulolithiasis input rows and return an in-memory report."""

    contract_report = build_horizontal_cupulolithiasis_solver_input_contract_report()
    contract_errors = validate_horizontal_cupulolithiasis_solver_input_contract_report(
        contract_report
    )
    if contract_errors:
        raise ValueError("; ".join(contract_errors))

    rows = [row.as_dict() for row in build_horizontal_cupulolithiasis_solver_input_rows()]
    active_rows = [row for row in rows if _is_active_row(row)]
    boundary_rows = [row for row in rows if not _is_active_row(row)]
    results = [solve_cupulolithiasis_scenario(row) for row in active_rows]

    verification = _build_qualitative_verification(results)
    report = {
        "status": HORIZONTAL_CUPULOLITHIASIS_SYNTHETIC_SOLVER_V1_STATUS,
        "solver_date": HORIZONTAL_CUPULOLITHIASIS_SYNTHETIC_SOLVER_V1_DATE,
        "solver_id": "horizontal_cupulolithiasis_synthetic_solver_v1",
        "canal_id": "horizontal",
        "mechanism": "cupula_adherent_otoconia_load_persistent_deflection",
        "solver_input_contract_status": contract_report["status"],
        "scaled_dimensionless_no_source_values": True,
        "model_constants": {
            "hold_step_count": HOLD_STEP_COUNT,
            "load_factor": LOAD_FACTOR,
            "relaxation_alpha": RELAXATION_ALPHA,
            "onset_transient_gain": ONSET_TRANSIENT_GAIN,
            "transient_decay": TRANSIENT_DECAY,
            "nystagmus_gain": NYSTAGMUS_GAIN,
            "persistence_ratio_floor": PERSISTENCE_RATIO_FLOOR,
        },
        "active_scenario_count": len(results),
        "boundary_row_count": len(boundary_rows),
        "scenario_results": [result.as_dict() for result in results],
        "qualitative_verification": verification,
        "synthetic_physics_active": {flag: True for flag in SYNTHETIC_PHYSICS_ACTIVE_FLAGS},
        "red_lane_closed": {flag: False for flag in RED_LANE_CLOSED_FLAGS},
        "runtime_physics_solver_created": True,
        "solver_step_created": True,
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "treatment_recommendation_output_created": False,
        "patient_data_included": False,
    }
    errors = validate_horizontal_cupulolithiasis_synthetic_solver_report(report)
    if errors:
        raise ValueError("; ".join(errors))
    return report


def validate_horizontal_cupulolithiasis_synthetic_solver_report(
    report: dict[str, object],
) -> list[str]:
    """Validate the synthetic cupulolithiasis solver report and its boundaries."""

    errors: list[str] = []
    if report.get("status") != HORIZONTAL_CUPULOLITHIASIS_SYNTHETIC_SOLVER_V1_STATUS:
        errors.append("status: unexpected")
    if report.get("canal_id") != "horizontal":
        errors.append("canal_id: must stay horizontal")
    if report.get("solver_input_contract_status") != (
        HORIZONTAL_CUPULOLITHIASIS_SOLVER_INPUT_CONTRACT_STATUS
    ):
        errors.append("solver_input_contract_status: dependency not ready")
    if report.get("active_scenario_count") != 4:
        errors.append("active_scenario_count: expected 4 active scenarios")

    results = report.get("scenario_results")
    if not isinstance(results, list) or not results:
        errors.append("scenario_results: missing")
    else:
        for result in results:
            key = result.get("solver_input_key", "?")
            if result.get("is_persistent") is not True:
                errors.append(f"{key}: cupulolithiasis deflection must be persistent")
            if result.get("response_family_token") != "apogeotropic_persistent_proxy":
                errors.append(f"{key}: response family token changed")
            expected_sign = int(result.get("attachment_sign", 0)) * int(
                result.get("excitation_sign", 0)
            )
            if result.get("nystagmus_sign") != expected_sign:
                errors.append(f"{key}: nystagmus sign inconsistent")

    verification = report.get("qualitative_verification", {})
    if not isinstance(verification, dict):
        errors.append("qualitative_verification: expected object")
    else:
        for key in (
            "all_scenarios_persistent",
            "all_scenarios_apogeotropic_family",
            "attachment_site_down_direction_reversal",
            "attachment_site_up_direction_reversal",
            "distinct_from_canalithiasis_decay",
        ):
            if verification.get(key) is not True:
                errors.append(f"qualitative_verification.{key}: expected true")

    active = report.get("synthetic_physics_active", {})
    if not isinstance(active, dict):
        errors.append("synthetic_physics_active: expected object")
    else:
        for flag in SYNTHETIC_PHYSICS_ACTIVE_FLAGS:
            if active.get(flag) is not True:
                errors.append(f"synthetic_physics_active.{flag}: expected true")

    closed = report.get("red_lane_closed", {})
    if not isinstance(closed, dict):
        errors.append("red_lane_closed: expected object")
    else:
        for flag in RED_LANE_CLOSED_FLAGS:
            if closed.get(flag) is not False:
                errors.append(f"red_lane_closed.{flag}: expected false")

    for false_field in (
        "clinical_output_authorized",
        "diagnostic_or_laterality_output_created",
        "treatment_recommendation_output_created",
        "patient_data_included",
    ):
        if report.get(false_field) is not False:
            errors.append(f"{false_field}: must be false")
    return errors


def main() -> None:
    """Print the synthetic cupulolithiasis solver report as JSON."""

    print(
        json.dumps(
            build_horizontal_cupulolithiasis_synthetic_solver_report(),
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
