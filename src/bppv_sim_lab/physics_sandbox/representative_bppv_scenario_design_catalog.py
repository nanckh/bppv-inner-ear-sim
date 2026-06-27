"""Representative BPPV scenario design catalog.

This catalog names a small starter set of BPPV scenarios before adding more
variants. It is program-visible metadata: it classifies single-canal and
multiple-canal scenario families, but it does not create new runtime behavior,
source-derived values, diagnosis, laterality inference, treatment logic, or
patient-scoped selection.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


PACKET_DATE: Final[str] = "2026-06-11"
PACKET_STATUS: Final[str] = (
    "representative_bppv_scenario_design_catalog_ready_nonclinical"
)
PACKET_SCOPE: Final[str] = (
    "representative_bppv_scenario_catalog_no_source_values_no_clinical_selection"
)
REPRESENTATIVE_BPPV_SCENARIO_DESIGN_CATALOG_PATH: Final[str] = (
    "docs/research/representative_bppv_scenario_design_catalog_2026-06-11.md"
)
RUNTIME_REPORT_SURFACE_FIELD: Final[str] = (
    "representative_bppv_scenario_design_catalog"
)
RUNTIME_REPORT_SURFACE_STATUS: Final[str] = (
    "representative_bppv_scenario_design_catalog_visible_in_runtime_report"
)
NEXT_SAFE_GOAL: Final[str] = (
    "select_first_named_cupulolithiasis_scenario_for_runtime_design_no_source_values"
)

SCENARIO_KEYS: Final[tuple[str, ...]] = (
    "posterior_canalolithiasis_single_canal",
    "horizontal_canalolithiasis_single_canal",
    "horizontal_cupulolithiasis_single_canal",
    "same_labyrinth_pscc_lscc",
    "bilateral_lscc",
    "bilateral_pscc",
)
CANAL_IDS: Final[tuple[str, ...]] = ("posterior", "horizontal")
CANAL_ALIASES: Final[dict[str, str]] = {
    "posterior": "PSCC",
    "horizontal": "LSCC",
}
SCENARIO_FAMILIES: Final[tuple[str, ...]] = ("single_canal", "multiple_canal")
TOPOLOGY_TYPES: Final[tuple[str, ...]] = (
    "single_canal",
    "same_labyrinth_two_canal",
    "dual_labyrinth_same_canal",
)
MECHANISM_TOKENS: Final[tuple[str, ...]] = (
    "canalolithiasis",
    "cupulolithiasis",
    "canalolithiasis_or_cupulolithiasis",
)
RUNTIME_READINESS_STATES: Final[tuple[str, ...]] = (
    "active_single_canal_particle_runtime_available",
    "design_named_runtime_behavior_not_created",
    "p0_episode_runtime_available_with_generic_mechanism_slots",
    "inventory_only_runtime_episode_not_created",
)

SCENARIO_SPECS: Final[tuple[dict[str, object], ...]] = (
    {
        "scenario_key": "posterior_canalolithiasis_single_canal",
        "display_name": "Posterior canalolithiasis",
        "scenario_family": "single_canal",
        "topology": "single_canal",
        "canal_sites": ("labyrinth_1.posterior",),
        "canal_ids": ("posterior",),
        "mechanism_slots": ("posterior.canalolithiasis",),
        "mechanism_resolution": "exact_single_mechanism",
        "runtime_readiness": "active_single_canal_particle_runtime_available",
        "implementation_priority": "p0",
        "design_role": "default_posterior_particle_transport_foundation",
        "next_design_need": "keep as current posterior single-canal executable baseline",
    },
    {
        "scenario_key": "horizontal_canalolithiasis_single_canal",
        "display_name": "Horizontal canalolithiasis",
        "scenario_family": "single_canal",
        "topology": "single_canal",
        "canal_sites": ("labyrinth_1.horizontal",),
        "canal_ids": ("horizontal",),
        "mechanism_slots": ("horizontal.canalolithiasis",),
        "mechanism_resolution": "exact_single_mechanism",
        "runtime_readiness": "active_single_canal_particle_runtime_available",
        "implementation_priority": "p0",
        "design_role": "horizontal_particle_transport_foundation",
        "next_design_need": "keep as horizontal single-canal executable baseline",
    },
    {
        "scenario_key": "horizontal_cupulolithiasis_single_canal",
        "display_name": "Horizontal cupulolithiasis",
        "scenario_family": "single_canal",
        "topology": "single_canal",
        "canal_sites": ("labyrinth_1.horizontal",),
        "canal_ids": ("horizontal",),
        "mechanism_slots": ("horizontal.cupulolithiasis",),
        "mechanism_resolution": "exact_single_mechanism",
        "runtime_readiness": "design_named_runtime_behavior_not_created",
        "implementation_priority": "p0",
        "design_role": "first_explicit_cupulolithiasis_runtime_design_candidate",
        "next_design_need": "define cupula-attached material state before solver behavior",
    },
    {
        "scenario_key": "same_labyrinth_pscc_lscc",
        "display_name": "Same-labyrinth PSCC plus LSCC",
        "scenario_family": "multiple_canal",
        "topology": "same_labyrinth_two_canal",
        "canal_sites": ("labyrinth_1.posterior", "labyrinth_1.horizontal"),
        "canal_ids": ("posterior", "horizontal"),
        "mechanism_slots": (
            "posterior.canalolithiasis_or_cupulolithiasis",
            "horizontal.canalolithiasis_or_cupulolithiasis",
        ),
        "mechanism_resolution": "per_site_mechanism_deferred",
        "runtime_readiness": "p0_episode_runtime_available_with_generic_mechanism_slots",
        "implementation_priority": "p0",
        "design_role": "first mixed PSCC-LSCC multiple-canal representative",
        "next_design_need": "resolve each canal-site mechanism before exact variant runtime",
    },
    {
        "scenario_key": "bilateral_lscc",
        "display_name": "Bilateral LSCC",
        "scenario_family": "multiple_canal",
        "topology": "dual_labyrinth_same_canal",
        "canal_sites": ("labyrinth_1.horizontal", "labyrinth_2.horizontal"),
        "canal_ids": ("horizontal", "horizontal"),
        "mechanism_slots": (
            "horizontal_site_1.canalolithiasis_or_cupulolithiasis",
            "horizontal_site_2.canalolithiasis_or_cupulolithiasis",
        ),
        "mechanism_resolution": "per_site_mechanism_deferred",
        "runtime_readiness": "inventory_only_runtime_episode_not_created",
        "implementation_priority": "p1",
        "design_role": "bilateral LSCC representative for later expansion",
        "next_design_need": "add bilateral horizontal episode support after p0 starters",
    },
    {
        "scenario_key": "bilateral_pscc",
        "display_name": "Bilateral PSCC",
        "scenario_family": "multiple_canal",
        "topology": "dual_labyrinth_same_canal",
        "canal_sites": ("labyrinth_1.posterior", "labyrinth_2.posterior"),
        "canal_ids": ("posterior", "posterior"),
        "mechanism_slots": (
            "posterior_site_1.canalolithiasis_or_cupulolithiasis",
            "posterior_site_2.canalolithiasis_or_cupulolithiasis",
        ),
        "mechanism_resolution": "per_site_mechanism_deferred",
        "runtime_readiness": "p0_episode_runtime_available_with_generic_mechanism_slots",
        "implementation_priority": "p0",
        "design_role": "bilateral PSCC p0 multiple-canal representative",
        "next_design_need": "resolve each posterior canal-site mechanism before exact variant runtime",
    },
)

TRUE_CATALOG_FLAGS: Final[tuple[str, ...]] = (
    "representative_scenario_catalog_created",
    "single_canal_representatives_named",
    "posterior_representative_named",
    "horizontal_canalolithiasis_representative_named",
    "horizontal_cupulolithiasis_representative_named",
    "multiple_canal_representatives_named",
    "same_labyrinth_pscc_lscc_representative_named",
    "bilateral_lscc_representative_named",
    "bilateral_pscc_representative_named",
    "neutral_labyrinth_tokens_used",
    "future_scenario_expansion_allowed",
)
FAIL_CLOSED_FALSE_FLAGS: Final[tuple[str, ...]] = (
    "new_runtime_behavior_created",
    "cupulolithiasis_specific_runtime_behavior_created",
    "source_values_imported",
    "source_derived_geometry_created",
    "diagnostic_canal_selection_created",
    "laterality_inference_created",
    "clinical_output_authorized",
    "treatment_recommendation_created",
    "patient_data_included",
    "patient_scoped_selection_created",
)


@dataclass(frozen=True)
class RepresentativeBppvScenarioDesign:
    """One named representative BPPV scenario design row."""

    scenario_key: str
    display_name: str
    scenario_family: str
    topology: str
    canal_sites: tuple[str, ...]
    canal_ids: tuple[str, ...]
    mechanism_slots: tuple[str, ...]
    mechanism_resolution: str
    runtime_readiness: str
    implementation_priority: str
    design_role: str
    next_design_need: str

    def as_dict(self) -> dict[str, object]:
        self._validate()
        return {
            "scenario_key": self.scenario_key,
            "display_name": self.display_name,
            "scenario_family": self.scenario_family,
            "topology": self.topology,
            "canal_sites": self.canal_sites,
            "canal_ids": self.canal_ids,
            "canal_aliases": tuple(CANAL_ALIASES[canal_id] for canal_id in self.canal_ids),
            "mechanism_slots": self.mechanism_slots,
            "mechanism_resolution": self.mechanism_resolution,
            "runtime_readiness": self.runtime_readiness,
            "implementation_priority": self.implementation_priority,
            "design_role": self.design_role,
            "next_design_need": self.next_design_need,
            "representative_scenario_created": True,
            "new_runtime_behavior_created": False,
            "cupulolithiasis_specific_runtime_behavior_created": False,
            "source_values_imported": False,
            "source_derived_geometry_created": False,
            "diagnostic_canal_selection_created": False,
            "laterality_inference_created": False,
            "clinical_output_authorized": False,
            "treatment_recommendation_created": False,
            "patient_data_included": False,
            "patient_scoped_selection_created": False,
        }

    def _validate(self) -> None:
        if self.scenario_key not in SCENARIO_KEYS:
            raise ValueError(f"{self.scenario_key}: unexpected scenario key")
        if not self.display_name:
            raise ValueError(f"{self.scenario_key}: display name required")
        if self.scenario_family not in SCENARIO_FAMILIES:
            raise ValueError(f"{self.scenario_key}: unexpected family")
        if self.topology not in TOPOLOGY_TYPES:
            raise ValueError(f"{self.scenario_key}: unexpected topology")
        if len(self.canal_sites) != len(self.canal_ids):
            raise ValueError(f"{self.scenario_key}: canal site/id mismatch")
        if len(self.mechanism_slots) != len(self.canal_ids):
            raise ValueError(f"{self.scenario_key}: mechanism slot mismatch")
        if self.runtime_readiness not in RUNTIME_READINESS_STATES:
            raise ValueError(f"{self.scenario_key}: unexpected runtime readiness")
        if self.implementation_priority not in ("p0", "p1"):
            raise ValueError(f"{self.scenario_key}: unexpected priority")
        for canal_site, canal_id in zip(self.canal_sites, self.canal_ids):
            if canal_id not in CANAL_IDS:
                raise ValueError(f"{self.scenario_key}: unexpected canal id")
            site_parts = canal_site.split(".")
            if len(site_parts) != 2 or site_parts[0] not in ("labyrinth_1", "labyrinth_2"):
                raise ValueError(f"{self.scenario_key}: neutral site token required")
            if site_parts[1] != canal_id:
                raise ValueError(f"{self.scenario_key}: canal site/id mismatch")
        for mechanism_slot in self.mechanism_slots:
            if not any(mechanism_slot.endswith(token) for token in MECHANISM_TOKENS):
                raise ValueError(f"{self.scenario_key}: unexpected mechanism slot")
        payload = repr((self.scenario_key, self.canal_sites, self.mechanism_slots)).lower()
        for blocked in ("left", "right", "affected", "patient", "diagnostic"):
            if blocked in payload:
                raise ValueError(f"{self.scenario_key}: blocked token {blocked}")


def build_representative_bppv_scenario_design_catalog() -> dict[str, object]:
    """Build the starter representative BPPV scenario design catalog."""

    scenarios = tuple(_scenario_row(spec) for spec in SCENARIO_SPECS)
    summary = _summary(scenarios)
    flags = {flag: False for flag in FAIL_CLOSED_FALSE_FLAGS}
    return {
        "packet_id": "representative_bppv_scenario_design_catalog",
        "date": PACKET_DATE,
        "status": PACKET_STATUS,
        "packet_scope": PACKET_SCOPE,
        "representative_bppv_scenario_design_catalog_path": (
            REPRESENTATIVE_BPPV_SCENARIO_DESIGN_CATALOG_PATH
        ),
        "runtime_report_surface_field": RUNTIME_REPORT_SURFACE_FIELD,
        "scenario_keys": SCENARIO_KEYS,
        "canal_ids": CANAL_IDS,
        "canal_aliases": dict(CANAL_ALIASES),
        "scenario_families": SCENARIO_FAMILIES,
        "topology_types": TOPOLOGY_TYPES,
        "mechanism_tokens": MECHANISM_TOKENS,
        "runtime_readiness_states": RUNTIME_READINESS_STATES,
        "representative_scenarios": scenarios,
        "runtime_report_surface": _runtime_report_surface(summary),
        "summary": summary,
        "allowed_next_steps": (
            "select_first_cupulolithiasis_runtime_design_candidate",
            "add_more_scenario_rows_after_current_representatives_are_stable",
            "resolve_multiple_canal_mechanism_slots_before exact variant runtime",
        ),
        "blocked_actions": (
            "infer_patient_canal_or_side",
            "create_diagnostic_or_laterality_output",
            "create_treatment_recommendation",
            "import_source_values",
            "create_source_derived_geometry",
            "create_cupulolithiasis_solver_behavior_from_catalog_only",
        ),
        "representative_scenario_catalog_created": True,
        "single_canal_representatives_named": True,
        "posterior_representative_named": True,
        "horizontal_canalolithiasis_representative_named": True,
        "horizontal_cupulolithiasis_representative_named": True,
        "multiple_canal_representatives_named": True,
        "same_labyrinth_pscc_lscc_representative_named": True,
        "bilateral_lscc_representative_named": True,
        "bilateral_pscc_representative_named": True,
        "neutral_labyrinth_tokens_used": True,
        "future_scenario_expansion_allowed": True,
        "next_safe_goal": NEXT_SAFE_GOAL,
        **flags,
    }


def build_representative_bppv_scenario_design_catalog_surface() -> dict[str, object]:
    """Return the compact scenario catalog surface for runtime reports."""

    catalog = build_representative_bppv_scenario_design_catalog()
    surface = catalog.get("runtime_report_surface")
    if not isinstance(surface, dict):
        raise ValueError("runtime report surface missing")
    return dict(surface)


def validate_representative_bppv_scenario_design_catalog(
    catalog: dict[str, object],
) -> list[str]:
    """Validate the representative scenario catalog stays small and nonclinical."""

    errors: list[str] = []
    if catalog.get("status") != PACKET_STATUS:
        errors.append("status: unexpected")
    if catalog.get("packet_scope") != PACKET_SCOPE:
        errors.append("packet_scope: unexpected")
    if catalog.get("runtime_report_surface_field") != RUNTIME_REPORT_SURFACE_FIELD:
        errors.append("runtime_report_surface_field: unexpected")
    for field, expected in (
        ("scenario_keys", SCENARIO_KEYS),
        ("canal_ids", CANAL_IDS),
        ("scenario_families", SCENARIO_FAMILIES),
        ("topology_types", TOPOLOGY_TYPES),
        ("mechanism_tokens", MECHANISM_TOKENS),
        ("runtime_readiness_states", RUNTIME_READINESS_STATES),
    ):
        if catalog.get(field) != expected:
            errors.append(f"{field}: unexpected")
    for flag in TRUE_CATALOG_FLAGS:
        if catalog.get(flag) is not True:
            errors.append(f"{flag}: must be true")
    for flag in FAIL_CLOSED_FALSE_FLAGS:
        if catalog.get(flag) is not False:
            errors.append(f"{flag}: must remain false")

    scenarios = catalog.get("representative_scenarios")
    if not isinstance(scenarios, tuple):
        errors.append("representative_scenarios: must be tuple")
    else:
        errors.extend(_validate_scenarios(scenarios))

    summary = catalog.get("summary")
    if isinstance(summary, dict):
        errors.extend(_validate_summary(summary))
    else:
        errors.append("summary: missing")

    surface = catalog.get("runtime_report_surface")
    if isinstance(surface, dict):
        errors.extend(_validate_runtime_report_surface(surface))
    else:
        errors.append("runtime_report_surface: missing")
    return errors


def _scenario_row(spec: dict[str, object]) -> dict[str, object]:
    return RepresentativeBppvScenarioDesign(
        scenario_key=str(spec["scenario_key"]),
        display_name=str(spec["display_name"]),
        scenario_family=str(spec["scenario_family"]),
        topology=str(spec["topology"]),
        canal_sites=tuple(str(site) for site in spec["canal_sites"]),  # type: ignore[index]
        canal_ids=tuple(str(canal_id) for canal_id in spec["canal_ids"]),  # type: ignore[index]
        mechanism_slots=tuple(str(slot) for slot in spec["mechanism_slots"]),  # type: ignore[index]
        mechanism_resolution=str(spec["mechanism_resolution"]),
        runtime_readiness=str(spec["runtime_readiness"]),
        implementation_priority=str(spec["implementation_priority"]),
        design_role=str(spec["design_role"]),
        next_design_need=str(spec["next_design_need"]),
    ).as_dict()


def _summary(scenarios: tuple[dict[str, object], ...]) -> dict[str, object]:
    return {
        "scenario_count": len(scenarios),
        "single_canal_scenario_count": _count_field(
            scenarios, "scenario_family", "single_canal"
        ),
        "multiple_canal_scenario_count": _count_field(
            scenarios, "scenario_family", "multiple_canal"
        ),
        "posterior_family_scenario_count": _count_canal(scenarios, "posterior"),
        "horizontal_family_scenario_count": _count_canal(scenarios, "horizontal"),
        "exact_single_mechanism_scenario_count": _count_field(
            scenarios, "mechanism_resolution", "exact_single_mechanism"
        ),
        "deferred_per_site_mechanism_scenario_count": _count_field(
            scenarios, "mechanism_resolution", "per_site_mechanism_deferred"
        ),
        "exact_canalolithiasis_scenario_count": _count_mechanism(
            scenarios, ".canalolithiasis"
        ),
        "exact_cupulolithiasis_scenario_count": _count_mechanism(
            scenarios, ".cupulolithiasis"
        ),
        "active_single_canal_runtime_scenario_count": _count_field(
            scenarios,
            "runtime_readiness",
            "active_single_canal_particle_runtime_available",
        ),
        "p0_multiple_canal_episode_runtime_starter_count": _count_field(
            scenarios,
            "runtime_readiness",
            "p0_episode_runtime_available_with_generic_mechanism_slots",
        ),
        "inventory_only_scenario_count": _count_field(
            scenarios,
            "runtime_readiness",
            "inventory_only_runtime_episode_not_created",
        ),
        "design_named_runtime_behavior_not_created_count": _count_field(
            scenarios,
            "runtime_readiness",
            "design_named_runtime_behavior_not_created",
        ),
        "new_runtime_behavior_count": 0,
        "cupulolithiasis_specific_runtime_behavior_count": 0,
        "source_value_count": 0,
        "clinical_selection_count": 0,
        "next_safe_goal": NEXT_SAFE_GOAL,
    }


def _runtime_report_surface(summary: dict[str, object]) -> dict[str, object]:
    return {
        "status": RUNTIME_REPORT_SURFACE_STATUS,
        "catalog_status": PACKET_STATUS,
        "packet_scope": PACKET_SCOPE,
        "runtime_report_surface_field": RUNTIME_REPORT_SURFACE_FIELD,
        "scenario_keys": SCENARIO_KEYS,
        "single_canal_representatives": (
            "posterior_canalolithiasis_single_canal",
            "horizontal_canalolithiasis_single_canal",
            "horizontal_cupulolithiasis_single_canal",
        ),
        "multiple_canal_representatives": (
            "same_labyrinth_pscc_lscc",
            "bilateral_lscc",
            "bilateral_pscc",
        ),
        "first_cupulolithiasis_candidate": (
            "horizontal_cupulolithiasis_single_canal"
        ),
        "summary": dict(summary),
        "new_runtime_behavior_created": False,
        "cupulolithiasis_specific_runtime_behavior_created": False,
        "source_values_imported": False,
        "source_derived_geometry_created": False,
        "diagnostic_canal_selection_created": False,
        "laterality_inference_created": False,
        "clinical_output_authorized": False,
        "treatment_recommendation_created": False,
        "patient_data_included": False,
        "patient_scoped_selection_created": False,
    }


def _count_field(
    scenarios: tuple[dict[str, object], ...],
    field: str,
    expected: str,
) -> int:
    return sum(1 for scenario in scenarios if scenario.get(field) == expected)


def _count_canal(scenarios: tuple[dict[str, object], ...], canal_id: str) -> int:
    return sum(1 for scenario in scenarios if canal_id in scenario.get("canal_ids", ()))


def _count_mechanism(scenarios: tuple[dict[str, object], ...], token: str) -> int:
    return sum(
        1
        for scenario in scenarios
        if any(str(slot).endswith(token) for slot in scenario.get("mechanism_slots", ()))
    )


def _validate_scenarios(
    scenarios: tuple[dict[str, object], ...],
) -> list[str]:
    errors: list[str] = []
    if tuple(scenario.get("scenario_key") for scenario in scenarios) != SCENARIO_KEYS:
        errors.append("representative_scenarios: unexpected order")
    for scenario in scenarios:
        if scenario.get("representative_scenario_created") is not True:
            errors.append(f"{scenario.get('scenario_key')}: created flag")
        for field in FAIL_CLOSED_FALSE_FLAGS:
            if scenario.get(field) is not False:
                errors.append(f"{scenario.get('scenario_key')}.{field}: false")
        payload = repr(scenario).lower()
        for blocked in ("left", "right", "affected", "patient_specific"):
            if blocked in payload:
                errors.append(f"{scenario.get('scenario_key')}: blocked token {blocked}")
    return errors


def _validate_summary(summary: dict[str, object]) -> list[str]:
    errors: list[str] = []
    expected = {
        "scenario_count": 6,
        "single_canal_scenario_count": 3,
        "multiple_canal_scenario_count": 3,
        "posterior_family_scenario_count": 3,
        "horizontal_family_scenario_count": 4,
        "exact_single_mechanism_scenario_count": 3,
        "deferred_per_site_mechanism_scenario_count": 3,
        "exact_canalolithiasis_scenario_count": 2,
        "exact_cupulolithiasis_scenario_count": 1,
        "active_single_canal_runtime_scenario_count": 2,
        "p0_multiple_canal_episode_runtime_starter_count": 2,
        "inventory_only_scenario_count": 1,
        "design_named_runtime_behavior_not_created_count": 1,
        "new_runtime_behavior_count": 0,
        "cupulolithiasis_specific_runtime_behavior_count": 0,
        "source_value_count": 0,
        "clinical_selection_count": 0,
        "next_safe_goal": NEXT_SAFE_GOAL,
    }
    for field, expected_value in expected.items():
        if summary.get(field) != expected_value:
            errors.append(f"summary.{field}: unexpected")
    return errors


def _validate_runtime_report_surface(surface: dict[str, object]) -> list[str]:
    errors: list[str] = []
    if surface.get("status") != RUNTIME_REPORT_SURFACE_STATUS:
        errors.append("runtime_report_surface.status: unexpected")
    if surface.get("catalog_status") != PACKET_STATUS:
        errors.append("runtime_report_surface.catalog_status: unexpected")
    if surface.get("runtime_report_surface_field") != RUNTIME_REPORT_SURFACE_FIELD:
        errors.append("runtime_report_surface.field: unexpected")
    if surface.get("first_cupulolithiasis_candidate") != (
        "horizontal_cupulolithiasis_single_canal"
    ):
        errors.append("runtime_report_surface.first_cupulolithiasis_candidate")
    for field in FAIL_CLOSED_FALSE_FLAGS:
        if surface.get(field) is not False:
            errors.append(f"runtime_report_surface.{field}: false")
    summary = surface.get("summary")
    if isinstance(summary, dict):
        errors.extend(_validate_summary(summary))
    else:
        errors.append("runtime_report_surface.summary: missing")
    return errors
