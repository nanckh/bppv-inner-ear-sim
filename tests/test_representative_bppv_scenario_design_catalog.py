from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox.particle_fluid_runtime_v1_smoke import (
    run_multi_canal_particle_fluid_runtime_v1_smoke,
    run_multiple_canal_particle_fluid_episode_v1_smoke,
    run_particle_fluid_runtime_v1_smoke,
    run_single_canal_particle_fluid_runtime_v1_smoke,
)
from bppv_sim_lab.physics_sandbox.representative_bppv_scenario_design_catalog import (
    FAIL_CLOSED_FALSE_FLAGS,
    NEXT_SAFE_GOAL,
    PACKET_SCOPE,
    PACKET_STATUS,
    REPRESENTATIVE_BPPV_SCENARIO_DESIGN_CATALOG_PATH,
    RUNTIME_REPORT_SURFACE_FIELD,
    SCENARIO_KEYS,
    TRUE_CATALOG_FLAGS,
    build_representative_bppv_scenario_design_catalog,
    build_representative_bppv_scenario_design_catalog_surface,
    validate_representative_bppv_scenario_design_catalog,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import source_library_available

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="BPPV source library not present locally",
)


REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_FILE = (
    REPO_ROOT
    / "src"
    / "bppv_sim_lab"
    / "physics_sandbox"
    / "representative_bppv_scenario_design_catalog.py"
)
DOC_FILE = REPO_ROOT / REPRESENTATIVE_BPPV_SCENARIO_DESIGN_CATALOG_PATH
README_FILE = REPO_ROOT / "README.md"
ALLOWED_IMPORTS = {"__future__", "dataclasses", "typing"}


def _catalog() -> dict[str, object]:
    return build_representative_bppv_scenario_design_catalog()


def _scenarios_by_key(catalog: dict[str, object]) -> dict[str, dict[str, object]]:
    return {
        str(scenario["scenario_key"]): scenario
        for scenario in catalog["representative_scenarios"]
    }


def test_representative_bppv_scenario_catalog_summary_and_validation() -> None:
    catalog = _catalog()
    summary = catalog["summary"]

    assert catalog["status"] == PACKET_STATUS
    assert catalog["packet_scope"] == PACKET_SCOPE
    assert validate_representative_bppv_scenario_design_catalog(catalog) == []
    assert catalog["scenario_keys"] == SCENARIO_KEYS
    assert summary["scenario_count"] == 6
    assert summary["single_canal_scenario_count"] == 3
    assert summary["multiple_canal_scenario_count"] == 3
    assert summary["posterior_family_scenario_count"] == 3
    assert summary["horizontal_family_scenario_count"] == 4
    assert summary["exact_single_mechanism_scenario_count"] == 3
    assert summary["deferred_per_site_mechanism_scenario_count"] == 3
    assert summary["exact_canalolithiasis_scenario_count"] == 2
    assert summary["exact_cupulolithiasis_scenario_count"] == 1
    assert summary["active_single_canal_runtime_scenario_count"] == 2
    assert summary["p0_multiple_canal_episode_runtime_starter_count"] == 2
    assert summary["inventory_only_scenario_count"] == 1
    assert summary["cupulolithiasis_specific_runtime_behavior_count"] == 0
    assert summary["new_runtime_behavior_count"] == 0
    assert summary["next_safe_goal"] == NEXT_SAFE_GOAL


def test_representative_bppv_scenario_catalog_names_requested_scenarios() -> None:
    scenarios = _scenarios_by_key(_catalog())

    assert set(scenarios) == set(SCENARIO_KEYS)
    posterior = scenarios["posterior_canalolithiasis_single_canal"]
    horizontal_canalolithiasis = scenarios[
        "horizontal_canalolithiasis_single_canal"
    ]
    horizontal_cupulolithiasis = scenarios[
        "horizontal_cupulolithiasis_single_canal"
    ]
    same_labyrinth = scenarios["same_labyrinth_pscc_lscc"]
    bilateral_lscc = scenarios["bilateral_lscc"]
    bilateral_pscc = scenarios["bilateral_pscc"]

    assert posterior["canal_aliases"] == ("PSCC",)
    assert posterior["mechanism_slots"] == ("posterior.canalolithiasis",)
    assert posterior["runtime_readiness"] == (
        "active_single_canal_particle_runtime_available"
    )
    assert horizontal_canalolithiasis["canal_aliases"] == ("LSCC",)
    assert horizontal_canalolithiasis["mechanism_slots"] == (
        "horizontal.canalolithiasis",
    )
    assert horizontal_cupulolithiasis["canal_aliases"] == ("LSCC",)
    assert horizontal_cupulolithiasis["mechanism_slots"] == (
        "horizontal.cupulolithiasis",
    )
    assert horizontal_cupulolithiasis["runtime_readiness"] == (
        "design_named_runtime_behavior_not_created"
    )
    assert same_labyrinth["canal_aliases"] == ("PSCC", "LSCC")
    assert same_labyrinth["topology"] == "same_labyrinth_two_canal"
    assert bilateral_lscc["canal_aliases"] == ("LSCC", "LSCC")
    assert bilateral_lscc["topology"] == "dual_labyrinth_same_canal"
    assert bilateral_pscc["canal_aliases"] == ("PSCC", "PSCC")
    assert bilateral_pscc["topology"] == "dual_labyrinth_same_canal"


