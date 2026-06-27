"""Deterministic symbolic no-patient physics sandbox report."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from bppv_sim_lab.physics_sandbox.contracts import (
    PHYSICS_SANDBOX_GUARDS,
    NoPatientPhysicsSandboxConfig,
    SymbolicSandboxPlaceholder,
)


_PLACEHOLDER_FAMILIES: Final[tuple[tuple[str, str], ...]] = (
    ("head_pose_sequence_placeholder", "head_pose_tokens"),
    ("symbolic_coordinate_frame_placeholder", "coordinate_frame_labels"),
    ("symbolic_canal_family_placeholder", "canal_family_labels"),
    ("dimensionless_particle_state_placeholder", "particle_state_fields"),
)


@dataclass(frozen=True)
class NoPatientPhysicsSandboxReport:
    """Fail-closed report for the symbolic sandbox surface."""

    status: str
    config: dict[str, str | tuple[str, ...]]
    placeholder_count: int
    placeholder_family_count: int
    head_pose_token_count: int
    coordinate_frame_label_count: int
    canal_family_label_count: int
    particle_state_field_count: int
    placeholders: tuple[SymbolicSandboxPlaceholder, ...]
    guard_results: tuple[str, ...]
    physics_sandbox_package_created: bool
    minimal_no_patient_physics_sandbox_code_created: bool
    symbolic_physics_sandbox_code_created: bool
    symbolic_smoke_report_created: bool
    deterministic_in_memory_only: bool
    runtime_physics_created: bool
    source_values_imported: bool
    numeric_fixture_created: bool
    runtime_geometry_created: bool
    coordinate_transform_created: bool
    gravity_projection_created: bool
    particle_trajectory_created: bool
    physics_engine_dependency_added: bool
    dataset_loader_created: bool
    patient_data_included: bool
    data_files_written: bool
    clinical_output_authorized: bool
    training_code_created: bool
    metric_reporting_authorized: bool

    def as_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "config": dict(self.config),
            "placeholder_count": self.placeholder_count,
            "placeholder_family_count": self.placeholder_family_count,
            "head_pose_token_count": self.head_pose_token_count,
            "coordinate_frame_label_count": self.coordinate_frame_label_count,
            "canal_family_label_count": self.canal_family_label_count,
            "particle_state_field_count": self.particle_state_field_count,
            "placeholders": [placeholder.as_dict() for placeholder in self.placeholders],
            "guard_results": list(self.guard_results),
            "physics_sandbox_package_created": self.physics_sandbox_package_created,
            "minimal_no_patient_physics_sandbox_code_created": (
                self.minimal_no_patient_physics_sandbox_code_created
            ),
            "symbolic_physics_sandbox_code_created": self.symbolic_physics_sandbox_code_created,
            "symbolic_smoke_report_created": self.symbolic_smoke_report_created,
            "deterministic_in_memory_only": self.deterministic_in_memory_only,
            "runtime_physics_created": self.runtime_physics_created,
            "source_values_imported": self.source_values_imported,
            "numeric_fixture_created": self.numeric_fixture_created,
            "runtime_geometry_created": self.runtime_geometry_created,
            "coordinate_transform_created": self.coordinate_transform_created,
            "gravity_projection_created": self.gravity_projection_created,
            "particle_trajectory_created": self.particle_trajectory_created,
            "physics_engine_dependency_added": self.physics_engine_dependency_added,
            "dataset_loader_created": self.dataset_loader_created,
            "patient_data_included": self.patient_data_included,
            "data_files_written": self.data_files_written,
            "clinical_output_authorized": self.clinical_output_authorized,
            "training_code_created": self.training_code_created,
            "metric_reporting_authorized": self.metric_reporting_authorized,
        }


def build_no_patient_physics_sandbox_report(
    config: NoPatientPhysicsSandboxConfig | None = None,
) -> NoPatientPhysicsSandboxReport:
    """Build a deterministic symbolic report without file I/O or physics solving."""

    active_config = (config or NoPatientPhysicsSandboxConfig()).validate()
    placeholders = _build_placeholders(active_config)
    validation_errors = validate_no_patient_physics_sandbox_report(placeholders)
    if validation_errors:
        raise ValueError("; ".join(validation_errors))
    return NoPatientPhysicsSandboxReport(
        status="minimal_no_patient_physics_sandbox_symbolic_ready",
        config=active_config.as_redacted_dict(),
        placeholder_count=len(placeholders),
        placeholder_family_count=len(_PLACEHOLDER_FAMILIES),
        head_pose_token_count=len(active_config.head_pose_tokens),
        coordinate_frame_label_count=len(active_config.coordinate_frame_labels),
        canal_family_label_count=len(active_config.canal_family_labels),
        particle_state_field_count=len(active_config.particle_state_fields),
        placeholders=placeholders,
        guard_results=PHYSICS_SANDBOX_GUARDS,
        physics_sandbox_package_created=True,
        minimal_no_patient_physics_sandbox_code_created=True,
        symbolic_physics_sandbox_code_created=True,
        symbolic_smoke_report_created=True,
        deterministic_in_memory_only=True,
        runtime_physics_created=False,
        source_values_imported=False,
        numeric_fixture_created=False,
        runtime_geometry_created=False,
        coordinate_transform_created=False,
        gravity_projection_created=False,
        particle_trajectory_created=False,
        physics_engine_dependency_added=False,
        dataset_loader_created=False,
        patient_data_included=False,
        data_files_written=False,
        clinical_output_authorized=False,
        training_code_created=False,
        metric_reporting_authorized=False,
    )


def validate_no_patient_physics_sandbox_report(
    placeholders: tuple[SymbolicSandboxPlaceholder, ...],
) -> tuple[str, ...]:
    errors: list[str] = []
    for placeholder in placeholders:
        if placeholder.source_value_policy != "no_source_values_imported":
            errors.append(f"{placeholder.placeholder_id}: source values must stay blocked")
        if placeholder.numeric_fixture_policy != "no_numeric_fixtures_created":
            errors.append(f"{placeholder.placeholder_id}: numeric fixtures must stay blocked")
        if placeholder.coordinate_transform_policy != "no_coordinate_transform_defined":
            errors.append(f"{placeholder.placeholder_id}: coordinate transforms must stay blocked")
        if placeholder.runtime_geometry_policy != "no_runtime_geometry_created":
            errors.append(f"{placeholder.placeholder_id}: runtime geometry must stay blocked")
        if placeholder.engine_policy != "no_engine_adapter_or_dependency":
            errors.append(f"{placeholder.placeholder_id}: engine dependency must stay blocked")
        if placeholder.patient_data_policy != "no_patient_data_access":
            errors.append(f"{placeholder.placeholder_id}: patient data access must stay blocked")
        if placeholder.clinical_claim_state != "blocked":
            errors.append(f"{placeholder.placeholder_id}: clinical claims must stay blocked")
    return tuple(errors)


def _build_placeholders(
    config: NoPatientPhysicsSandboxConfig,
) -> tuple[SymbolicSandboxPlaceholder, ...]:
    records: list[SymbolicSandboxPlaceholder] = []
    config_values = config.as_redacted_dict()
    for family_id, field_name in _PLACEHOLDER_FAMILIES:
        labels = config_values[field_name]
        if not isinstance(labels, tuple):
            raise ValueError(f"{field_name} must resolve to symbolic labels")
        for label in labels:
            records.append(
                SymbolicSandboxPlaceholder(
                    placeholder_id=f"{family_id}.{label}",
                    placeholder_family=family_id,
                    symbolic_label=label,
                    source_value_policy=config.source_value_policy,
                    numeric_fixture_policy=config.numeric_fixture_policy,
                    coordinate_transform_policy="no_coordinate_transform_defined",
                    runtime_geometry_policy="no_runtime_geometry_created",
                    engine_policy="no_engine_adapter_or_dependency",
                    patient_data_policy=config.patient_data_policy,
                    clinical_claim_state="blocked",
                )
            )
    return tuple(records)
