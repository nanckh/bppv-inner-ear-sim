"""Physics engine selection contract for the BPPV modeling stack.

This module records the agreed solver-stack decision without adding an engine
dependency or creating a physics-engine runtime. The concrete next target is a
source-traceable Python reference transition for horizontal cupulolithiasis,
with Taichi reserved as the first custom-physics accelerator candidate.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


PHYSICS_ENGINE_SELECTION_STATUS: Final[str] = (
    "physics_engine_selection_contract_ready_nonclinical"
)
PHYSICS_ENGINE_SELECTION_DATE: Final[str] = "2026-06-08"

PHYSICS_ENGINE_SELECTION_GUARDS: Final[tuple[str, ...]] = (
    "no_engine_dependency_added",
    "no_taichi_runtime_created",
    "no_warp_runtime_created",
    "no_unity_runtime_created",
    "no_cfd_solver_runtime_created",
    "python_reference_layer_remains_canonical",
    "taichi_selected_as_first_custom_physics_candidate",
    "nvidia_warp_retained_as_gpu_ml_candidate",
    "unity_or_threejs_limited_to_visualization_layer",
    "comsol_or_openfoam_limited_to_validation_benchmark_layer",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "no_patient_specific_output",
    "no_diagnostic_laterality_or_treatment_output",
)

ENGINE_STACK_DECISION: Final[tuple[dict[str, str], ...]] = (
    {
        "engine_key": "python_reference_layer",
        "priority": "p0",
        "role": "canonical_source_traceable_reference_solver",
        "decision": "keep_as_ground_truth_contract_for_repo_outputs",
        "runtime_status": "active_existing_stdlib_reference_only",
    },
    {
        "engine_key": "taichi",
        "priority": "p1",
        "role": "first_custom_particle_fluid_cupula_physics_accelerator_candidate",
        "decision": "preferred_next_engine_after_reference_transition_is_stable",
        "runtime_status": "candidate_only_dependency_absent",
    },
    {
        "engine_key": "nvidia_warp",
        "priority": "p2",
        "role": "gpu_and_ml_surrogate_ready_custom_physics_candidate",
        "decision": "retain_for_later_gpu_differentiable_or_surrogate_work",
        "runtime_status": "candidate_only_dependency_absent",
    },
    {
        "engine_key": "unity_or_threejs",
        "priority": "p3_visualization",
        "role": "education_visualization_and_maneuver_interaction_layer",
        "decision": "do_not_use_as_core_solver_for_precise_particle_fluid_cupula_model",
        "runtime_status": "visualization_role_only_dependency_absent",
    },
    {
        "engine_key": "comsol_or_openfoam",
        "priority": "p4_validation",
        "role": "high_fidelity_cfd_or_particle_tracing_benchmark_layer",
        "decision": "use_later_for_validation_not_primary_app_runtime",
        "runtime_status": "benchmark_role_only_solver_absent",
    },
)

ENGINE_SELECTION_SOURCE_RATIONALE: Final[tuple[dict[str, str], ...]] = (
    {
        "source_key": "bhandari_2021_bppv_simulation",
        "model_role": "existing BPPV 3D simulator precedent and multi-canal visual reasoning",
        "decision_use": "supports_visualization_precedent_not_core_solver_selection",
    },
    {
        "source_key": "bhandari_2021_simulator_limitation",
        "model_role": "published limitation that the simulator does not fully represent otoconia physics",
        "decision_use": "keeps Unity-like engines outside the core precision solver role",
    },
    {
        "source_key": "bppv_viewer_unity_anatomy_education",
        "model_role": "Unity-based BPPV anatomy and teaching visualization precedent",
        "decision_use": "supports visualization-layer role",
    },
    {
        "source_key": "obrist_hegemann_2008_fluid_particle_dynamics",
        "model_role": "particle-fluid interaction foundation for canalithiasis modeling",
        "decision_use": "requires custom physics control beyond rigid-body visualization",
    },
    {
        "source_key": "rajguru_ifediba_rabbitt_2004_3d_biomechanics",
        "model_role": "three-canal biomechanical model including canalithiasis and cupulolithiasis",
        "decision_use": "supports Python reference layer and future custom solver stack",
    },
    {
        "source_key": "comsol_particle_tracing_documentation",
        "model_role": "fluid particle tracing, drag, gravity, and bidirectional coupling capability",
        "decision_use": "supports later validation benchmark role",
    },
    {
        "source_key": "taichi_documentation",
        "model_role": "Python-fronted custom physical simulation candidate",
        "decision_use": "supports first accelerator candidate role",
    },
    {
        "source_key": "nvidia_warp_documentation",
        "model_role": "GPU simulation and machine-learning pipeline candidate",
        "decision_use": "supports later GPU and differentiable simulation role",
    },
)

NEXT_IMPLEMENTATION_GATE: Final[str] = (
    "horizontal_cupulolithiasis_p0_transition_design_python_reference_first"
)

PHYSICS_ENGINE_SELECTION_FAIL_CLOSED_BOUNDARY: Final[dict[str, bool]] = {
    "physics_engine_selection_contract_created": True,
    "taichi_dependency_added": False,
    "warp_dependency_added": False,
    "unity_project_created": False,
    "comsol_or_openfoam_solver_created": False,
    "physics_engine_runtime_created": False,
    "source_derived_numeric_parameters_promoted": False,
    "source_derived_geometry_promoted": False,
    "patient_specific_inference_created": False,
    "diagnostic_or_laterality_output_created": False,
    "treatment_recommendation_output_created": False,
}


@dataclass(frozen=True)
class EngineSelectionRow:
    """One row in the engine stack decision table."""

    engine_key: str
    priority: str
    role: str
    decision: str
    runtime_status: str

    def validate(self) -> "EngineSelectionRow":
        if self.engine_key not in {
            "python_reference_layer",
            "taichi",
            "nvidia_warp",
            "unity_or_threejs",
            "comsol_or_openfoam",
        }:
            raise ValueError("unknown engine key")
        if not self.priority or not self.role or not self.decision:
            raise ValueError("engine selection row must be complete")
        blocked_runtime_terms = ("runtime_created", "dependency_added", "project_created")
        if any(term in self.runtime_status for term in blocked_runtime_terms):
            raise ValueError("engine selection row must not create runtime/dependency/project")
        return self

    def as_dict(self) -> dict[str, str]:
        self.validate()
        return {
            "engine_key": self.engine_key,
            "priority": self.priority,
            "role": self.role,
            "decision": self.decision,
            "runtime_status": self.runtime_status,
        }


def _engine_rows() -> list[dict[str, str]]:
    return [EngineSelectionRow(**row).as_dict() for row in ENGINE_STACK_DECISION]


def build_physics_engine_selection_report() -> dict[str, object]:
    """Build the deterministic engine-selection contract report."""

    rows = _engine_rows()
    role_by_engine = {row["engine_key"]: row["role"] for row in rows}
    priority_by_engine = {row["engine_key"]: row["priority"] for row in rows}
    return {
        "status": PHYSICS_ENGINE_SELECTION_STATUS,
        "decision_date": PHYSICS_ENGINE_SELECTION_DATE,
        "decision_scope": "engine_selection_contract_no_dependency_no_runtime",
        "primary_runtime_decision": "python_reference_first_taichi_candidate_second",
        "selected_first_accelerator_candidate": "taichi",
        "core_solver_not_selected": ["unity_or_threejs", "comsol_or_openfoam"],
        "visualization_layer_candidates": ["threejs", "unity"],
        "validation_benchmark_candidates": ["comsol", "openfoam"],
        "engine_stack": rows,
        "role_by_engine": role_by_engine,
        "priority_by_engine": priority_by_engine,
        "source_rationale": [dict(item) for item in ENGINE_SELECTION_SOURCE_RATIONALE],
        "next_implementation_gate": NEXT_IMPLEMENTATION_GATE,
        "guard_results": list(PHYSICS_ENGINE_SELECTION_GUARDS),
        "fail_closed_boundary": dict(PHYSICS_ENGINE_SELECTION_FAIL_CLOSED_BOUNDARY),
    }


def validate_physics_engine_selection_report(report: dict[str, object]) -> list[str]:
    """Validate that the engine-selection contract stays nonruntime."""

    errors: list[str] = []
    if report.get("status") != PHYSICS_ENGINE_SELECTION_STATUS:
        errors.append("status: unexpected physics engine selection status")
    if report.get("decision_scope") != "engine_selection_contract_no_dependency_no_runtime":
        errors.append("decision_scope: must remain dependency-free and nonruntime")
    if report.get("selected_first_accelerator_candidate") != "taichi":
        errors.append("selected_first_accelerator_candidate: taichi must be first candidate")
    if report.get("primary_runtime_decision") != "python_reference_first_taichi_candidate_second":
        errors.append("primary_runtime_decision: python reference must remain first")

    engine_stack = report.get("engine_stack")
    if not isinstance(engine_stack, list) or len(engine_stack) != len(ENGINE_STACK_DECISION):
        errors.append("engine_stack: unexpected stack length")
    else:
        for row in engine_stack:
            if not isinstance(row, dict):
                errors.append("engine_stack: row must be a dict")
                continue
            try:
                EngineSelectionRow(
                    engine_key=str(row.get("engine_key")),
                    priority=str(row.get("priority")),
                    role=str(row.get("role")),
                    decision=str(row.get("decision")),
                    runtime_status=str(row.get("runtime_status")),
                ).validate()
            except ValueError as exc:
                errors.append(f"engine_stack.{row.get('engine_key')}: {exc}")

    fail_closed = report.get("fail_closed_boundary")
    if not isinstance(fail_closed, dict):
        errors.append("fail_closed_boundary: missing")
    else:
        for key, expected in PHYSICS_ENGINE_SELECTION_FAIL_CLOSED_BOUNDARY.items():
            if fail_closed.get(key) is not expected:
                errors.append(f"fail_closed_boundary.{key}: expected {expected}")

    blocked_flags = (
        "taichi_dependency_added",
        "warp_dependency_added",
        "unity_project_created",
        "comsol_or_openfoam_solver_created",
        "physics_engine_runtime_created",
        "diagnostic_or_laterality_output_created",
        "treatment_recommendation_output_created",
    )
    if isinstance(fail_closed, dict):
        for flag in blocked_flags:
            if fail_closed.get(flag) is not False:
                errors.append(f"{flag}: must remain false")

    return errors