def test_representative_bppv_scenario_catalog_surface_is_runtime_visible() -> None:
    catalog = _catalog()
    surface = build_representative_bppv_scenario_design_catalog_surface()

    assert surface == catalog["runtime_report_surface"]
    assert surface["runtime_report_surface_field"] == RUNTIME_REPORT_SURFACE_FIELD
    assert surface["single_canal_representatives"] == (
        "posterior_canalolithiasis_single_canal",
        "horizontal_canalolithiasis_single_canal",
        "horizontal_cupulolithiasis_single_canal",
    )
    assert surface["multiple_canal_representatives"] == (
        "same_labyrinth_pscc_lscc",
        "bilateral_lscc",
        "bilateral_pscc",
    )
    assert surface["first_cupulolithiasis_candidate"] == (
        "horizontal_cupulolithiasis_single_canal"
    )
    assert surface["summary"]["scenario_count"] == 6
    assert surface["new_runtime_behavior_created"] is False
    assert surface["cupulolithiasis_specific_runtime_behavior_created"] is False
    assert surface["clinical_output_authorized"] is False


@requires_source
def test_particle_fluid_runtime_reports_expose_representative_catalog() -> None:
    report = run_particle_fluid_runtime_v1_smoke()
    surface = report[RUNTIME_REPORT_SURFACE_FIELD]

    assert surface["status"] == (
        "representative_bppv_scenario_design_catalog_visible_in_runtime_report"
    )
    assert surface["summary"]["scenario_count"] == 6
    assert surface["first_cupulolithiasis_candidate"] == (
        "horizontal_cupulolithiasis_single_canal"
    )
    assert surface["cupulolithiasis_specific_runtime_behavior_created"] is False

    single_report = run_single_canal_particle_fluid_runtime_v1_smoke("horizontal")
    assert single_report[RUNTIME_REPORT_SURFACE_FIELD] == surface
    assert single_report["runtime_report"][RUNTIME_REPORT_SURFACE_FIELD] == surface

    multi_report = run_multi_canal_particle_fluid_runtime_v1_smoke()
    assert multi_report[RUNTIME_REPORT_SURFACE_FIELD] == surface

    episode_report = run_multiple_canal_particle_fluid_episode_v1_smoke()
    assert episode_report[RUNTIME_REPORT_SURFACE_FIELD] == surface


def test_representative_bppv_scenario_catalog_true_and_false_flags_documented() -> None:
    catalog = _catalog()
    doc = DOC_FILE.read_text(encoding="utf-8")

    for flag in TRUE_CATALOG_FLAGS:
        assert catalog[flag] is True
        assert f"`{flag} = true`" in doc
    for flag in FAIL_CLOSED_FALSE_FLAGS:
        assert catalog[flag] is False
        assert f"`{flag} = false`" in doc


def test_representative_bppv_scenario_catalog_payload_is_not_patient_or_value_scoped() -> None:
    catalog = _catalog()
    scenario_payload = [
        {
            "scenario_key": scenario["scenario_key"],
            "canal_sites": scenario["canal_sites"],
            "mechanism_slots": scenario["mechanism_slots"],
            "next_design_need": scenario["next_design_need"],
        }
        for scenario in catalog["representative_scenarios"]
    ]
    payload = json.dumps(
        {
            "scenarios": scenario_payload,
            "first_cupulolithiasis_candidate": catalog["runtime_report_surface"][
                "first_cupulolithiasis_candidate"
            ],
        },
        ensure_ascii=True,
    ).lower()

    for blocked in (
        "patient_specific",
        "diagnosis_output",
        "laterality_output",
        "treatment_plan",
        "left_",
        "right_",
    ):
        assert blocked not in payload


def test_representative_bppv_scenario_catalog_rejects_scope_mutations() -> None:
    catalog = _catalog()
    mutated = dict(catalog)
    mutated["horizontal_cupulolithiasis_representative_named"] = False
    mutated["cupulolithiasis_specific_runtime_behavior_created"] = True
    scenarios = list(catalog["representative_scenarios"])
    scenario = dict(scenarios[2])
    scenario["new_runtime_behavior_created"] = True
    scenarios[2] = scenario
    mutated["representative_scenarios"] = tuple(scenarios)

    errors = validate_representative_bppv_scenario_design_catalog(mutated)

    assert any(
        "horizontal_cupulolithiasis_representative_named" in error
        for error in errors
    )
    assert any(
        "cupulolithiasis_specific_runtime_behavior_created" in error
        for error in errors
    )
    assert any("new_runtime_behavior_created" in error for error in errors)


def test_representative_bppv_scenario_catalog_doc_and_readme_are_indexed() -> None:
    doc = DOC_FILE.read_text(encoding="utf-8")
    readme = README_FILE.read_text(encoding="utf-8")
    rel_doc = DOC_FILE.relative_to(REPO_ROOT).as_posix()

    assert rel_doc in readme
    for token in (
        "Representative BPPV Scenario Design Catalog",
        "representative_bppv_scenario_design_catalog",
        "posterior_canalolithiasis_single_canal",
        "horizontal_canalolithiasis_single_canal",
        "horizontal_cupulolithiasis_single_canal",
        "same_labyrinth_pscc_lscc",
        "bilateral_lscc",
        "bilateral_pscc",
        "horizontal_cupulolithiasis_representative_named = true",
        "cupulolithiasis_specific_runtime_behavior_created = false",
        NEXT_SAFE_GOAL,
    ):
        assert token in doc


def test_representative_bppv_scenario_catalog_import_boundary_is_explicit() -> None:
    tree = ast.parse(CODE_FILE.read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)

    assert imported <= ALLOWED_IMPORTS
