"""Horizontal cupulolithiasis attachment event-sequence contract.

This module connects the nonclinical attachment-side nystagmus mapping to a
minimal event sequence:

attachment site -> gravity-loaded cupula deflection polarity ->
excitation/inhibition proxy -> maneuver-step response trajectory.

It does not create source-derived numeric parameters, source geometry,
clinical sign output, diagnosis, laterality inference, treatment guidance, or
patient-specific behavior.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_nystagmus_mapping import (
    HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS,
    MANEUVER_PATTERN_TOKEN_ORDER,
    POLARITY_TOKEN_ORDER,
    build_horizontal_cupulolithiasis_nystagmus_mapping_report,
    validate_horizontal_cupulolithiasis_nystagmus_mapping_report,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_state_schema import (
    HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS,
    HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS,
)


HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS: Final[str] = (
    "horizontal_cupulolithiasis_event_sequence_contract_ready_nonclinical"
)
HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_DATE: Final[str] = "2026-06-08"

EVENT_SEQUENCE_ORDER: Final[tuple[str, ...]] = (
    "canal_side_site_down_event",
    "canal_side_site_up_event",
    "utricular_side_site_down_event",
    "utricular_side_site_up_event",
    "boundary_unspecified_event",
)

POSTURE_CONTEXT_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "loaded_site_down_proxy",
    "loaded_site_up_proxy",
    "boundary_context_proxy",
)

DEFLECTION_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "toward_canal_lumen_proxy",
    "toward_utricle_proxy",
    "deflection_not_promoted",
)

EXCITATION_INHIBITION_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "inhibitory_proxy",
    "excitatory_proxy",
    "excitation_not_promoted",
)

HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_GUARDS: Final[tuple[str, ...]] = (
    "source_grounded_event_sequence_contract_only",
    "horizontal_canal_only",
    "cupulolithiasis_separate_from_canalithiasis",
    "attachment_site_to_deflection_to_response_path_explicit",
    "canal_side_and_utricular_side_trajectory_not_collapsed",
    "light_cupula_kept_as_mimic_boundary",
    "canal_jam_kept_as_boundary",
    "no_fast_slow_phase_conversion",
    "no_observer_view_conversion",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "no_patient_data_or_media_access",
    "no_left_right_laterality",
    "no_affected_side_inference",
    "no_diagnostic_canal_or_side_inference",
    "no_treatment_recommendation_output",
    "clinician_experience_layer_not_promoted",
)

HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_FAIL_CLOSED_BOUNDARY: Final[
    dict[str, bool]
] = {
    "horizontal_cupulolithiasis_event_sequence_contract_created": True,
    "runtime_physics_solver_created": False,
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


@dataclass(frozen=True)
class HorizontalCupulolithiasisEventSequenceStep:
    """One neutral event-sequence row for horizontal cupulolithiasis."""

    event_key: str
    attachment_site_token: str
    posture_context_token: str
    gravity_loaded_cupula_deflection_token: str
    polarity_token: str
    excitation_inhibition_token: str
    response_family_token: str
    maneuver_step_pattern_token: str
    source_basis_tokens: tuple[str, ...]
    runtime_scope: str = "nonclinical_event_sequence_contract_only"

    def validate(self) -> "HorizontalCupulolithiasisEventSequenceStep":
        if self.event_key not in EVENT_SEQUENCE_ORDER:
            raise ValueError("unknown event key")
        if self.attachment_site_token not in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "attachment_site_token"
        ]:
            raise ValueError("invalid attachment site token")
        if self.posture_context_token not in POSTURE_CONTEXT_TOKEN_ORDER:
            raise ValueError("invalid posture context token")
        if self.gravity_loaded_cupula_deflection_token not in DEFLECTION_TOKEN_ORDER:
            raise ValueError("invalid cupula deflection token")
        if self.polarity_token not in POLARITY_TOKEN_ORDER:
            raise ValueError("invalid polarity token")
        if self.excitation_inhibition_token not in EXCITATION_INHIBITION_TOKEN_ORDER:
            raise ValueError("invalid excitation/inhibition token")
        if self.response_family_token not in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "horizontal_response_family_token"
        ]:
            raise ValueError("invalid response family token")
        if self.maneuver_step_pattern_token not in MANEUVER_PATTERN_TOKEN_ORDER:
            raise ValueError("invalid maneuver-step pattern token")
        if not self.source_basis_tokens:
            raise ValueError("source basis tokens must be present")
        if self.runtime_scope != "nonclinical_event_sequence_contract_only":
            raise ValueError("event sequence must remain a nonclinical contract")

        joined = " ".join(
            (
                self.event_key,
                self.attachment_site_token,
                self.posture_context_token,
                self.gravity_loaded_cupula_deflection_token,
                self.polarity_token,
                self.excitation_inhibition_token,
                self.response_family_token,
                self.maneuver_step_pattern_token,
                self.runtime_scope,
                *self.source_basis_tokens,
            )
        ).lower()
        blocked = tuple(
            token
            for token in HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS
            if token in joined
        )
        if blocked:
            raise ValueError(f"blocked clinical/laterality token in event step: {blocked}")
        return self

    def as_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "event_key": self.event_key,
            "attachment_site_token": self.attachment_site_token,
            "posture_context_token": self.posture_context_token,
            "gravity_loaded_cupula_deflection_token": (
                self.gravity_loaded_cupula_deflection_token
            ),
            "polarity_token": self.polarity_token,
            "excitation_inhibition_token": self.excitation_inhibition_token,
            "response_family_token": self.response_family_token,
            "maneuver_step_pattern_token": self.maneuver_step_pattern_token,
            "source_basis_tokens": list(self.source_basis_tokens),
            "runtime_scope": self.runtime_scope,
        }


def build_horizontal_cupulolithiasis_event_sequence_steps() -> tuple[
    HorizontalCupulolithiasisEventSequenceStep, ...
]:
    """Return the neutral event sequence for attachment-site response mapping."""

    return (
        HorizontalCupulolithiasisEventSequenceStep(
            event_key="canal_side_site_down_event",
            attachment_site_token="cupula_canal_side",
            posture_context_token="loaded_site_down_proxy",
            gravity_loaded_cupula_deflection_token="toward_canal_lumen_proxy",
            polarity_token="utriculofugal_inhibitory_proxy",
            excitation_inhibition_token="inhibitory_proxy",
            response_family_token="apogeotropic_persistent_proxy",
            maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
            source_basis_tokens=(
                "oxford_vertigo_ch19_lc_apogeotropic_variant",
                "ramos_2019_where_are_particles",
            ),
        ),
        HorizontalCupulolithiasisEventSequenceStep(
            event_key="canal_side_site_up_event",
            attachment_site_token="cupula_canal_side",
            posture_context_token="loaded_site_up_proxy",
            gravity_loaded_cupula_deflection_token="toward_utricle_proxy",
            polarity_token="utriculopetal_excitatory_proxy",
            excitation_inhibition_token="excitatory_proxy",
            response_family_token="apogeotropic_persistent_proxy",
            maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
            source_basis_tokens=(
                "oxford_vertigo_ch19_lc_apogeotropic_variant",
                "ramos_2019_where_are_particles",
            ),
        ),
        HorizontalCupulolithiasisEventSequenceStep(
            event_key="utricular_side_site_down_event",
            attachment_site_token="cupula_utricular_side",
            posture_context_token="loaded_site_down_proxy",
            gravity_loaded_cupula_deflection_token="toward_canal_lumen_proxy",
            polarity_token="utriculofugal_inhibitory_proxy",
            excitation_inhibition_token="inhibitory_proxy",
            response_family_token="apogeotropic_persistent_proxy",
            maneuver_step_pattern_token="persistent_direction_reversal_then_transient_proxy",
            source_basis_tokens=(
                "zuma_maia_2020_lateral_canal_management",
                "ramos_2019_where_are_particles",
                "korean_bppv_conquer_2024_horizontal_cupulolithiasis",
            ),
        ),
        HorizontalCupulolithiasisEventSequenceStep(
            event_key="utricular_side_site_up_event",
            attachment_site_token="cupula_utricular_side",
            posture_context_token="loaded_site_up_proxy",
            gravity_loaded_cupula_deflection_token="toward_utricle_proxy",
            polarity_token="utriculopetal_excitatory_proxy",
            excitation_inhibition_token="excitatory_proxy",
            response_family_token="apogeotropic_persistent_proxy",
            maneuver_step_pattern_token="persistent_direction_reversal_then_transient_proxy",
            source_basis_tokens=(
                "zuma_maia_2020_lateral_canal_management",
                "ramos_2019_where_are_particles",
                "korean_bppv_conquer_2024_horizontal_cupulolithiasis",
            ),
        ),
        HorizontalCupulolithiasisEventSequenceStep(
            event_key="boundary_unspecified_event",
            attachment_site_token="attachment_site_unspecified",
            posture_context_token="boundary_context_proxy",
            gravity_loaded_cupula_deflection_token="deflection_not_promoted",
            polarity_token="polarity_not_promoted",
            excitation_inhibition_token="excitation_not_promoted",
            response_family_token="response_family_unspecified",
            maneuver_step_pattern_token="not_attachment_site_specific",
            source_basis_tokens=(
                "light_cupula_review_boundary",
                "canal_jam_boundary_context",
            ),
        ),
    )


def build_horizontal_cupulolithiasis_event_sequence_report() -> dict[str, object]:
    """Build the event-sequence contract report."""

    mapping_report = build_horizontal_cupulolithiasis_nystagmus_mapping_report()
    mapping_errors = validate_horizontal_cupulolithiasis_nystagmus_mapping_report(
        mapping_report
    )
    if mapping_errors:
        raise ValueError("; ".join(mapping_errors))
    if mapping_report.get("status") != HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS:
        raise ValueError("horizontal cupulolithiasis nystagmus mapping is not ready")

    steps = tuple(
        step.validate()
        for step in build_horizontal_cupulolithiasis_event_sequence_steps()
    )
    if tuple(step.event_key for step in steps) != EVENT_SEQUENCE_ORDER:
        raise ValueError("event sequence order changed")

    return {
        "status": HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS,
        "sequence_date": HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_DATE,
        "sequence_id": "horizontal_cupulolithiasis_attachment_event_sequence",
        "canal_id": "horizontal",
        "sequence_scope": "attachment_to_deflection_to_excitation_to_trajectory_tokens_only",
        "mapping_dependency_status": mapping_report["status"],
        "event_sequence_order": list(EVENT_SEQUENCE_ORDER),
        "posture_context_token_order": list(POSTURE_CONTEXT_TOKEN_ORDER),
        "deflection_token_order": list(DEFLECTION_TOKEN_ORDER),
        "excitation_inhibition_token_order": list(EXCITATION_INHIBITION_TOKEN_ORDER),
        "event_count": len(steps),
        "events": [step.as_dict() for step in steps],
        "attachment_pair_summary": _build_attachment_pair_summary(steps),
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "treatment_recommendation_output_created": False,
        "patient_data_included": False,
        "guard_results": list(HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_GUARDS),
        "fail_closed_boundary": dict(
            HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_FAIL_CLOSED_BOUNDARY
        ),
    }


def validate_horizontal_cupulolithiasis_event_sequence_report(
    report: dict[str, object],
) -> list[str]:
    """Validate that the event sequence stays nonclinical and source-grounded."""

    errors: list[str] = []
    if report.get("status") != HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_STATUS:
        errors.append("unexpected event sequence status")
    if report.get("canal_id") != "horizontal":
        errors.append("event sequence must stay horizontal")
    if report.get("sequence_scope") != (
        "attachment_to_deflection_to_excitation_to_trajectory_tokens_only"
    ):
        errors.append("sequence scope changed")
    if report.get("mapping_dependency_status") != (
        HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS
    ):
        errors.append("mapping dependency is not ready")
    if report.get("event_sequence_order") != list(EVENT_SEQUENCE_ORDER):
        errors.append("event sequence order changed")
    if report.get("posture_context_token_order") != list(POSTURE_CONTEXT_TOKEN_ORDER):
        errors.append("posture context tokens changed")
    if report.get("deflection_token_order") != list(DEFLECTION_TOKEN_ORDER):
        errors.append("deflection tokens changed")
    if report.get("excitation_inhibition_token_order") != list(
        EXCITATION_INHIBITION_TOKEN_ORDER
    ):
        errors.append("excitation/inhibition tokens changed")
    if report.get("event_count") != len(EVENT_SEQUENCE_ORDER):
        errors.append("event count mismatch")
    if report.get("guard_results") != list(HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_GUARDS):
        errors.append("guard results changed")
    if report.get("fail_closed_boundary") != (
        HORIZONTAL_CUPULOLITHIASIS_EVENT_SEQUENCE_FAIL_CLOSED_BOUNDARY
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

    events = report.get("events")
    if not isinstance(events, list) or len(events) != len(EVENT_SEQUENCE_ORDER):
        errors.append("events missing or wrong length")
    else:
        event_by_key: dict[str, dict[str, object]] = {}
        for event in events:
            if not isinstance(event, dict):
                errors.append("event row must be an object")
                continue
            key = event.get("event_key")
            if not isinstance(key, str):
                errors.append("event row missing key")
                continue
            event_by_key[key] = event
            try:
                HorizontalCupulolithiasisEventSequenceStep(
                    event_key=str(event.get("event_key")),
                    attachment_site_token=str(event.get("attachment_site_token")),
                    posture_context_token=str(event.get("posture_context_token")),
                    gravity_loaded_cupula_deflection_token=str(
                        event.get("gravity_loaded_cupula_deflection_token")
                    ),
                    polarity_token=str(event.get("polarity_token")),
                    excitation_inhibition_token=str(
                        event.get("excitation_inhibition_token")
                    ),
                    response_family_token=str(event.get("response_family_token")),
                    maneuver_step_pattern_token=str(
                        event.get("maneuver_step_pattern_token")
                    ),
                    source_basis_tokens=tuple(
                        str(token)
                        for token in event.get("source_basis_tokens", ())
                    ),
                    runtime_scope=str(event.get("runtime_scope")),
                ).validate()
            except (TypeError, ValueError) as exc:
                errors.append(f"{key}: invalid event row: {exc}")
            for blocked in ("body_text", "excerpt", "value"):
                if blocked in event:
                    errors.append(f"{key}: blocked source field {blocked}")
        if tuple(event_by_key) != EVENT_SEQUENCE_ORDER:
            errors.append("event order mismatch")
        _validate_event_semantics(event_by_key, errors)

    summary = report.get("attachment_pair_summary")
    if not isinstance(summary, dict):
        errors.append("attachment pair summary missing")
    else:
        if summary.get("canal_side_trajectory") != (
            "persistent_then_transient_same_direction_proxy"
        ):
            errors.append("canal-side summary trajectory changed")
        if summary.get("utricular_side_trajectory") != (
            "persistent_direction_reversal_then_transient_proxy"
        ):
            errors.append("utricular-side summary trajectory changed")
        if summary.get("shared_response_family") != "apogeotropic_persistent_proxy":
            errors.append("shared response family must stay apogeotropic")
    return errors


def _build_attachment_pair_summary(
    steps: tuple[HorizontalCupulolithiasisEventSequenceStep, ...],
) -> dict[str, str]:
    by_key = {step.event_key: step for step in steps}
    return {
        "canal_side_site_down_polarity": by_key[
            "canal_side_site_down_event"
        ].polarity_token,
        "canal_side_site_up_polarity": by_key[
            "canal_side_site_up_event"
        ].polarity_token,
        "utricular_side_site_down_polarity": by_key[
            "utricular_side_site_down_event"
        ].polarity_token,
        "utricular_side_site_up_polarity": by_key[
            "utricular_side_site_up_event"
        ].polarity_token,
        "canal_side_trajectory": by_key[
            "canal_side_site_down_event"
        ].maneuver_step_pattern_token,
        "utricular_side_trajectory": by_key[
            "utricular_side_site_down_event"
        ].maneuver_step_pattern_token,
        "shared_response_family": "apogeotropic_persistent_proxy",
    }


def _validate_event_semantics(
    event_by_key: dict[str, dict[str, object]],
    errors: list[str],
) -> None:
    canal_down = event_by_key.get("canal_side_site_down_event")
    canal_up = event_by_key.get("canal_side_site_up_event")
    utricular_down = event_by_key.get("utricular_side_site_down_event")
    utricular_up = event_by_key.get("utricular_side_site_up_event")
    boundary = event_by_key.get("boundary_unspecified_event")
    required = (canal_down, canal_up, utricular_down, utricular_up, boundary)
    if not all(isinstance(event, dict) for event in required):
        errors.append("event semantics require all event rows")
        return
    event_rows = (canal_down, canal_up, utricular_down, utricular_up)
    if any(event.get("response_family_token") != "apogeotropic_persistent_proxy" for event in event_rows):
        errors.append("attachment site events must stay apogeotropic")
    for event in (canal_down, utricular_down):
        if event.get("polarity_token") != "utriculofugal_inhibitory_proxy":
            errors.append(f"{event.get('event_key')}: site-down polarity changed")
        if event.get("excitation_inhibition_token") != "inhibitory_proxy":
            errors.append(f"{event.get('event_key')}: site-down excitation token changed")
    for event in (canal_up, utricular_up):
        if event.get("polarity_token") != "utriculopetal_excitatory_proxy":
            errors.append(f"{event.get('event_key')}: site-up polarity changed")
        if event.get("excitation_inhibition_token") != "excitatory_proxy":
            errors.append(f"{event.get('event_key')}: site-up excitation token changed")
    if canal_down.get("maneuver_step_pattern_token") == (
        utricular_down.get("maneuver_step_pattern_token")
    ):
        errors.append("canal-side and utricular-side trajectories must differ")
    if boundary.get("response_family_token") != "response_family_unspecified":
        errors.append("boundary event must not emit a response family")
