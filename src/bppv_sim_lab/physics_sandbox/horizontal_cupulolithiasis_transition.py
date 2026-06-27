"""Horizontal cupulolithiasis p0 reference transition.

This module creates a deterministic Python reference transition for educational
horizontal-canal cupulolithiasis modeling. It uses only synthetic normalized
proxies. It does not add a physics engine, source-derived numeric parameters,
diagnostic/laterality output, treatment recommendation, patient-specific state,
or clinical-experience defaults.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_state_schema import (
    HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS,
    HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS,
    HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_STATUS,
    build_horizontal_cupulolithiasis_p0_state_schema_report,
    validate_horizontal_cupulolithiasis_p0_state_schema_report,
)
from bppv_sim_lab.physics_sandbox.physics_engine_selection import (
    PHYSICS_ENGINE_SELECTION_STATUS,
    build_physics_engine_selection_report,
    validate_physics_engine_selection_report,
)


HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_STATUS: Final[str] = (
    "horizontal_cupulolithiasis_p0_reference_transition_ready_nonclinical"
)
HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_DATE: Final[str] = "2026-06-08"
ROUNDING_PLACES: Final[int] = 6

HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_GUARDS: Final[tuple[str, ...]] = (
    "python_reference_transition_only",
    "taichi_candidate_not_added",
    "no_physics_engine_dependency",
    "no_cfd_solver_dependency",
    "synthetic_normalized_proxies_only",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "neutral_canal_site_tokens_only",
    "no_left_right_laterality",
    "no_affected_side_inference",
    "no_diagnostic_canal_or_side_inference",
    "no_treatment_recommendation_output",
    "no_patient_specific_output",
    "clinician_experience_layer_not_promoted",
    "cupulolithiasis_boundaries_separate_jam_and_mimics",
)

SOURCE_RATIONALE_TOKENS: Final[tuple[dict[str, str], ...]] = (
    {
        "source_key": "squires_2004_top_shelf",
        "model_role": "mechanistic distinction between cupulolithiasis and canalithiasis",
        "transition_use": "supports explicit cupula-adherent load state",
    },
    {
        "source_key": "hain_2005_clinical_implications",
        "model_role": "fluid-dynamic caution that cupulolithiasis may be weaker than canalithiasis",
        "transition_use": "keeps response proxy conservative and uncalibrated",
    },
    {
        "source_key": "zuma_maia_2020_lateral_canal_management",
        "model_role": "lateral-canal apogeotropic mechanisms include canal-side cupula attachment, utricular-side cupula attachment, and anterior-arm free particles",
        "transition_use": "separates attachment-site and canalithiasis-boundary tokens",
    },
    {
        "source_key": "ramos_2019_where_are_particles",
        "model_role": "canal-side and utricular-side cupula attachment can differ by maneuver-step nystagmus trajectory",
        "transition_use": "keeps attachment-site response polarity separate from geotropic mimic boundary",
    },
    {
        "source_key": "imai_2011_apogeotropic_horizontal_canal_course",
        "model_role": "apogeotropic horizontal-canal course and cupulolithiasis context",
        "transition_use": "supports persistent-response family as boundary context",
    },
    {
        "source_key": "schubert_2020_horizontal_canal_jam",
        "model_role": "direction-fixed horizontal response as canal-jam boundary",
        "transition_use": "keeps jam state separate from adherent-cupula state",
    },
    {
        "source_key": "light_cupula_systematic_review_2022",
        "model_role": "light cupula as persistent positional-nystagmus mimic boundary",
        "transition_use": "keeps mimic token explicit and not solved as cupulolithiasis",
    },
    {
        "source_key": "korean_bppv_textbook_cupulolithiasis_anchors",
        "model_role": "textbook foundation for horizontal cupulolithiasis, jam, and mimic boundaries",
        "transition_use": "base model context before clinician-experience refinement",
    },
)

TRANSITION_FIELD_ORDER: Final[tuple[str, ...]] = (
    "adherent_particle_load_proxy",
    "cupula_gravity_alignment_proxy",
    "sustained_deflection_proxy",
    "adaptation_decay_proxy",
    "persistent_nystagmus_proxy",
)

TRANSITION_SCENARIO_ORDER: Final[tuple[str, ...]] = (
    "cupula_canal_side_adherent_proxy",
    "cupula_utricular_side_adherent_proxy",
    "jam_boundary_proxy",
    "light_cupula_mimic_boundary_proxy",
)

HORIZONTAL_CUPULOLITHIASIS_P0_FAIL_CLOSED_BOUNDARY: Final[dict[str, bool]] = {
    "horizontal_cupulolithiasis_reference_transition_created": True,
    "horizontal_cupulolithiasis_physics_engine_runtime_created": False,
    "taichi_dependency_added": False,
    "warp_dependency_added": False,
    "unity_project_created": False,
    "cfd_solver_created": False,
    "source_derived_numeric_parameters_promoted": False,
    "source_derived_geometry_promoted": False,
    "clinical_experience_parameters_promoted": False,
    "patient_specific_inference_created": False,
    "diagnostic_or_laterality_output_created": False,
    "treatment_recommendation_output_created": False,
}


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _round(value: float) -> float:
    return round(value, ROUNDING_PLACES)


@dataclass(frozen=True)
class HorizontalCupulolithiasisP0ReferenceState:
    """One neutral synthetic state in the horizontal cupulolithiasis transition."""

    state_id: str
    neutral_canal_site_token: str
    adherent_particle_load_proxy: float
    attachment_site_token: str
    cupula_gravity_alignment_proxy: float
    sustained_deflection_proxy: float
    adaptation_decay_proxy: float
    persistent_nystagmus_proxy: float
    horizontal_response_family_token: str
    jam_boundary_token: str
    mimic_boundary_token: str
    clinical_refinement_status: str = "base_schema_only"
    provenance: str = "synthetic_normalized_non_source_reference"

    def validate(self) -> "HorizontalCupulolithiasisP0ReferenceState":
        joined = " ".join(str(value) for value in self.as_dict().values()).lower()
        blocked = tuple(
            token for token in HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS if token in joined
        )
        if blocked:
            raise ValueError(f"blocked clinical/laterality token in transition state: {blocked}")
        if self.neutral_canal_site_token != "horizontal_canal_site_1":
            raise ValueError("transition state must use the neutral horizontal canal site token")
        allowed = HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS
        if self.attachment_site_token not in allowed["attachment_site_token"]:
            raise ValueError("invalid attachment site token")
        if self.horizontal_response_family_token not in allowed["horizontal_response_family_token"]:
            raise ValueError("invalid horizontal response family token")
        if self.jam_boundary_token not in allowed["jam_boundary_token"]:
            raise ValueError("invalid jam boundary token")
        if self.mimic_boundary_token not in allowed["mimic_boundary_token"]:
            raise ValueError("invalid mimic boundary token")
        if self.clinical_refinement_status not in allowed["clinical_refinement_status"]:
            raise ValueError("invalid clinical refinement status")
        _validate_unit_interval("adherent_particle_load_proxy", self.adherent_particle_load_proxy)
        _validate_signed_unit(
            "cupula_gravity_alignment_proxy",
            self.cupula_gravity_alignment_proxy,
        )
        _validate_signed_unit("sustained_deflection_proxy", self.sustained_deflection_proxy)
        _validate_unit_interval("adaptation_decay_proxy", self.adaptation_decay_proxy)
        _validate_signed_unit("persistent_nystagmus_proxy", self.persistent_nystagmus_proxy)
        if self.provenance != "synthetic_normalized_non_source_reference":
            raise ValueError("transition state must keep synthetic normalized provenance")
        return self

    def as_dict(self) -> dict[str, object]:
        return {
            "state_id": self.state_id,
            "neutral_canal_site_token": self.neutral_canal_site_token,
            "adherent_particle_load_proxy": self.adherent_particle_load_proxy,
            "attachment_site_token": self.attachment_site_token,
            "cupula_gravity_alignment_proxy": self.cupula_gravity_alignment_proxy,
            "sustained_deflection_proxy": self.sustained_deflection_proxy,
            "adaptation_decay_proxy": self.adaptation_decay_proxy,
            "persistent_nystagmus_proxy": self.persistent_nystagmus_proxy,
            "horizontal_response_family_token": self.horizontal_response_family_token,
            "jam_boundary_token": self.jam_boundary_token,
            "mimic_boundary_token": self.mimic_boundary_token,
            "clinical_refinement_status": self.clinical_refinement_status,
            "provenance": self.provenance,
        }


@dataclass(frozen=True)
class HorizontalCupulolithiasisP0TransitionStep:
    """One synthetic normalized transition step."""

    step_index: int
    step_token: str
    load_retention_proxy: float
    gravity_alignment_proxy: float
    adaptation_increment_proxy: float
    source_basis_tokens: tuple[str, ...]
    jam_boundary_token: str = "jam_not_modeled"
    mimic_boundary_token: str = "mimic_not_assessed"

    def validate(self) -> "HorizontalCupulolithiasisP0TransitionStep":
        if self.step_index < 0:
            raise ValueError("step index must be nonnegative")
        if not self.step_token:
            raise ValueError("step token must be present")
        joined = " ".join((self.step_token, *self.source_basis_tokens)).lower()
        blocked = tuple(
            token for token in HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS if token in joined
        )
        if blocked:
            raise ValueError(f"blocked clinical/laterality token in transition step: {blocked}")
        _validate_unit_interval("load_retention_proxy", self.load_retention_proxy)
        _validate_signed_unit("gravity_alignment_proxy", self.gravity_alignment_proxy)
        _validate_unit_interval("adaptation_increment_proxy", self.adaptation_increment_proxy)
        if self.jam_boundary_token not in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "jam_boundary_token"
        ]:
            raise ValueError("invalid jam boundary token")
        if self.mimic_boundary_token not in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "mimic_boundary_token"
        ]:
            raise ValueError("invalid mimic boundary token")
        return self

    def as_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "step_index": self.step_index,
            "step_token": self.step_token,
            "load_retention_proxy": self.load_retention_proxy,
            "gravity_alignment_proxy": self.gravity_alignment_proxy,
            "adaptation_increment_proxy": self.adaptation_increment_proxy,
            "source_basis_tokens": list(self.source_basis_tokens),
            "jam_boundary_token": self.jam_boundary_token,
            "mimic_boundary_token": self.mimic_boundary_token,
        }


@dataclass(frozen=True)
class HorizontalCupulolithiasisP0Scenario:
    """One neutral educational transition scenario."""

    scenario_key: str
    scenario_role: str
    attachment_site_token: str
    horizontal_response_family_token: str
    initial_load_proxy: float
    transition_steps: tuple[HorizontalCupulolithiasisP0TransitionStep, ...]
    runtime_scope: str

    def validate(self) -> "HorizontalCupulolithiasisP0Scenario":
        if self.scenario_key not in TRANSITION_SCENARIO_ORDER:
            raise ValueError("unknown transition scenario")
        joined = " ".join((self.scenario_key, self.scenario_role, self.runtime_scope)).lower()
        blocked = tuple(
            token for token in HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS if token in joined
        )
        if blocked:
            raise ValueError(f"blocked clinical/laterality token in scenario: {blocked}")
        if self.attachment_site_token not in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "attachment_site_token"
        ]:
            raise ValueError("invalid scenario attachment site token")
        if self.horizontal_response_family_token not in HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "horizontal_response_family_token"
        ]:
            raise ValueError("invalid scenario response family token")
        _validate_unit_interval("initial_load_proxy", self.initial_load_proxy)
        if len(self.transition_steps) < 4:
            raise ValueError("scenario requires at least four transition steps")
        for expected_index, step in enumerate(self.transition_steps):
            if step.step_index != expected_index:
                raise ValueError("scenario step indexes must be contiguous")
            step.validate()
        return self

    def initial_state(self) -> HorizontalCupulolithiasisP0ReferenceState:
        self.validate()
        first_step = self.transition_steps[0]
        return HorizontalCupulolithiasisP0ReferenceState(
            state_id=f"{self.scenario_key}_frame_0",
            neutral_canal_site_token="horizontal_canal_site_1",
            adherent_particle_load_proxy=_round(self.initial_load_proxy),
            attachment_site_token=self.attachment_site_token,
            cupula_gravity_alignment_proxy=_round(first_step.gravity_alignment_proxy),
            sustained_deflection_proxy=0.0,
            adaptation_decay_proxy=0.0,
            persistent_nystagmus_proxy=0.0,
            horizontal_response_family_token=self.horizontal_response_family_token,
            jam_boundary_token=first_step.jam_boundary_token,
            mimic_boundary_token=first_step.mimic_boundary_token,
        ).validate()

    def as_dict(self) -> dict[str, object]:
        self.validate()
        frames = build_horizontal_cupulolithiasis_p0_transition_frames(self)
        return {
            "scenario_key": self.scenario_key,
            "scenario_role": self.scenario_role,
            "attachment_site_token": self.attachment_site_token,
            "horizontal_response_family_token": self.horizontal_response_family_token,
            "initial_load_proxy": self.initial_load_proxy,
            "runtime_scope": self.runtime_scope,
            "transition_steps": [step.as_dict() for step in self.transition_steps],
            "frame_count": len(frames),
            "frames": [frame.as_dict() for frame in frames],
            "final_state": frames[-1].as_dict(),
        }


def _validate_unit_interval(name: str, value: float) -> None:
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be in [0, 1]")


def _validate_signed_unit(name: str, value: float) -> None:
    if not -1.0 <= value <= 1.0:
        raise ValueError(f"{name} must be in [-1, 1]")


def advance_horizontal_cupulolithiasis_p0_reference_state(
    state: HorizontalCupulolithiasisP0ReferenceState,
    step: HorizontalCupulolithiasisP0TransitionStep,
) -> HorizontalCupulolithiasisP0ReferenceState:
    """Advance one synthetic reference state by one normalized transition step."""

    active_state = state.validate()
    active_step = step.validate()
    retained_load = _clamp(
        active_state.adherent_particle_load_proxy * active_step.load_retention_proxy,
        0.0,
        1.0,
    )
    adaptation = _clamp(
        active_state.adaptation_decay_proxy + active_step.adaptation_increment_proxy,
        0.0,
        1.0,
    )
    sustained = _clamp(
        retained_load * active_step.gravity_alignment_proxy * (1.0 - adaptation * 0.5),
        -1.0,
        1.0,
    )
    persistent = _clamp(
        sustained * (1.0 - adaptation * 0.35),
        -1.0,
        1.0,
    )
    return HorizontalCupulolithiasisP0ReferenceState(
        state_id=f"{active_state.state_id.rsplit('_frame_', 1)[0]}_frame_{active_step.step_index}",
        neutral_canal_site_token=active_state.neutral_canal_site_token,
        adherent_particle_load_proxy=_round(retained_load),
        attachment_site_token=active_state.attachment_site_token,
        cupula_gravity_alignment_proxy=_round(active_step.gravity_alignment_proxy),
        sustained_deflection_proxy=_round(sustained),
        adaptation_decay_proxy=_round(adaptation),
        persistent_nystagmus_proxy=_round(persistent),
        horizontal_response_family_token=active_state.horizontal_response_family_token,
        jam_boundary_token=active_step.jam_boundary_token,
        mimic_boundary_token=active_step.mimic_boundary_token,
        clinical_refinement_status=active_state.clinical_refinement_status,
    ).validate()


def build_horizontal_cupulolithiasis_p0_transition_frames(
    scenario: HorizontalCupulolithiasisP0Scenario,
) -> tuple[HorizontalCupulolithiasisP0ReferenceState, ...]:
    """Build all synthetic frames for one neutral scenario."""

    active_scenario = scenario.validate()
    states = [active_scenario.initial_state()]
    for step in active_scenario.transition_steps[1:]:
        states.append(
            advance_horizontal_cupulolithiasis_p0_reference_state(states[-1], step)
        )
    return tuple(states)


def build_horizontal_cupulolithiasis_p0_transition_report() -> dict[str, object]:
    """Build the deterministic horizontal cupulolithiasis p0 transition report."""

    schema_report = build_horizontal_cupulolithiasis_p0_state_schema_report()
    schema_errors = validate_horizontal_cupulolithiasis_p0_state_schema_report(schema_report)
    if schema_errors:
        raise ValueError("; ".join(schema_errors))
    if schema_report.get("status") != HORIZONTAL_CUPULOLITHIASIS_P0_STATE_SCHEMA_STATUS:
        raise ValueError("horizontal cupulolithiasis schema is not ready")

    engine_report = build_physics_engine_selection_report()
    engine_errors = validate_physics_engine_selection_report(engine_report)
    if engine_errors:
        raise ValueError("; ".join(engine_errors))
    if engine_report.get("status") != PHYSICS_ENGINE_SELECTION_STATUS:
        raise ValueError("physics engine selection report is not ready")

    scenarios = build_horizontal_cupulolithiasis_p0_transition_scenarios()
    return {
        "status": HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_STATUS,
        "transition_date": HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_DATE,
        "transition_id": "horizontal_cupulolithiasis_p0_reference_transition",
        "transition_scope": "python_reference_transition_no_engine_no_source_values",
        "canal_id": "horizontal",
        "implementation_priority": "p0",
        "schema_dependency_status": schema_report["status"],
        "engine_selection_status": engine_report["status"],
        "engine_candidate": engine_report["selected_first_accelerator_candidate"],
        "engine_dependency_added": False,
        "transition_field_order": list(TRANSITION_FIELD_ORDER),
        "scenario_order": list(TRANSITION_SCENARIO_ORDER),
        "scenario_count": len(scenarios),
        "scenarios": [scenario.as_dict() for scenario in scenarios],
        "source_rationale": [dict(item) for item in SOURCE_RATIONALE_TOKENS],
        "provenance": "synthetic_normalized_non_source_reference",
        "guard_results": list(HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_GUARDS),
        "fail_closed_boundary": dict(HORIZONTAL_CUPULOLITHIASIS_P0_FAIL_CLOSED_BOUNDARY),
    }


def validate_horizontal_cupulolithiasis_p0_transition_report(
    report: dict[str, object],
) -> list[str]:
    """Validate that the transition report stays neutral and nonclinical."""

    errors: list[str] = []
    if report.get("status") != HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_STATUS:
        errors.append("unexpected transition status")
    if report.get("transition_scope") != "python_reference_transition_no_engine_no_source_values":
        errors.append("transition scope must remain no-engine and no-source-values")
    if report.get("canal_id") != "horizontal":
        errors.append("transition must stay horizontal")
    if report.get("implementation_priority") != "p0":
        errors.append("transition must stay p0")
    if report.get("transition_field_order") != list(TRANSITION_FIELD_ORDER):
        errors.append("transition field order changed")
    if report.get("scenario_order") != list(TRANSITION_SCENARIO_ORDER):
        errors.append("scenario order changed")
    if report.get("guard_results") != list(HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_GUARDS):
        errors.append("guard results changed")
    if report.get("fail_closed_boundary") != HORIZONTAL_CUPULOLITHIASIS_P0_FAIL_CLOSED_BOUNDARY:
        errors.append("fail-closed boundary changed")
    if report.get("engine_dependency_added") is not False:
        errors.append("engine dependency must remain false")

    fail_closed = report.get("fail_closed_boundary")
    if isinstance(fail_closed, dict):
        for key, expected in HORIZONTAL_CUPULOLITHIASIS_P0_FAIL_CLOSED_BOUNDARY.items():
            if fail_closed.get(key) is not expected:
                errors.append(f"fail_closed_boundary.{key}: expected {expected}")
    else:
        errors.append("fail_closed_boundary missing")

    scenarios = report.get("scenarios")
    if not isinstance(scenarios, list) or len(scenarios) != len(TRANSITION_SCENARIO_ORDER):
        errors.append("scenario list missing or wrong length")
    else:
        keys = []
        for scenario in scenarios:
            if not isinstance(scenario, dict):
                errors.append("scenario row must be a mapping")
                continue
            scenario_key = scenario.get("scenario_key")
            if not isinstance(scenario_key, str):
                errors.append("scenario key missing")
                continue
            keys.append(scenario_key)
            joined = " ".join(str(value) for value in scenario.values()).lower()
            blocked = tuple(
                token
                for token in HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS
                if token in joined
            )
            if blocked:
                errors.append(f"blocked token in scenario {scenario_key}: {blocked}")
            frames = scenario.get("frames")
            if not isinstance(frames, list) or len(frames) < 4:
                errors.append(f"{scenario_key}: frames missing")
                continue
            for frame in frames:
                if not isinstance(frame, dict):
                    errors.append(f"{scenario_key}: frame row must be a mapping")
                    continue
                try:
                    HorizontalCupulolithiasisP0ReferenceState(
                        state_id=str(frame.get("state_id")),
                        neutral_canal_site_token=str(frame.get("neutral_canal_site_token")),
                        adherent_particle_load_proxy=float(
                            frame.get("adherent_particle_load_proxy")
                        ),
                        attachment_site_token=str(frame.get("attachment_site_token")),
                        cupula_gravity_alignment_proxy=float(
                            frame.get("cupula_gravity_alignment_proxy")
                        ),
                        sustained_deflection_proxy=float(
                            frame.get("sustained_deflection_proxy")
                        ),
                        adaptation_decay_proxy=float(frame.get("adaptation_decay_proxy")),
                        persistent_nystagmus_proxy=float(
                            frame.get("persistent_nystagmus_proxy")
                        ),
                        horizontal_response_family_token=str(
                            frame.get("horizontal_response_family_token")
                        ),
                        jam_boundary_token=str(frame.get("jam_boundary_token")),
                        mimic_boundary_token=str(frame.get("mimic_boundary_token")),
                        clinical_refinement_status=str(
                            frame.get("clinical_refinement_status")
                        ),
                        provenance=str(frame.get("provenance")),
                    ).validate()
                except (TypeError, ValueError) as exc:
                    errors.append(f"{scenario_key}: invalid frame: {exc}")
        if keys != list(TRANSITION_SCENARIO_ORDER):
            errors.append("scenario keys changed")
    return errors


def build_horizontal_cupulolithiasis_p0_transition_scenarios() -> tuple[
    HorizontalCupulolithiasisP0Scenario, ...
]:
    """Return the neutral synthetic p0 scenario set."""

    return (
        HorizontalCupulolithiasisP0Scenario(
            scenario_key="cupula_canal_side_adherent_proxy",
            scenario_role="cupula-adherent load with canal-side attachment context",
            attachment_site_token="cupula_canal_side",
            horizontal_response_family_token="apogeotropic_persistent_proxy",
            initial_load_proxy=0.74,
            runtime_scope="reference_transition_only_not_clinical_output",
            transition_steps=(
                HorizontalCupulolithiasisP0TransitionStep(
                    0,
                    "neutral_start",
                    1.0,
                    0.0,
                    0.0,
                    ("textbook_foundation", "zuma_maia_2020_lateral_canal_management"),
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    1,
                    "gravity_alignment_rise",
                    0.98,
                    0.72,
                    0.04,
                    ("squires_2004_top_shelf", "hain_2005_clinical_implications"),
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    2,
                    "sustained_deflection_plateau",
                    0.97,
                    0.86,
                    0.06,
                    ("squires_2004_top_shelf", "textbook_foundation"),
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    3,
                    "adaptation_decay_review",
                    0.96,
                    0.78,
                    0.10,
                    ("hain_2005_clinical_implications",),
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    4,
                    "persistent_proxy_tail",
                    0.95,
                    0.62,
                    0.12,
                    ("imai_2011_apogeotropic_horizontal_canal_course",),
                ),
            ),
        ),
        HorizontalCupulolithiasisP0Scenario(
            scenario_key="cupula_utricular_side_adherent_proxy",
            scenario_role="cupula-adherent load with utricular-side attachment context",
            attachment_site_token="cupula_utricular_side",
            horizontal_response_family_token="apogeotropic_persistent_proxy",
            initial_load_proxy=0.62,
            runtime_scope="reference_transition_only_not_clinical_output",
            transition_steps=(
                HorizontalCupulolithiasisP0TransitionStep(
                    0,
                    "neutral_start",
                    1.0,
                    0.0,
                    0.0,
                    ("textbook_foundation", "zuma_maia_2020_lateral_canal_management"),
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    1,
                    "opposite_alignment_rise",
                    0.98,
                    -0.58,
                    0.04,
                    ("zuma_maia_2020_lateral_canal_management",),
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    2,
                    "sustained_deflection_plateau",
                    0.96,
                    -0.74,
                    0.06,
                    ("squires_2004_top_shelf",),
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    3,
                    "adaptation_decay_review",
                    0.94,
                    -0.66,
                    0.10,
                    ("hain_2005_clinical_implications",),
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    4,
                    "persistent_proxy_tail",
                    0.92,
                    -0.48,
                    0.12,
                    ("textbook_foundation",),
                ),
            ),
        ),
        HorizontalCupulolithiasisP0Scenario(
            scenario_key="jam_boundary_proxy",
            scenario_role="direction-fixed boundary kept separate from cupula-adherent mechanism",
            attachment_site_token="attachment_site_unspecified",
            horizontal_response_family_token="direction_fixed_persistent_proxy",
            initial_load_proxy=0.42,
            runtime_scope="boundary_transition_only_not_cupulolithiasis_solver",
            transition_steps=(
                HorizontalCupulolithiasisP0TransitionStep(
                    0,
                    "neutral_boundary_start",
                    1.0,
                    0.0,
                    0.0,
                    ("textbook_foundation", "schubert_2020_horizontal_canal_jam"),
                    "jam_possible_boundary",
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    1,
                    "direction_fixed_boundary_rise",
                    1.0,
                    0.38,
                    0.03,
                    ("schubert_2020_horizontal_canal_jam",),
                    "jam_possible_boundary",
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    2,
                    "obstruction_boundary_plateau",
                    1.0,
                    0.42,
                    0.04,
                    ("korean_bppv_textbook_cupulolithiasis_anchors",),
                    "obstruction_possible_boundary",
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    3,
                    "second_cupula_hypothesis_review",
                    1.0,
                    0.40,
                    0.04,
                    ("schubert_2020_horizontal_canal_jam",),
                    "second_cupula_hypothesis_boundary",
                ),
            ),
        ),
        HorizontalCupulolithiasisP0Scenario(
            scenario_key="light_cupula_mimic_boundary_proxy",
            scenario_role="light-cupula mimic boundary kept outside cupulolithiasis solver",
            attachment_site_token="attachment_site_unspecified",
            horizontal_response_family_token="geotropic_persistent_proxy",
            initial_load_proxy=0.0,
            runtime_scope="mimic_boundary_transition_only_not_cupulolithiasis_solver",
            transition_steps=(
                HorizontalCupulolithiasisP0TransitionStep(
                    0,
                    "mimic_boundary_start",
                    1.0,
                    0.0,
                    0.0,
                    ("light_cupula_systematic_review_2022",),
                    mimic_boundary_token="light_cupula_boundary",
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    1,
                    "density_mismatch_proxy_rise",
                    1.0,
                    0.34,
                    0.02,
                    ("light_cupula_systematic_review_2022",),
                    mimic_boundary_token="light_cupula_boundary",
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    2,
                    "persistent_mimic_boundary_plateau",
                    1.0,
                    0.36,
                    0.03,
                    ("light_cupula_systematic_review_2022",),
                    mimic_boundary_token="light_cupula_boundary",
                ),
                HorizontalCupulolithiasisP0TransitionStep(
                    3,
                    "mimic_review_tail",
                    1.0,
                    0.30,
                    0.03,
                    ("korean_bppv_textbook_cupulolithiasis_anchors",),
                    mimic_boundary_token="light_cupula_boundary",
                ),
            ),
        ),
    )
