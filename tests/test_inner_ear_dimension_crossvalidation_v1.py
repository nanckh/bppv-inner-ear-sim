from __future__ import annotations

import ast
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox.full_labyrinth_scanref_viewer_v1 import (
    source_library_available,
)
from bppv_sim_lab.physics_sandbox.inner_ear_dimension_crossvalidation_v1 import (
    BRADSHAW_2010_REFERENCE,
    CANAL_DUCT_FILES,
    INNER_EAR_DIMENSION_CROSSVALIDATION_V1_STATUS,
    build_inner_ear_dimension_crossvalidation_report,
    render_markdown_report,
    validate_inner_ear_dimension_crossvalidation_report,
    write_inner_ear_dimension_crossvalidation_report,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_FILE = (
    REPO_ROOT
    / "src"
    / "bppv_sim_lab"
    / "physics_sandbox"
    / "inner_ear_dimension_crossvalidation_v1.py"
)
ALLOWED_IMPORT_ROOTS = {
    "__future__",
    "argparse",
    "functools",
    "json",
    "math",
    "pathlib",
    "typing",
    "bppv_sim_lab",
}

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="David ScanRef source library not present locally",
)


def test_module_import_roots_are_allowed() -> None:
    tree = ast.parse(CODE_FILE.read_text(encoding="utf-8"))
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module.split(".")[0])
    assert roots <= ALLOWED_IMPORT_ROOTS, roots - ALLOWED_IMPORT_ROOTS


def test_bradshaw_reference_has_three_canals_and_angles() -> None:
    assert set(BRADSHAW_2010_REFERENCE["radius_mm"]) == set(CANAL_DUCT_FILES)
    assert "PMID 19949828" in BRADSHAW_2010_REFERENCE["citation"]
    angles = BRADSHAW_2010_REFERENCE["interplanar_angle_deg"]
    assert len(angles) == 3
    for rec in angles.values():
        assert 80.0 <= rec["mean"] <= 95.0  # near-orthogonal human canals
        assert rec["sd"] > 0


@requires_source
def test_report_is_well_formed() -> None:
    report = build_inner_ear_dimension_crossvalidation_report()
    assert validate_inner_ear_dimension_crossvalidation_report(report) == []
    assert report["status"] == INNER_EAR_DIMENSION_CROSSVALIDATION_V1_STATUS
    assert set(report["canal_measurements"]) == set(CANAL_DUCT_FILES)
    assert len(report["interplanar_angle_comparison"]) == 3
    assert len(report["radius_ratio_comparison"]) == 3


@requires_source
def test_measurements_are_physically_sane() -> None:
    report = build_inner_ear_dimension_crossvalidation_report()
    for canal, rec in report["canal_measurements"].items():
        assert rec["radius_curvature_source_units"] > 0, canal
        assert rec["lumen_radius_source_units"] > 0, canal
        # lumen must be much smaller than the canal radius of curvature
        assert rec["lumen_over_radius"] < 0.2, canal
    # The lateral canal is the cleanest planar arc -> its circle fit is reliable.
    assert report["canal_measurements"]["lateral"]["radius_fit_reliable"] is True


@requires_source
def test_verdict_is_honest_about_what_validates() -> None:
    report = build_inner_ear_dimension_crossvalidation_report()
    verdict = report["verdict"]
    # Positive findings that are robust: lateral-involved angles + lumen ratio.
    assert verdict["angles_consistent_with_population_count"] >= 1
    assert report["lumen_over_radius"]["consistent"] is True
    # Honesty: absolute radius is explicitly NOT claimed validated, and the
    # report ships caveats explaining the method limits.
    assert verdict["absolute_canal_radius_validated"] is False
    assert isinstance(verdict["headline"], str) and verdict["headline"]
    assert len(report["caveats"]) >= 3


@requires_source
def test_writes_report_artifacts(tmp_path: Path) -> None:
    report = build_inner_ear_dimension_crossvalidation_report()
    markdown = render_markdown_report(report)
    assert "Inter-canal angles" in markdown
    assert "Bradshaw" in markdown

    outputs = write_inner_ear_dimension_crossvalidation_report(
        json_path=tmp_path / "xval.json",
        markdown_path=tmp_path / "xval.md",
    )
    assert outputs["json"].is_file()
    assert outputs["markdown"].is_file()
