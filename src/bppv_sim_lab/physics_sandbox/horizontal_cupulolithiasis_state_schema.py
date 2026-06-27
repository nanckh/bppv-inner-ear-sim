"""Horizontal cupulolithiasis p0 state schema.

This module defines the first state shape for a future horizontal-canal
cupulolithiasis solver. It is schema-only: no dynamics, no source-derived
numeric values, no clinical diagnosis, no laterality inference, no treatment
recommendation, and no patient-specific behavior are created here.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from bppv_sim_lab.physics_sandbox.cupulolithiasis_solver_design import (
    CUPULOLITHIASIS_FAIL_CLOSED_BOUNDARY,
    CUPULOLITHIASIS_SOLVER_DESIGN_STATUS,
    build_cupulolithiasis_solver_design_report,
    validate_cupulolithiasis_solver_design_report,
)


HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_STATUS: Final[str] = (
    "horizontal_cupulolithiasis_p0_state_schema_ready_nonclinical"
)
HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_DATE: Final[str] = "2026-06-08"

HORIZONTAL_CUPULOLITHIASIS_P0_GUARDS: Final[tuple[str, ...]] = (
    "horizontal_cupulolithiasis_p0_schema_only",
    "cupula_adherent_particle_state_shape_only",
    "no_particle_transport_reuse_as_cupulolithiasis_solver",
    "no_runtime_step_function_created",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "no_patient_data_or_media_access",
    "neutral_canal_site_tokens_only",
    "no_left_right_laterality",
    "no_diagnostic_canal_or_side_inference",
    "no_treatment_recommendation_output",
    "clinician_experience_layer_schema_slots_only",
)

HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS: Final[dict[str, tuple[str, ...]]] = {
    "attachment_site_token": (
        "cupula_canal_side",
        "cupula_utricular_side",
        "cupula_distributed",
        "attachment_site_unspecified",
    ),
    "horizontal_response_family_token": (
        "apogeotropic_persistent_proxy",
        "geotropic_persistent_proxy",
        "direction_fixed_persistent_proxy",
        "response_family_unspecified",
    ),
    "jam_boundary_token": (
        "jam_not_modeled",
        "jam_possible_boundary",
        "obstruction_possible_boundary",
        "second_cupula_hypothesis_boundary",
    ),
    "mimic_boundary_token": (
        "mimic_not_assessed",
        "central_mimic_boundary",
        "light_cupula_boundary",
        "heavy_endolymph_boundary",
        "vestibular_hypofunction_boundary",
    ),
    "clinical_refinement_status": (
        "base_schema_only",
        "expert_layer_pending",
        "expert_layer_review_required",
    ),
}

HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS: Final[tuple[str, ...]] = (
    "neutral_canal_site_token",
    "adherent_particle_load_proxy",
    "attachment_site_token",
    "cupula_gravity_alignment_proxy",
    "sustained_deflection_proxy",
    "adaptation_decay_proxy",
    "persistent_nystagmus_proxy",
    "horizontal_response_family_token",
    "jam_boundary_token",
    "mimic_boundary_token",
    "clinical_refinement_status",
)

HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS: Final[tuple[str, ...]] = (
    "left",
    "right",
    "affected",
    "patient",
    "diagnosis",
    "treatment",
    "recommendation",
)

HORIZONTAL_CUPULOLITHIASIS_FAIL_CLOSED_BOUNDARY: Final[dict[str, bool]] = {
    **CUPULOLITHIASIS_FAIL_CLOSED_BOUNDARY,
    "horizontal_cupulolithiasis_state_schema_created": True,
    "horizontal_cupulolithiasis_runtime_solver_created": False,
    "horizontal_cupulolithiasis_step_function_created": False,
    "cupula_adherent_particle_dynamics_created": False,
    "source_derived_schema_defaults_created": False,
    "clinical_experience_defaults_created": False,
    "patient_specific_state_created": False,
    "diagnostic_or_laterality_output_created": False,
    "treatment_recommendation_output_created": False,
}


@dataclass(frozen=True)
class HorizontalCupulolithiasisStateField:
    """One field in the horizontal cupulolithiasis p0 schema."""

    field_key: str
    component: str
    value_domain: str
    source_layer: str
    clinical_layer_role: str
    runtime_status: str = "schema_only"

    def validate(self) -> "HorizontalCupulolithiasisStateField":
        if self.field_key not in HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS:
            raise ValueError(f"unknown horizontal cupulolithiasis state field: {self.field_key}")
        joined = " ".join(
            (
                self.field_key,
                self.component,
                self.value_domain,
                self.source_layer,
                self.clinical_layer_role,
            )
        ).lower()
        blocked = tuple(
            token
            for token in HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS
            if token in joined
        )
        if blocked:
            raise ValueError(f"blocked clinical/laterality token in state field: {blocked}")
        if self.runtime_status != "schema_only":
            raise ValueError("horizontal cupulolithiasis p0 fields must stay schema-only")
        if self.source_layer not in {
            "textbook_foundation",
            "paper_modeling",
            "clinician_experience_refinement",
            "textbook_plus_paper_modeling",
            "textbook_plus_clinician_refinement",
            "all_layers",
        }:
            raise ValueError("unknown state field source layer")
        return self

    def as_dict(self) -> dict[str, str]:
        return {
            "field_key": self.field_key,
            "component": self.component,
            "value_domain": self.value_domain,
            "source_layer": self.source_layer,
            "clinical_layer_role": self.clinical_layer_role,
            "runtime_status": self.runtime_status,
        }


HORIZONTAL_CUPULOLITHIASIS_STATE_FIELDS: Final[
    tuple[HorizontalCupulolithiasisStateField, ...]
] = (
    HorizontalCupulolithiasisStateField(
        "neutral_canal_site_token",
        "canal_specific_subtype_policy",
        "enum:horizontal_canal_site_1_only",
        "textbook_foundation",
        "keeps p0 schema neutral without side inference",
    ),
    HorizontalCupulolithiasisStateField(
        "adherent_particle_load_proxy",
        "cupula_adherent_particle_load",
        "unitless_symbolic_load_bucket_no_default_value",
        "textbook_plus_paper_modeling",
        "future expert layer may tune load categories after review",
    ),
    HorizontalCupulolithiasisStateField(
        "attachment_site_token",
        "cupula_adherent_particle_load",
        "enum:attachment_site_token",
        "textbook_foundation",
        "captures canal-side versus utricular-side attachment hypothesis without maneuver logic",
    ),
    HorizontalCupulolithiasisStateField(
        "cupula_gravity_alignment_proxy",
        "gravity_to_cupula_load_projection",
        "unitless_alignment_bucket_no_default_value",
        "textbook_plus_paper_modeling",
        "future expert layer may refine persistent-response direction context",
    ),
    HorizontalCupulolithiasisStateField(
        "sustained_deflection_proxy",
        "sustained_cupula_deflection_state",
        "unitless_deflection_bucket_no_default_value",
        "textbook_plus_paper_modeling",
        "captures sustained rather than paroxysmal response shape",
    ),
    HorizontalCupulolithiasisStateField(
        "adaptation_decay_proxy",
        "adaptation_decay_proxy",
        "unitless_adaptation_bucket_no_default_value",
        "textbook_plus_clinician_refinement",
        "future expert layer may refine fatigue or adaptation patterns",
    ),
    HorizontalCupulolithiasisStateField(
        "persistent_nystagmus_proxy",
        "persistent_nystagmus_proxy",
        "unitless_persistent_observation_proxy_no_default_value",
        "all_layers",
        "future expert layer may refine persistence and latency quality",
    ),
    HorizontalCupulolithiasisStateField(
        "horizontal_response_family_token",
        "canal_specific_subtype_policy",
        "enum:horizontal_response_family_token",
        "textbook_plus_clinician_refinement",
        "captures geotropic or apogeotropic proxy family without side inference",
    ),
    HorizontalCupulolithiasisStateField(
        "jam_boundary_token",
        "canal_jam_boundary_state",
        "enum:jam_boundary_token",
        "textbook_plus_clinician_refinement",
        "separates adherent-debris hypothesis from jam or obstruction boundary",
    ),
    HorizontalCupulolithiasisStateField(
        "mimic_boundary_token",
        "mimic_exclusion_boundary",
        "enum:mimic_boundary_token",
        "textbook_plus_clinician_refinement",
        "keeps central, light-cupula, and heavy-endolymph mimics explicit",
    ),
    HorizontalCupulolithiasisStateField(
        "clinical_refinement_status",
        "clinical_refinement_feature_layer",
        "enum:clinical_refinement_status",
        "clinician_experience_refinement",
        "marks expert refinement as pending rather than runtime-promoted",
    ),
)


def build_horizontal_cupulolithiasis_p0_state_schema_report() -> dict[str, object]:
    """Return the horizontal cupulolithiasis p0 state schema report."""

    design_report = build_cupulolithiasis_solver_design_report()
    design_errors = validate_cupulolithiasis_solver_design_report(design_report)
    if design_errors:
        raise ValueError("; ".join(design_errors))
    if design_report.get("status") != CUPULOLITHIASIS_SOLVER_DESIGN_STATUS:
        raise ValueError("cupulolithiasis solver design report is not ready")

    fields = tuple(field.validate() for field in HORIZONTAL_CUPULOLITHIASIS_STATE_FIELDS)
    field_keys = tuple(field.field_key for field in fields)
    if field_keys != HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS:
        raise ValueError("horizontal cupulolithiasis p0 schema fields are out of order")

    enum_fields = _build_enum_field_index(fields)
    return {
        "status": HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_STATUS,
        "schema_date": HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_DATE,
        "schema_id": "horizontal_cupulolithiasis_p0_state_schema",
        "canal_id": "horizontal",
        "implementation_priority": "p0",
        "schema_scope": "state_shape_only_no_runtime_dynamics",
        "design_dependency_status": design_report["status"],
        "design_dependency_next_gate": design_report["next_runtime_gate"],
        "field_count": len(fields),
        "required_field_keys": list(HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS),
        "state_fields": [field.as_dict() for field in fields],
        "enum_fields": enum_fields,
        "allowed_enums": {
            key: list(values)
            for key, values in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS.items()
        },
        "state_constructor_created": False,
        "runtime_step_function_created": False,
        "particle_transport_runtime_reused": False,
        "source_value_defaults_created": False,
        "clinical_experience_defaults_created": False,
        "neutral_canal_site_tokens_only": True,
        "no_left_right_laterality": True,
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "treatment_recommendation_output_created": False,
        "patient_data_included": False,
        "guard_results": list(HORIZONTAL_CUPULOLITHIASIS_P0_GUARDS),
        "fail_closed_boundary": dict(HORIZONTAL_CUPULOLITHIASIS_FAIL_CLOSED_BOUNDARY),
    }


def validate_horizontal_cupulolithiasis_p0_state_schema_report(
    report: dict[str, object],
) -> list[str]:
    """Validate the p0 horizontal cupulolithiasis schema boundary."""

    errors: list[str] = []
    if report.get("status") != HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_STATUS:
        errors.append("unexpected status")
    if report.get("canal_id") != "horizontal":
        errors.append("schema must stay horizontal")
    if report.get("implementation_priority") != "p0":
        errors.append("schema must stay p0")
    if report.get("field_count") != len(HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS):
        errors.append("field count mismatch")
    if report.get("required_field_keys") != list(HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS):
        errors.append("required field keys changed")
    if report.get("guard_results") != list(HORIZONTAL_CUPULOLITHIASIS_P0_GUARDS):
        errors.append("guard results changed")
    if report.get("fail_closed_boundary") != HORIZONTAL_CUPULOLITHIASIS_FAIL_CLOSED_BOUNDARY:
        errors.append("fail-closed boundary changed")

    for false_field in (
        "state_constructor_created",
        "runtime_step_function_created",
        "particle_transport_runtime_reused",
        "source_value_defaults_created",
        "clinical_experience_defaults_created",
        "clinical_output_authorized",
        "diagnostic_or_laterality_output_created",
        "treatment_recommendation_output_created",
        "patient_data_included",
    ):
        if report.get(false_field) is not False:
            errors.append(f"{false_field} must stay false")

    state_fields = report.get("state_fields")
    if not isinstance(state_fields, list):
        errors.append("state fields missing")
    else:
        field_keys = []
        for row in state_fields:
            if not isinstance(row, dict):
                errors.append("state field row is not a mapping")
                continue
            field_key = row.get("field_key")
            if not isinstance(field_key, str):
                errors.append("state field key missing")
                continue
            field_keys.append(field_key)
            if row.get("runtime_status") != "schema_only":
                errors.append(f"state field overpromoted: {field_key}")
            joined = " ".join(str(value) for value in row.values()).lower()
            blocked = tuple(
                token
                for token in HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS
                if token in joined
            )
            if blocked:
                errors.append(f"blocked token in state field {field_key}: {blocked}")
        if field_keys != list(HORIZONTAL_CUPULOLITHIASIS_REQUIRED_FIELD_KEYS):
            errors.append("state field order changed")

    enum_fields = report.get("enum_fields")
    if not isinstance(enum_fields, dict):
        errors.append("enum field index missing")
    else:
        for enum_key in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS:
            if enum_key not in enum_fields:
                errors.append(f"enum field missing: {enum_key}")
    return errors


def _build_enum_field_index(
    fields: tuple[HorizontalCupulolithiasisStateField, ...],
) -> dict[str, dict[str, object]]:
    index: dict[str, dict[str, object]] = {}
    for field in fields:
        if not field.value_domain.startswith("enum:"):
            continue
        enum_key = field.value_domain.split(":", 1)[1]
        if enum_key == "horizontal_canal_site_1_only":
            allowed_values = ("horizontal_canal_site_1",)
        else:
            allowed_values = HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[enum_key]
        index[field.field_key] = {
            "enum_key": enum_key,
            "allowed_values": list(allowed_values),
            "laterality_policy": "neutral_tokens_only",
        }
    return index
