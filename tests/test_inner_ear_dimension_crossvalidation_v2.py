from __future__ import annotations

import ast
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox.inner_ear_dimension_crossvalidation_v2 import (
    INNER_EAR_DIMENSION_CROSSVALIDATION_V2_STATUS,
    SPEDALIERE_2025_REFERENCE,
    build_inner_ear_dimension_crossvalidation_v2_report,
    david_morph_available,
    parse_ariadne_morph,
    render_markdown_report,
    validate_inner_ear_dimension_crossvalidation_v2_report,
    write_inner_ear_dimension_crossvalidation_v2_report,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_FILE = (
    REPO_ROOT
    / "src"
    / "bppv_sim_lab"
    / "physics_sandbox"
    / "inner_ear_dimension_crossvalidation_v2.py"
)
ALLOWED_IMPORT_ROOTS = {
    "__future__",
    "argparse",
    "functools",
    "json",
    "math",
    "pathlib",
    "re",
    "typing",
    "bppv_sim_lab",
}

requires_morph = pytest.mark.skipif(
    not david_morph_available(),
    reason="David Ariadne .morph report not present locally",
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


def test_morph_parser_handles_sections_and_values() -> None:
    sample = (
        "RADII OF CURVATURE\n\n"
        "Anterior duct: 4.001262 mm\n"
        "Lateral duct: 3.736025 mm\n\n"
        "IPSILATERAL ANGLES (UNCOUPLED)\n\n"
        "Anterior and Posterior ducts: 96.666481 Degrees\n"
    )
    parsed = parse_ariadne_morph(sample)
    assert parsed["RADII OF CURVATURE"]["Anterior duct"] == pytest.approx(4.001262)
    assert parsed["IPSILATERAL ANGLES (UNCOUPLED)"][
        "Anterior and Posterior ducts"
    ] == pytest.approx(96.666481)


def test_spedaliere_reference_has_normative_numbers() -> None:
    assert SPEDALIERE_2025_REFERENCE["n_ears"] == 54
    assert "41031437" in SPEDALIERE_2025_REFERENCE["citation"]
    total = SPEDALIERE_2025_REFERENCE["volume_mm3"]["total_inner_ear"]
    assert total["mean"] == 199.9 and total["sd"] == 22.8
    assert set(SPEDALIERE_2025_REFERENCE["scc_dimensions_mm"]) == {
        "superior_anterior",
        "posterior",
        "lateral",
    }


@requires_morph
def test_report_is_well_formed() -> None:
    report = build_inner_ear_dimension_crossvalidation_v2_report()
    assert validate_inner_ear_dimension_crossvalidation_v2_report(report) == []
    assert report["status"] == INNER_EAR_DIMENSION_CROSSVALIDATION_V2_STATUS
    assert len(report["interplanar_angle_comparison"]) == 3
    assert len(report["radius_comparison"]) == 3
    assert len(report["lumen_comparison"]) == 3


@requires_morph
def test_authoritative_angles_validate_against_bradshaw() -> None:
    report = build_inner_ear_dimension_crossvalidation_v2_report()
    verdict = report["verdict"]
    # The specimen's own angles are all within the Bradshaw human population.
    assert verdict["all_interplanar_angles_consistent"] is True
    assert verdict["lumen_radii_consistent_with_literature"] is True
    assert verdict["radius_lateral_is_smallest_like_humans"] is True
    assert verdict["specimen_representative_of_human_population"] is True


@requires_morph
def test_overall_size_validates_against_spedaliere_volume() -> None:
    report = build_inner_ear_dimension_crossvalidation_v2_report()
    vc = report["overall_size_comparison_vs_spedaliere"]
    assert vc is not None  # morph present implies source meshes present
    # Scale derived from the membranous lumen lands near the ~1 um/unit voxel scale.
    assert 0.7 <= vc["derived_scale_um_per_unit"] <= 1.3
    # Total AND the cochlear/vestibular split fall inside the Spedaliere n=54 ranges.
    for key in ("total_inner_ear", "cochlear", "vestibular"):
        assert vc[key]["within_normative_range"] is True, key
    assert report["verdict"]["overall_size_within_spedaliere_normative_range"] is True


@requires_morph
def test_bony_split_conserves_total_volume() -> None:
    report = build_inner_ear_dimension_crossvalidation_v2_report()
    vc = report["overall_size_comparison_vs_spedaliere"]
    total = vc["total_inner_ear"]["david_mm3"]
    parts = vc["cochlear"]["david_mm3"] + vc["vestibular"]["david_mm3"]
    assert abs(total - parts) / total < 0.02, (total, parts)


@requires_morph
def test_radius_offset_is_shown_to_be_definitional() -> None:
    report = build_inner_ear_dimension_crossvalidation_v2_report()
    # Ariadne radius tracks the enclosed-area-equivalent radius (R ~ sqrt(A/pi)),
    # which is why it is not directly comparable to Bradshaw's arc fit.
    assert report["verdict"]["radius_offset_vs_bradshaw_is_definitional"] is True
    assert (
        report["verdict"]["absolute_radius_directly_comparable_to_bradshaw"] is False
    )
    for rec in report["radius_comparison"]:
        assert 1.0 <= rec["ariadne_over_area_equivalent"] <= 1.1, rec["canal"]


@requires_morph
def test_writes_report_artifacts(tmp_path: Path) -> None:
    report = build_inner_ear_dimension_crossvalidation_v2_report()
    markdown = render_markdown_report(report)
    assert "Inter-canal angles" in markdown
    assert "Bradshaw" in markdown
    assert "Spedaliere" in markdown
    outputs = write_inner_ear_dimension_crossvalidation_v2_report(
        json_path=tmp_path / "xval2.json",
        markdown_path=tmp_path / "xval2.md",
    )
    assert outputs["json"].is_file()
    assert outputs["markdown"].is_file()
