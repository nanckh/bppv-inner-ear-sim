"""Ewald law source contract for nonclinical BPPV modeling.

This module records the law-level bridge from canal flow polarity to
excitation/inhibition tokens. It does not emit clinical signs, diagnosis,
laterality, treatment guidance, patient-specific behavior, source-derived
numeric parameters, source geometry, or a runtime physics solver.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


EWALD_LAW_SOURCE_CONTRACT_STATUS: Final[str] = (
    "ewald_law_source_contract_ready_nonclinical"
)
EWALD_LAW_SOURCE_CONTRACT_DATE: Final[str] = "2026-06-08"

EWALD_LAW_PRIMITIVE_ORDER: Final[tuple[str, ...]] = (
    "ewald_first_law_plane_alignment_proxy",
    "ewald_second_law_excitatory_greater_response_proxy",
    "horizontal_ampullopetal_excitatory_proxy",
    "horizontal_ampullofugal_inhibitory_proxy",
    "vertical_ampullofugal_excitatory_proxy",
    "vertical_ampullopetal_inhibitory_proxy",
)

CANAL_SCOPE_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "all_semicircular_canals",
    "horizontal_canal",
    "vertical_canals",
    "posterior_vertical_canal",
)

FLOW_POLARITY_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "flow_direction_not_applicable",
    "excitatory_direction_proxy",
    "ampullopetal_or_utriculopetal_flow_proxy",
    "ampullofugal_or_utriculofugal_flow_proxy",
)

RESPONSE_POLARITY_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "plane_of_stimulated_canal_proxy",
    "excitatory_response_greater_than_inhibitory_proxy",
    "excitatory_proxy",
    "inhibitory_proxy",
)

RESPONSE_STRENGTH_TOKEN_ORDER: Final[tuple[str, ...]] = (
    "strength_not_applicable",
    "excitatory_greater_than_inhibitory_proxy",
    "response_strength_not_promoted",
)

EWALD_LAW_SOURCE_CONTRACT_GUARDS: Final[tuple[str, ...]] = (
    "ewald_law_explicit_source_contract",
    "law_contract_only_no_solver",
    "first_law_plane_alignment_recorded",
    "excitatory_greater_than_inhibitory_recorded",
    "horizontal_ampullopetal_excitatory_recorded",
    "horizontal_ampullofugal_inhibitory_recorded",
    "vertical_ampullofugal_excitatory_recorded",
    "vertical_ampullopetal_inhibitory_recorded",
    "posterior_canal_ampullofugal_excitation_anchored",
    "no_fast_slow_phase_conversion",
    "no_observer_view_conversion",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "no_patient_data_or_media_access",
    "no_left_right_laterality",
    "no_affected_side_inference",
    "no_diagnostic_canal_or_side_inference",
    "no_treatment_recommendation_output",
    "no_clinical_sign_output",
)

EWALD_LAW_SOURCE_CONTRACT_FAIL_CLOSED_BOUNDARY: Final[dict[str, bool]] = {
    "ewald_law_source_contract_created": True,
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

SOURCE_ANCHORS: Final[tuple[dict[str, str], ...]] = (
    {
        "source_key": "vertigo_imbalance_ch19_ewald_three_laws",
        "source_surface": "local_knowledge_vertigo_imbalance_ch19_lines_66_75",
        "model_role": "Ewald law names, canal-plane alignment, vertical-canal excitatory direction, lateral-canal opposite polarity, greater excitatory response",
        "runtime_use": "law_contract_only",
    },
    {
        "source_key": "vertigo_imbalance_ch01_biophysics_ewald_laws",
        "source_surface": "local_knowledge_vertigo_imbalance_ch01_lines_170_189",
        "model_role": "first-law sensitivity axis and third-law horizontal versus vertical canal polarization",
        "runtime_use": "law_contract_only",
    },
    {
        "source_key": "korean_neurology4_ch21_semicircular_canal_polarity",
        "source_surface": "local_typed_textbook_neurology4_content_02311_lines_9_11",
        "model_role": "horizontal ampullopetal excitation, horizontal ampullofugal inhibition, and reversed vertical-canal polarity",
        "runtime_use": "law_contract_only",
    },
    {
        "source_key": "korean_understanding_vertigo2_pscc_ampullofugal_excitation",
        "source_surface": "local_typed_textbook_understanding_vertigo2_content_02789_line_11",
        "model_role": "posterior-canal BPPV ampullofugal excitation anchor",
        "runtime_use": "law_contract_only",
    },
    {
        "source_key": "bhandari_2022_simulation_ewald_laws_source_card",
        "source_surface": "local_bppv_ocr_batch_001_source_cards_2026_06_01_page_2",
        "model_role": "simulation-paper source card records incorporation of Ewald laws",
        "runtime_use": "source_card_navigation_only",
    },
    {
        "source_key": "fnins_psc_nystagmus_ewald_claim",
        "source_surface": "literature_claim_manifest_2026_05_20_claim_037",
        "model_role": "posterior canal nystagmus claim links PSC canalithiasis to Ewald law; still requires page-check before numeric or observer-output promotion",
        "runtime_use": "claim_anchor_only",
    },
)

BLOCKED_SOURCE_FIELDS: Final[tuple[str, ...]] = (
    "body_text",
    "excerpt",
    "value",
    "numeric_value",
    "patient_data",
)

BLOCKED_CLINICAL_TOKENS: Final[tuple[str, ...]] = (
    "affected_side",
    "diagnosis",
    "diagnostic",
    "laterality",
    "patient_specific",
    "treatment",
    "recommendation",
)


@dataclass(frozen=True)
class EwaldLawPrimitive:
    """One law-level polarity primitive for nonclinical model contracts."""

    primitive_key: str
    law_token: str
    canal_scope_token: str
    flow_polarity_token: str
    response_polarity_token: str
    response_strength_token: str
    source_basis_tokens: tuple[str, ...]
    runtime_scope: str = "nonclinical_law_contract_only"

    def validate(self) -> "EwaldLawPrimitive":
        if self.primitive_key not in EWALD_LAW_PRIMITIVE_ORDER:
            raise ValueError("unknown Ewald law primitive")
        if self.canal_scope_token not in CANAL_SCOPE_TOKEN_ORDER:
            raise ValueError("invalid canal scope token")
        if self.flow_polarity_token not in FLOW_POLARITY_TOKEN_ORDER:
            raise ValueError("invalid flow polarity token")
        if self.response_polarity_token not in RESPONSE_POLARITY_TOKEN_ORDER:
            raise ValueError("invalid response polarity token")
        if self.response_strength_token not in RESPONSE_STRENGTH_TOKEN_ORDER:
            raise ValueError("invalid response strength token")
        if self.runtime_scope != "nonclinical_law_contract_only":
            raise ValueError("Ewald law primitive must remain nonclinical")
        if not self.source_basis_tokens:
            raise ValueError("source basis tokens must be present")
        joined = " ".join(
            (
                self.primitive_key,
                self.law_token,
                self.canal_scope_token,
                self.flow_polarity_token,
                self.response_polarity_token,
                self.response_strength_token,
                self.runtime_scope,
                *self.source_basis_tokens,
            )
        ).lower()
        blocked = tuple(token for token in BLOCKED_CLINICAL_TOKENS if token in joined)
        if blocked:
            raise ValueError(f"blocked clinical token in Ewald primitive: {blocked}")
        return self

    def as_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "primitive_key": self.primitive_key,
            "law_token": self.law_token,
            "canal_scope_token": self.canal_scope_token,
            "flow_polarity_token": self.flow_polarity_token,
            "response_polarity_token": self.response_polarity_token,
            "response_strength_token": self.response_strength_token,
            "source_basis_tokens": list(self.source_basis_tokens),
            "runtime_scope": self.runtime_scope,
        }


def build_ewald_law_primitives() -> tuple[EwaldLawPrimitive, ...]:
    """Return source-backed law primitives without clinical output promotion."""

    return (
        EwaldLawPrimitive(
            primitive_key="ewald_first_law_plane_alignment_proxy",
            law_token="ewald_first_law",
            canal_scope_token="all_semicircular_canals",
            flow_polarity_token="flow_direction_not_applicable",
            response_polarity_token="plane_of_stimulated_canal_proxy",
            response_strength_token="strength_not_applicable",
            source_basis_tokens=(
                "vertigo_imbalance_ch19_ewald_three_laws",
                "vertigo_imbalance_ch01_biophysics_ewald_laws",
            ),
        ),
        EwaldLawPrimitive(
            primitive_key="ewald_second_law_excitatory_greater_response_proxy",
            law_token="ewald_second_law",
            canal_scope_token="all_semicircular_canals",
            flow_polarity_token="excitatory_direction_proxy",
            response_polarity_token="excitatory_response_greater_than_inhibitory_proxy",
            response_strength_token="excitatory_greater_than_inhibitory_proxy",
            source_basis_tokens=(
                "vertigo_imbalance_ch19_ewald_three_laws",
                "vertigo_imbalance_ch01_biophysics_ewald_laws",
            ),
        ),
        EwaldLawPrimitive(
            primitive_key="horizontal_ampullopetal_excitatory_proxy",
            law_token="ewald_third_law_horizontal_polarity",
            canal_scope_token="horizontal_canal",
            flow_polarity_token="ampullopetal_or_utriculopetal_flow_proxy",
            response_polarity_token="excitatory_proxy",
            response_strength_token="excitatory_greater_than_inhibitory_proxy",
            source_basis_tokens=(
                "vertigo_imbalance_ch01_biophysics_ewald_laws",
                "korean_neurology4_ch21_semicircular_canal_polarity",
                "bhandari_2022_simulation_ewald_laws_source_card",
            ),
        ),
        EwaldLawPrimitive(
            primitive_key="horizontal_ampullofugal_inhibitory_proxy",
            law_token="ewald_third_law_horizontal_polarity",
            canal_scope_token="horizontal_canal",
            flow_polarity_token="ampullofugal_or_utriculofugal_flow_proxy",
            response_polarity_token="inhibitory_proxy",
            response_strength_token="response_strength_not_promoted",
            source_basis_tokens=(
                "vertigo_imbalance_ch01_biophysics_ewald_laws",
                "korean_neurology4_ch21_semicircular_canal_polarity",
                "bhandari_2022_simulation_ewald_laws_source_card",
            ),
        ),
        EwaldLawPrimitive(
            primitive_key="vertical_ampullofugal_excitatory_proxy",
            law_token="ewald_third_law_vertical_polarity",
            canal_scope_token="vertical_canals",
            flow_polarity_token="ampullofugal_or_utriculofugal_flow_proxy",
            response_polarity_token="excitatory_proxy",
            response_strength_token="excitatory_greater_than_inhibitory_proxy",
            source_basis_tokens=(
                "vertigo_imbalance_ch19_ewald_three_laws",
                "vertigo_imbalance_ch01_biophysics_ewald_laws",
                "korean_neurology4_ch21_semicircular_canal_polarity",
                "korean_understanding_vertigo2_pscc_ampullofugal_excitation",
                "fnins_psc_nystagmus_ewald_claim",
            ),
        ),
        EwaldLawPrimitive(
            primitive_key="vertical_ampullopetal_inhibitory_proxy",
            law_token="ewald_third_law_vertical_polarity",
            canal_scope_token="vertical_canals",
            flow_polarity_token="ampullopetal_or_utriculopetal_flow_proxy",
            response_polarity_token="inhibitory_proxy",
            response_strength_token="response_strength_not_promoted",
            source_basis_tokens=(
                "vertigo_imbalance_ch19_ewald_three_laws",
                "vertigo_imbalance_ch01_biophysics_ewald_laws",
                "korean_neurology4_ch21_semicircular_canal_polarity",
            ),
        ),
    )


def build_ewald_law_source_contract_report() -> dict[str, object]:
    """Build the nonclinical Ewald law source contract report."""

    primitives = tuple(primitive.validate() for primitive in build_ewald_law_primitives())
    if tuple(primitive.primitive_key for primitive in primitives) != (
        EWALD_LAW_PRIMITIVE_ORDER
    ):
        raise ValueError("Ewald law primitive order changed")

    report = {
        "status": EWALD_LAW_SOURCE_CONTRACT_STATUS,
        "contract_date": EWALD_LAW_SOURCE_CONTRACT_DATE,
        "contract_id": "ewald_law_flow_polarity_source_contract",
        "contract_scope": "source_backed_law_tokens_only_no_clinical_output",
        "primitive_order": list(EWALD_LAW_PRIMITIVE_ORDER),
        "canal_scope_token_order": list(CANAL_SCOPE_TOKEN_ORDER),
        "flow_polarity_token_order": list(FLOW_POLARITY_TOKEN_ORDER),
        "response_polarity_token_order": list(RESPONSE_POLARITY_TOKEN_ORDER),
        "response_strength_token_order": list(RESPONSE_STRENGTH_TOKEN_ORDER),
        "primitive_count": len(primitives),
        "primitives": [primitive.as_dict() for primitive in primitives],
        "source_anchors": [dict(anchor) for anchor in SOURCE_ANCHORS],
        "polarity_summary": _build_polarity_summary(primitives),
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "treatment_recommendation_output_created": False,
        "patient_data_included": False,
        "guard_results": list(EWALD_LAW_SOURCE_CONTRACT_GUARDS),
        "fail_closed_boundary": dict(
            EWALD_LAW_SOURCE_CONTRACT_FAIL_CLOSED_BOUNDARY
        ),
    }
    errors = validate_ewald_law_source_contract_report(report)
    if errors:
        raise ValueError("; ".join(errors))
    return report


def validate_ewald_law_source_contract_report(
    report: dict[str, object],
) -> list[str]:
    """Validate that the Ewald law contract remains source-backed and guarded."""

    errors: list[str] = []
    if report.get("status") != EWALD_LAW_SOURCE_CONTRACT_STATUS:
        errors.append("unexpected Ewald law contract status")
    if report.get("contract_scope") != (
        "source_backed_law_tokens_only_no_clinical_output"
    ):
        errors.append("contract scope changed")
    if report.get("primitive_order") != list(EWALD_LAW_PRIMITIVE_ORDER):
        errors.append("primitive order changed")
    if report.get("canal_scope_token_order") != list(CANAL_SCOPE_TOKEN_ORDER):
        errors.append("canal scope token order changed")
    if report.get("flow_polarity_token_order") != list(FLOW_POLARITY_TOKEN_ORDER):
        errors.append("flow polarity token order changed")
    if report.get("response_polarity_token_order") != list(RESPONSE_POLARITY_TOKEN_ORDER):
        errors.append("response polarity token order changed")
    if report.get("response_strength_token_order") != list(
        RESPONSE_STRENGTH_TOKEN_ORDER
    ):
        errors.append("response strength token order changed")
    if report.get("primitive_count") != len(EWALD_LAW_PRIMITIVE_ORDER):
        errors.append("primitive count mismatch")
    if report.get("guard_results") != list(EWALD_LAW_SOURCE_CONTRACT_GUARDS):
        errors.append("guard results changed")
    if report.get("fail_closed_boundary") != (
        EWALD_LAW_SOURCE_CONTRACT_FAIL_CLOSED_BOUNDARY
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

    primitives = report.get("primitives")
    if not isinstance(primitives, list) or len(primitives) != len(
        EWALD_LAW_PRIMITIVE_ORDER
    ):
        errors.append("primitives missing or wrong length")
    else:
        primitive_by_key: dict[str, dict[str, object]] = {}
        for primitive in primitives:
            if not isinstance(primitive, dict):
                errors.append("primitive row must be an object")
                continue
            key = primitive.get("primitive_key")
            if not isinstance(key, str):
                errors.append("primitive row missing key")
                continue
            primitive_by_key[key] = primitive
            for blocked in BLOCKED_SOURCE_FIELDS:
                if blocked in primitive:
                    errors.append(f"{key}: blocked source field {blocked}")
            try:
                EwaldLawPrimitive(
                    primitive_key=str(primitive.get("primitive_key")),
                    law_token=str(primitive.get("law_token")),
                    canal_scope_token=str(primitive.get("canal_scope_token")),
                    flow_polarity_token=str(primitive.get("flow_polarity_token")),
                    response_polarity_token=str(
                        primitive.get("response_polarity_token")
                    ),
                    response_strength_token=str(
                        primitive.get("response_strength_token")
                    ),
                    source_basis_tokens=tuple(
                        str(token)
                        for token in primitive.get("source_basis_tokens", ())
                    ),
                    runtime_scope=str(primitive.get("runtime_scope")),
                ).validate()
            except (TypeError, ValueError) as exc:
                errors.append(f"{key}: invalid primitive row: {exc}")
        if tuple(primitive_by_key) != EWALD_LAW_PRIMITIVE_ORDER:
            errors.append("primitive order mismatch")
        _validate_ewald_law_semantics(primitive_by_key, errors)

    source_anchors = report.get("source_anchors")
    if not isinstance(source_anchors, list) or len(source_anchors) < 5:
        errors.append("source anchors missing")
    else:
        source_keys = set()
        for anchor in source_anchors:
            if not isinstance(anchor, dict):
                errors.append("source anchor row must be an object")
                continue
            key = anchor.get("source_key")
            if not isinstance(key, str):
                errors.append("source anchor missing source_key")
                continue
            source_keys.add(key)
            for blocked in BLOCKED_SOURCE_FIELDS:
                if blocked in anchor:
                    errors.append(f"{key}: blocked source field {blocked}")
        required = {
            "vertigo_imbalance_ch19_ewald_three_laws",
            "vertigo_imbalance_ch01_biophysics_ewald_laws",
            "korean_neurology4_ch21_semicircular_canal_polarity",
            "korean_understanding_vertigo2_pscc_ampullofugal_excitation",
            "bhandari_2022_simulation_ewald_laws_source_card",
            "fnins_psc_nystagmus_ewald_claim",
        }
        if required - source_keys:
            errors.append("source anchors missing required Ewald basis")

    summary = report.get("polarity_summary")
    if not isinstance(summary, dict):
        errors.append("polarity summary missing")
    else:
        if summary.get("horizontal_excitatory_flow") != (
            "ampullopetal_or_utriculopetal_flow_proxy"
        ):
            errors.append("horizontal excitatory flow changed")
        if summary.get("horizontal_inhibitory_flow") != (
            "ampullofugal_or_utriculofugal_flow_proxy"
        ):
            errors.append("horizontal inhibitory flow changed")
        if summary.get("vertical_excitatory_flow") != (
            "ampullofugal_or_utriculofugal_flow_proxy"
        ):
            errors.append("vertical excitatory flow changed")
        if summary.get("vertical_inhibitory_flow") != (
            "ampullopetal_or_utriculopetal_flow_proxy"
        ):
            errors.append("vertical inhibitory flow changed")
        if summary.get("stronger_response_token") != (
            "excitatory_greater_than_inhibitory_proxy"
        ):
            errors.append("stronger response token changed")
    return errors


def _build_polarity_summary(
    primitives: tuple[EwaldLawPrimitive, ...],
) -> dict[str, str]:
    by_key = {primitive.primitive_key: primitive for primitive in primitives}
    return {
        "first_law_response_plane": by_key[
            "ewald_first_law_plane_alignment_proxy"
        ].response_polarity_token,
        "stronger_response_token": by_key[
            "ewald_second_law_excitatory_greater_response_proxy"
        ].response_strength_token,
        "horizontal_excitatory_flow": by_key[
            "horizontal_ampullopetal_excitatory_proxy"
        ].flow_polarity_token,
        "horizontal_inhibitory_flow": by_key[
            "horizontal_ampullofugal_inhibitory_proxy"
        ].flow_polarity_token,
        "vertical_excitatory_flow": by_key[
            "vertical_ampullofugal_excitatory_proxy"
        ].flow_polarity_token,
        "vertical_inhibitory_flow": by_key[
            "vertical_ampullopetal_inhibitory_proxy"
        ].flow_polarity_token,
    }


def _validate_ewald_law_semantics(
    primitive_by_key: dict[str, dict[str, object]],
    errors: list[str],
) -> None:
    first = primitive_by_key.get("ewald_first_law_plane_alignment_proxy")
    second = primitive_by_key.get("ewald_second_law_excitatory_greater_response_proxy")
    h_excite = primitive_by_key.get("horizontal_ampullopetal_excitatory_proxy")
    h_inhibit = primitive_by_key.get("horizontal_ampullofugal_inhibitory_proxy")
    v_excite = primitive_by_key.get("vertical_ampullofugal_excitatory_proxy")
    v_inhibit = primitive_by_key.get("vertical_ampullopetal_inhibitory_proxy")
    required = (first, second, h_excite, h_inhibit, v_excite, v_inhibit)
    if not all(isinstance(primitive, dict) for primitive in required):
        errors.append("Ewald law semantics require all primitive rows")
        return
    if first.get("response_polarity_token") != "plane_of_stimulated_canal_proxy":
        errors.append("first law plane-alignment token changed")
    if second.get("response_strength_token") != (
        "excitatory_greater_than_inhibitory_proxy"
    ):
        errors.append("second law response-strength token changed")
    if h_excite.get("flow_polarity_token") != (
        "ampullopetal_or_utriculopetal_flow_proxy"
    ) or h_excite.get("response_polarity_token") != "excitatory_proxy":
        errors.append("horizontal ampullopetal excitation changed")
    if h_inhibit.get("flow_polarity_token") != (
        "ampullofugal_or_utriculofugal_flow_proxy"
    ) or h_inhibit.get("response_polarity_token") != "inhibitory_proxy":
        errors.append("horizontal ampullofugal inhibition changed")
    if v_excite.get("flow_polarity_token") != (
        "ampullofugal_or_utriculofugal_flow_proxy"
    ) or v_excite.get("response_polarity_token") != "excitatory_proxy":
        errors.append("vertical ampullofugal excitation changed")
    if v_inhibit.get("flow_polarity_token") != (
        "ampullopetal_or_utriculopetal_flow_proxy"
    ) or v_inhibit.get("response_polarity_token") != "inhibitory_proxy":
        errors.append("vertical ampullopetal inhibition changed")
