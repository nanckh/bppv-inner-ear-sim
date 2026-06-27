from __future__ import annotations

import ast
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox.ewald_law_source_contract import (
    EWALD_LAW_PRIMITIVE_ORDER,
    EWALD_LAW_SOURCE_CONTRACT_FAIL_CLOSED_BOUNDARY,
    EWALD_LAW_SOURCE_CONTRACT_GUARDS,
    EWALD_LAW_SOURCE_CONTRACT_STATUS,
    SOURCE_ANCHORS,
    EwaldLawPrimitive,
    build_ewald_law_primitives,
    build_ewald_law_source_contract_report,
    validate_ewald_law_source_contract_report,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_FILE = (
    REPO_ROOT
    / "src"
    / "bppv_sim_lab"
    / "physics_sandbox"
    / "ewald_law_source_contract.py"
)
ALLOWED_IMPORTS = {
    "__future__",
    "dataclasses",
    "typing",
}


def test_ewald_law_source_contract_report_is_guarded() -> None:
    report = build_ewald_law_source_contract_report()

    assert report["status"] == EWALD_LAW_SOURCE_CONTRACT_STATUS
    assert report["contract_date"] == "2026-06-08"
    assert report["contract_id"] == "ewald_law_flow_polarity_source_contract"
    assert report["contract_scope"] == (
        "source_backed_law_tokens_only_no_clinical_output"
    )
    assert report["primitive_order"] == list(EWALD_LAW_PRIMITIVE_ORDER)
    assert report["primitive_count"] == 6
    assert report["guard_results"] == list(EWALD_LAW_SOURCE_CONTRACT_GUARDS)
    assert report["fail_closed_boundary"] == dict(
        EWALD_LAW_SOURCE_CONTRACT_FAIL_CLOSED_BOUNDARY
    )
    assert validate_ewald_law_source_contract_report(report) == []

    fail_closed = report["fail_closed_boundary"]
    assert fail_closed["ewald_law_source_contract_created"] is True
    assert fail_closed["runtime_physics_solver_created"] is False
    assert fail_closed["clinical_sign_output_created"] is False
    assert fail_closed["diagnostic_or_laterality_output_created"] is False
    assert fail_closed["treatment_recommendation_output_created"] is False


def test_ewald_law_contract_records_first_and_second_laws() -> None:
    report = build_ewald_law_source_contract_report()
    primitives = {row["primitive_key"]: row for row in report["primitives"]}

    first = primitives["ewald_first_law_plane_alignment_proxy"]
    second = primitives["ewald_second_law_excitatory_greater_response_proxy"]

    assert first["law_token"] == "ewald_first_law"
    assert first["canal_scope_token"] == "all_semicircular_canals"
    assert first["response_polarity_token"] == "plane_of_stimulated_canal_proxy"
    assert second["law_token"] == "ewald_second_law"
    assert second["response_polarity_token"] == (
        "excitatory_response_greater_than_inhibitory_proxy"
    )
    assert second["response_strength_token"] == (
        "excitatory_greater_than_inhibitory_proxy"
    )


def test_ewald_law_contract_records_horizontal_and_vertical_polarity() -> None:
    report = build_ewald_law_source_contract_report()
    primitives = {row["primitive_key"]: row for row in report["primitives"]}
    summary = report["polarity_summary"]

    assert primitives["horizontal_ampullopetal_excitatory_proxy"][
        "flow_polarity_token"
    ] == "ampullopetal_or_utriculopetal_flow_proxy"
    assert primitives["horizontal_ampullopetal_excitatory_proxy"][
        "response_polarity_token"
    ] == "excitatory_proxy"
    assert primitives["horizontal_ampullofugal_inhibitory_proxy"][
        "flow_polarity_token"
    ] == "ampullofugal_or_utriculofugal_flow_proxy"
    assert primitives["horizontal_ampullofugal_inhibitory_proxy"][
        "response_polarity_token"
    ] == "inhibitory_proxy"

    assert primitives["vertical_ampullofugal_excitatory_proxy"][
        "flow_polarity_token"
    ] == "ampullofugal_or_utriculofugal_flow_proxy"
    assert primitives["vertical_ampullofugal_excitatory_proxy"][
        "response_polarity_token"
    ] == "excitatory_proxy"
    assert primitives["vertical_ampullopetal_inhibitory_proxy"][
        "flow_polarity_token"
    ] == "ampullopetal_or_utriculopetal_flow_proxy"
    assert primitives["vertical_ampullopetal_inhibitory_proxy"][
        "response_polarity_token"
    ] == "inhibitory_proxy"

    assert summary["horizontal_excitatory_flow"] == (
        "ampullopetal_or_utriculopetal_flow_proxy"
    )
    assert summary["vertical_excitatory_flow"] == (
        "ampullofugal_or_utriculofugal_flow_proxy"
    )


def test_ewald_law_contract_records_sources_without_source_body_or_values() -> None:
    report = build_ewald_law_source_contract_report()

    assert report["source_anchors"] == [dict(anchor) for anchor in SOURCE_ANCHORS]
    source_keys = {anchor["source_key"] for anchor in report["source_anchors"]}
    assert {
        "vertigo_imbalance_ch19_ewald_three_laws",
        "vertigo_imbalance_ch01_biophysics_ewald_laws",
        "korean_neurology4_ch21_semicircular_canal_polarity",
        "korean_understanding_vertigo2_pscc_ampullofugal_excitation",
        "bhandari_2022_simulation_ewald_laws_source_card",
        "fnins_psc_nystagmus_ewald_claim",
    } == source_keys
    for anchor in report["source_anchors"]:
        assert "body_text" not in anchor
        assert "excerpt" not in anchor
        assert "value" not in anchor

    for primitive in report["primitives"]:
        assert "body_text" not in primitive
        assert "excerpt" not in primitive
        assert "value" not in primitive
        assert primitive["runtime_scope"] == "nonclinical_law_contract_only"
        assert primitive["source_basis_tokens"]


def test_ewald_law_primitives_reject_unknown_or_clinical_tokens() -> None:
    unsafe = EwaldLawPrimitive(
        primitive_key="horizontal_ampullopetal_excitatory_proxy",
        law_token="ewald_third_law_horizontal_polarity",
        canal_scope_token="horizontal_canal",
        flow_polarity_token="ampullopetal_or_utriculopetal_flow_proxy",
        response_polarity_token="excitatory_proxy",
        response_strength_token="excitatory_greater_than_inhibitory_proxy",
        source_basis_tokens=("affected_side_source",),
    )
    with pytest.raises(ValueError):
        unsafe.validate()

    unknown = EwaldLawPrimitive(
        primitive_key="horizontal_ampullopetal_excitatory_proxy",
        law_token="ewald_third_law_horizontal_polarity",
        canal_scope_token="horizontal_canal",
        flow_polarity_token="toward_ampulla_typo",
        response_polarity_token="excitatory_proxy",
        response_strength_token="excitatory_greater_than_inhibitory_proxy",
        source_basis_tokens=("vertigo_imbalance_ch01_biophysics_ewald_laws",),
    )
    with pytest.raises(ValueError):
        unknown.validate()


def test_ewald_law_builder_order_matches_contract() -> None:
    primitives = build_ewald_law_primitives()

    assert tuple(primitive.primitive_key for primitive in primitives) == (
        EWALD_LAW_PRIMITIVE_ORDER
    )


def test_ewald_law_source_contract_imports_stay_stdlib_only() -> None:
    tree = ast.parse(CODE_FILE.read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)

    assert imported <= ALLOWED_IMPORTS
