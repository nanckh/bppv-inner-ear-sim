"""Symbolic no-patient physics sandbox contracts.

The package is deliberately not a physics solver. It records symbolic
placeholders and fail-closed guard states before any source-backed values,
engine integration, patient data, or clinical behavior is authorized.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


PHYSICS_SANDBOX_GUARDS: Final[tuple[str, ...]] = (
    "stdlib_only_imports",
    "symbolic_placeholders_only",
    "deterministic_in_memory_report",
    "no_patient_data_or_media_access",
    "no_phi_or_local_dataset_paths",
    "no_source_derived_values",
    "no_numeric_fixtures_or_geometry_constants",
    "no_coordinate_transforms_or_gravity_projection",
    "no_particle_trajectories_or_solver_steps",
    "no_physics_engine_or_adapter_dependency",
    "no_dataset_loader_or_reader",
    "no_data_files_or_runtime_artifacts_written",
    "no_training_loop_or_model_metric",
    "no_clinical_output_or_treatment_logic",
    "fail_closed_report_fields",
)

DEFAULT_HEAD_POSE_TOKENS: Final[tuple[str, ...]] = (
    "symbolic_head_pose_alpha",
    "symbolic_head_pose_beta",
    "symbolic_head_pose_gamma",
)

DEFAULT_COORDINATE_FRAME_LABELS: Final[tuple[str, ...]] = (
    "symbolic_lab_frame_label",
    "symbolic_head_frame_label",
)

DEFAULT_CANAL_FAMILY_LABELS: Final[tuple[str, ...]] = (
    "posterior_family_placeholder",
    "lateral_family_placeholder",
    "anterior_family_placeholder",
    "unknown_family_review_placeholder",
)

DEFAULT_PARTICLE_STATE_FIELDS: Final[tuple[str, ...]] = (
    "symbolic_location_state",
    "symbolic_settling_state",
    "symbolic_review_state",
)

BLOCKED_SYMBOLIC_VALUE_TERMS: Final[tuple[str, ...]] = (
    "mrn",
    "dob",
    "phi",
    "chart",
    "subject",
    "participant",
    "record_path",
    "dataset_path",
    "vng_file",
    "vog_file",
    "diagnosis",
    "treatment",
    "epley",
    "real_patient",
)


@dataclass(frozen=True)
class NoPatientPhysicsSandboxConfig:
    """Configuration for symbolic placeholder assembly only."""

    contract_id: str = "minimal_no_patient_physics_sandbox_symbolic_contract"
    head_pose_tokens: tuple[str, ...] = DEFAULT_HEAD_POSE_TOKENS
    coordinate_frame_labels: tuple[str, ...] = DEFAULT_COORDINATE_FRAME_LABELS
    canal_family_labels: tuple[str, ...] = DEFAULT_CANAL_FAMILY_LABELS
    particle_state_fields: tuple[str, ...] = DEFAULT_PARTICLE_STATE_FIELDS
    source_value_policy: str = "no_source_values_imported"
    numeric_fixture_policy: str = "no_numeric_fixtures_created"
    materialization_mode: str = "in_memory_only"
    dependency_profile: str = "stdlib_only"
    patient_data_policy: str = "no_patient_data_access"
    clinical_output_policy: str = "nonclinical_research_smoke_only"

    def validate(self) -> "NoPatientPhysicsSandboxConfig":
        validate_no_patient_physics_sandbox_config(self)
        return self

    def as_redacted_dict(self) -> dict[str, str | tuple[str, ...]]:
        return {
            "contract_id": self.contract_id,
            "head_pose_tokens": self.head_pose_tokens,
            "coordinate_frame_labels": self.coordinate_frame_labels,
            "canal_family_labels": self.canal_family_labels,
            "particle_state_fields": self.particle_state_fields,
            "source_value_policy": self.source_value_policy,
            "numeric_fixture_policy": self.numeric_fixture_policy,
            "materialization_mode": self.materialization_mode,
            "dependency_profile": self.dependency_profile,
            "patient_data_policy": self.patient_data_policy,
            "clinical_output_policy": self.clinical_output_policy,
        }


@dataclass(frozen=True)
class SymbolicSandboxPlaceholder:
    """A symbolic placeholder record, not a physical state or trajectory."""

    placeholder_id: str
    placeholder_family: str
    symbolic_label: str
    source_value_policy: str
    numeric_fixture_policy: str
    coordinate_transform_policy: str
    runtime_geometry_policy: str
    engine_policy: str
    patient_data_policy: str
    clinical_claim_state: str

    def as_dict(self) -> dict[str, str]:
        return {
            "placeholder_id": self.placeholder_id,
            "placeholder_family": self.placeholder_family,
            "symbolic_label": self.symbolic_label,
            "source_value_policy": self.source_value_policy,
            "numeric_fixture_policy": self.numeric_fixture_policy,
            "coordinate_transform_policy": self.coordinate_transform_policy,
            "runtime_geometry_policy": self.runtime_geometry_policy,
            "engine_policy": self.engine_policy,
            "patient_data_policy": self.patient_data_policy,
            "clinical_claim_state": self.clinical_claim_state,
        }


def validate_no_patient_physics_sandbox_config(
    config: NoPatientPhysicsSandboxConfig,
) -> None:
    """Reject values that would imply patient data, source values, or runtime physics."""

    for name, values in (
        ("head_pose_tokens", config.head_pose_tokens),
        ("coordinate_frame_labels", config.coordinate_frame_labels),
        ("canal_family_labels", config.canal_family_labels),
        ("particle_state_fields", config.particle_state_fields),
    ):
        if not values:
            raise ValueError(f"{name} must contain at least one symbolic label")
        if len(set(values)) != len(values):
            raise ValueError(f"{name} must not contain duplicate labels")
    if config.source_value_policy != "no_source_values_imported":
        raise ValueError("source_value_policy must stay no_source_values_imported")
    if config.numeric_fixture_policy != "no_numeric_fixtures_created":
        raise ValueError("numeric_fixture_policy must stay no_numeric_fixtures_created")
    if config.materialization_mode != "in_memory_only":
        raise ValueError("materialization_mode must stay in_memory_only")
    if config.dependency_profile != "stdlib_only":
        raise ValueError("dependency_profile must stay stdlib_only")
    if config.patient_data_policy != "no_patient_data_access":
        raise ValueError("patient_data_policy must stay no_patient_data_access")
    if config.clinical_output_policy != "nonclinical_research_smoke_only":
        raise ValueError("clinical_output_policy must stay nonclinical_research_smoke_only")
    joined_values = " ".join(
        _flatten_value(value) for value in config.as_redacted_dict().values()
    ).lower()
    blocked_terms = tuple(term for term in BLOCKED_SYMBOLIC_VALUE_TERMS if term in joined_values)
    if blocked_terms:
        raise ValueError(f"blocked symbolic terms are present: {blocked_terms}")


def _flatten_value(value: str | tuple[str, ...]) -> str:
    if isinstance(value, tuple):
        return " ".join(value)
    return value
