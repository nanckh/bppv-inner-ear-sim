"""Horizontal cupulolithiasis nystagmus mapping boundary.

This module records a source-grounded, nonclinical mapping layer for why
horizontal-canal cupulolithiasis can differ by cupula attachment side. It uses
neutral educational tokens only. It does not emit diagnosis, laterality,
treatment guidance, patient-specific output, source-derived numeric values, or
calibrated clinical signs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from bppv_sim_lab.physics_sandbox.ewald_law_source_contract import (
    EWALD_LAW_SOURCE_CONTRACT_STATUS,
    build_ewald_law_source_contract_report,
    validate_ewald_law_source_contract_report,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_state_schema import (
    HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS,
    HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_transition import (
    HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_STATUS,
    build_horizontal_cupulolithiasis_p0_transition_report,
    validate_horizontal_cupulolithiasis_p0_transition_report,
)


HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS: Final[str] = (
    "horizontal_cupulolithiasis_nystagmus_mapping_ready_nonclinical"
)
HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_DATE: Final[str] = "2026-06-08"

ATTACHMENT_MAPPING_ORDER: Final[tuple[str, ...]] = (
    "cupula_canal_side",
    "cupula_utricular_side",
    "cupula_distributed",
    "attachment_site_unspecified",
)

POLARITY_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "utriculofugal_inhibitory_proxy",
    "utriculopetal_excitatory_proxy",
    "polarity_not_promoted",
)

MANEUVER_PATTERN_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "persistent_then_transient_same_direction_proxy",
    "persistent_direction_reversal_then_transient_proxy",
    "not_attachment_site_specific",
)

HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_GUARDS: Final[tuple[str, ...]] = (
    "source_grounded_mapping_boundary_only",
    "ewald_law_dependency_required",
    "horizontal_canal_only",
    "cupulolithiasis_separate_from_canalithiasis",
    "canal_side_and_utricular_side_attachment_not_collapsed",
    "utricular_side_not_collapsed_to_geotropic_mimic",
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

HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_FAIL_CLOSED_BOUNDARY: Final[
    dict[str, bool]
] = {
    "horizontal_cupulolithiasis_nystagmus_mapping_created": True,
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

SOURCE_ANCHORS: Final[tuple[dict[str, str], ...]] = (
    {
        "source_key": "oxford_vertigo_ch19_lc_apogeotropic_variant",
        "source_surface": "local_textbook_markdown",
        "model_role": "gravity-loaded cupula deflection and horizontal-canal excitation-inhibition context",
    },
    {
        "source_key": "ewald_law_source_contract",
        "source_surface": "src/bppv_sim_lab/physics_sandbox/ewald_law_source_contract.py",
        "model_role": "explicit law-level bridge from flow polarity to excitation/inhibition tokens",
    },
    {
        "source_key": "oxford_vertigo_ch19_cupulolithiasis_vs_canalolithiasis",
        "source_surface": "local_textbook_markdown",
        "model_role": "adherent debris gives sustained cupula deflection rather than free-particle endolymph flow",
    },
    {
        "source_key": "zuma_maia_2020_lateral_canal_management",
        "source_surface": "frontiers_open_article",
        "model_role": "apogeotropic horizontal-canal mechanisms include canal-side cupula, utricular-side cupula, and anterior-arm free particles",
    },
    {
        "source_key": "ramos_2019_where_are_particles",
        "source_surface": "open_article_search_digest_pending_local_pdf",
        "model_role": "canal-side and utricular-side cupula attachment differ by maneuver-step nystagmus trajectory",
    },
    {
        "source_key": "korean_bppv_conquer_2024_horizontal_cupulolithiasis",
        "source_surface": "local_typed_markdown",
        "model_role": "horizontal cupulolithiasis subtype complexity and utricular-side attachment context",
    },
    {
        "source_key": "light_cupula_review_boundary",
        "source_surface": "review_context",
        "model_role": "persistent geotropic pattern remains mimic or density-boundary context, not utricular-side cupulolithiasis default",
    },
)


@dataclass(frozen=True)
class HorizontalCupulolithiasisNystagmusMapping:
    """One neutral educational mapping for an attachment-side hypothesis."""

    attachment_site_token: str
    response_family_token: str
    site_down_polarity_token: str
    site_up_polarity_token: str
    maneuver_step_pattern_token: str
    mapped_mechanism_token: str
    source_basis_tokens: tuple[str, ...]
    runtime_scope: str = "nonclinical_mapping_boundary_only"

    def validate(self) -> "HorizontalCupulolithiasisNystagmusMapping":
        allowed_attachments = HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "attachment_site_token"
        ]
        if self.attachment_site_token not in allowed_attachments:
            raise ValueError("invalid attachment site token")
        allowed_responses = HORIZONTAL_CUPULOLITHIASIS_ALLOWED_ENUMS[
            "horizontal_response_family_token"
        ]
        if self.response_family_token not in allowed_responses:
            raise ValueError("invalid response family token")
        if self.site_down_polarity_token not in POLARITY_TOKEN_ORDER:
            raise ValueError("invalid site-down polarity token")
        if self.site_up_polarity_token not in POLARITY_TOKEN_ORDER:
            raise ValueError("invalid site-up polarity token")
        if self.maneuver_step_pattern_token not in MANEUVER_PATTERN_TOKEN_ORDER:
            raise ValueError("invalid maneuver pattern token")
        if self.runtime_scope != "nonclinical_mapping_boundary_only":
            raise ValueError("mapping must remain a nonclinical boundary")
        if not self.source_basis_tokens:
            raise ValueError("source basis tokens must be present")
        joined = " ".join(
            (
                self.attachment_site_token,
                self.response_family_token,
                self.site_down_polarity_token,
                self.site_up_polarity_token,
                self.maneuver_step_pattern_token,
                self.mapped_mechanism_token,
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
            raise ValueError(f"blocked clinical/laterality token in mapping: {blocked}")
        return self

    def as_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "attachment_site_token": self.attachment_site_token,
            "response_family_token": self.response_family_token,
            "site_down_polarity_token": self.site_down_polarity_token,
            "site_up_polarity_token": self.site_up_polarity_token,
            "maneuver_step_pattern_token": self.maneuver_step_pattern_token,
            "mapped_mechanism_token": self.mapped_mechanism_token,
            "source_basis_tokens": list(self.source_basis_tokens),
            "runtime_scope": self.runtime_scope,
        }


def build_horizontal_cupulolithiasis_nystagmus_mappings() -> tuple[
    HorizontalCupulolithiasisNystagmusMapping, ...
]:
    """Return the neutral source-grounded attachment-side mapping set."""

    return (
        HorizontalCupulolithiasisNystagmusMapping(
            attachment_site_token="cupula_canal_side",
            response_family_token="apogeotropic_persistent_proxy",
            site_down_polarity_token="utriculofugal_inhibitory_proxy",
            site_up_polarity_token="utriculopetal_excitatory_proxy",
            maneuver_step_pattern_token="persistent_then_transient_same_direction_proxy",
            mapped_mechanism_token="heavy_cupula_canal_side_attachment_proxy",
            source_basis_tokens=(
                "oxford_vertigo_ch19_lc_apogeotropic_variant",
                "zuma_maia_2020_lateral_canal_management",
                "ramos_2019_where_are_particles",
            ),
        ),
        HorizontalCupulolithiasisNystagmusMapping(
            attachment_site_token="cupula_utricular_side",
            response_family_token="apogeotropic_persistent_proxy",
            site_down_polarity_token="utriculofugal_inhibitory_proxy",
            site_up_polarity_token="utriculopetal_excitatory_proxy",
            maneuver_step_pattern_token="persistent_direction_reversal_then_transient_proxy",
            mapped_mechanism_token="heavy_cupula_utricular_side_attachment_proxy",
            source_basis_tokens=(
                "zuma_maia_2020_lateral_canal_management",
                "ramos_2019_where_are_particles",
                "korean_bppv_conquer_2024_horizontal_cupulolithiasis",
            ),
        ),
        HorizontalCupulolithiasisNystagmusMapping(
            attachment_site_token="cupula_distributed",
            response_family_token="response_family_unspecified",
            site_down_polarity_token="polarity_not_promoted",
            site_up_polarity_token="polarity_not_promoted",
            maneuver_step_pattern_token="not_attachment_site_specific",
            mapped_mechanism_token="distributed_attachment_review_required_proxy",
            source_basis_tokens=(
                "oxford_vertigo_ch19_cupulolithiasis_vs_canalolithiasis",
            ),
        ),
        HorizontalCupulolithiasisNystagmusMapping(
            attachment_site_token="attachment_site_unspecified",
            response_family_token="response_family_unspecified",
            site_down_polarity_token="polarity_not_promoted",
            site_up_polarity_token="polarity_not_promoted",
            maneuver_step_pattern_token="not_attachment_site_specific",
            mapped_mechanism_token="boundary_or_mimic_review_required_proxy",
            source_basis_tokens=(
                "light_cupula_review_boundary",
            ),
        ),
    )


def build_horizontal_cupulolithiasis_nystagmus_mapping_report() -> dict[str, object]:
    """Build the nonclinical mapping report."""

    ewald_report = build_ewald_law_source_contract_report()
    ewald_errors = validate_ewald_law_source_contract_report(ewald_report)
    if ewald_errors:
        raise ValueError("; ".join(ewald_errors))
    if ewald_report.get("status") != EWALD_LAW_SOURCE_CONTRACT_STATUS:
        raise ValueError("Ewald law source contract is not ready")

    transition_report = build_horizontal_cupulolithiasis_p0_transition_report()
    transition_errors = validate_horizontal_cupulolithiasis_p0_transition_report(
        transition_report
    )
    if transition_errors:
        raise ValueError("; ".join(transition_errors))
    if transition_report.get("status") != HORIZONTAL_CUPULOLITHIASIS_P0_TRANSITION_STATUS:
        raise ValueError("horizontal cupulolithiasis transition is not ready")

    mappings = tuple(
        mapping.validate()
        for mapping in build_horizontal_cupulolithiasis_nystagmus_mappings()
    )
    if tuple(mapping.attachment_site_token for mapping in mappings) != ATTACHMENT_MAPPING_ORDER:
        raise ValueError("attachment mapping order changed")

    response_by_scenario = {
        str(scenario["scenario_key"]): str(scenario["horizontal_response_family_token"])
        for scenario in transition_report["scenarios"]
        if isinstance(scenario, dict)
    }
    return {
        "status": HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS,
        "mapping_date": HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_DATE,
        "mapping_id": "horizontal_cupulolithiasis_attachment_nystagmus_mapping",
        "canal_id": "horizontal",
        "mapping_scope": "attachment_site_to_polarity_and_response_family_tokens_only",
        "ewald_law_dependency_status": ewald_report["status"],
        "transition_dependency_status": transition_report["status"],
        "attachment_mapping_order": list(ATTACHMENT_MAPPING_ORDER),
        "polarity_token_order": list(POLARITY_TOKEN_ORDER),
        "maneuver_pattern_token_order": list(MANEUVER_PATTERN_TOKEN_ORDER),
        "mappings": [mapping.as_dict() for mapping in mappings],
        "transition_response_by_scenario": response_by_scenario,
        "source_anchors": [dict(anchor) for anchor in SOURCE_ANCHORS],
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "treatment_recommendation_output_created": False,
        "patient_data_included": False,
        "guard_results": list(HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_GUARDS),
        "fail_closed_boundary": dict(
            HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_FAIL_CLOSED_BOUNDARY
        ),
    }


def validate_horizontal_cupulolithiasis_nystagmus_mapping_report(
    report: dict[str, object],
) -> list[str]:
    """Validate that the mapping report remains source-grounded and nonclinical."""

    errors: list[str] = []
    if report.get("status") != HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_STATUS:
        errors.append("unexpected mapping status")
    if report.get("canal_id") != "horizontal":
        errors.append("mapping must stay horizontal")
    if report.get("mapping_scope") != (
        "attachment_site_to_polarity_and_response_family_tokens_only"
    ):
        errors.append("mapping scope changed")
    if report.get("ewald_law_dependency_status") != EWALD_LAW_SOURCE_CONTRACT_STATUS:
        errors.append("Ewald law dependency is not ready")
    if report.get("attachment_mapping_order") != list(ATTACHMENT_MAPPING_ORDER):
        errors.append("attachment mapping order changed")
    if report.get("polarity_token_order") != list(POLARITY_TOKEN_ORDER):
        errors.append("polarity token order changed")
    if report.get("maneuver_pattern_token_order") != list(MANEUVER_PATTERN_TOKEN_ORDER):
        errors.append("maneuver pattern token order changed")
    if report.get("guard_results") != list(HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_GUARDS):
        errors.append("guard results changed")
    if report.get("fail_closed_boundary") != (
        HORIZONTAL_CUPULOLITHIASIS_NYSTAGMUS_MAPPING_FAIL_CLOSED_BOUNDARY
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

    response_by_scenario = report.get("transition_response_by_scenario")
    if not isinstance(response_by_scenario, dict):
        errors.append("transition_response_by_scenario missing")
    else:
        if response_by_scenario.get("cupula_canal_side_adherent_proxy") != (
            "apogeotropic_persistent_proxy"
        ):
            errors.append("canal-side response family must remain apogeotropic")
        if response_by_scenario.get("cupula_utricular_side_adherent_proxy") != (
            "apogeotropic_persistent_proxy"
        ):
            errors.append("utricular-side response family must remain apogeotropic")
        if response_by_scenario.get("light_cupula_mimic_boundary_proxy") != (
            "geotropic_persistent_proxy"
        ):
            errors.append("light-cupula mimic must remain geotropic boundary")

    mappings = report.get("mappings")
    if not isinstance(mappings, list) or len(mappings) != len(ATTACHMENT_MAPPING_ORDER):
        errors.append("mapping rows missing or wrong length")
    else:
        mapping_by_site = {}
        for mapping in mappings:
            if not isinstance(mapping, dict):
                errors.append("mapping row must be an object")
                continue
            site = mapping.get("attachment_site_token")
            if not isinstance(site, str):
                errors.append("mapping row missing attachment site")
                continue
            mapping_by_site[site] = mapping
            joined = " ".join(str(value) for value in mapping.values()).lower()
            blocked = tuple(
                token
                for token in HORIZONTAL_CUPULOLITHIASIS_BLOCKED_FIELD_TOKENS
                if token in joined
            )
            if blocked:
                errors.append(f"blocked clinical/laterality token in mapping {site}: {blocked}")
        if tuple(mapping_by_site) != ATTACHMENT_MAPPING_ORDER:
            errors.append("mapping attachment order mismatch")
        _validate_attachment_pair_mapping(mapping_by_site, errors)
    return errors


def _validate_attachment_pair_mapping(
    mapping_by_site: dict[str, dict[str, object]],
    errors: list[str],
) -> None:
    canal_side = mapping_by_site.get("cupula_canal_side")
    utricular_side = mapping_by_site.get("cupula_utricular_side")
    if not isinstance(canal_side, dict) or not isinstance(utricular_side, dict):
        errors.append("canal-side and utricular-side mappings must both exist")
        return
    if canal_side.get("response_family_token") != "apogeotropic_persistent_proxy":
        errors.append("canal-side attachment must map to apogeotropic proxy")
    if utricular_side.get("response_family_token") != "apogeotropic_persistent_proxy":
        errors.append("utricular-side attachment must map to apogeotropic proxy")
    if canal_side.get("maneuver_step_pattern_token") == (
        utricular_side.get("maneuver_step_pattern_token")
    ):
        errors.append("attachment sites must differ by maneuver-step pattern")
    if utricular_side.get("maneuver_step_pattern_token") != (
        "persistent_direction_reversal_then_transient_proxy"
    ):
        errors.append("utricular-side mapping must preserve direction-reversal pattern")
    if canal_side.get("maneuver_step_pattern_token") != (
        "persistent_then_transient_same_direction_proxy"
    ):
        errors.append("canal-side mapping must preserve same-direction pattern")
