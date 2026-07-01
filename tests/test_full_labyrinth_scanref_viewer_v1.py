from __future__ import annotations

import ast
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox.full_labyrinth_scanref_viewer_v1 import (
    EXPECTED_GUARDRAILS,
    FULL_LABYRINTH_SCANREF_VIEWER_V1_STATUS,
    REQUIRED_ADMISSION_ROLES,
    STRUCTURE_SPECS,
    build_full_labyrinth_scanref_geometry,
    render_full_labyrinth_scanref_viewer_html,
    source_library_available,
    validate_full_labyrinth_scanref_geometry,
    write_full_labyrinth_scanref_viewer,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_FILE = (
    REPO_ROOT
    / "src"
    / "bppv_sim_lab"
    / "physics_sandbox"
    / "full_labyrinth_scanref_viewer_v1.py"
)
ALLOWED_IMPORTS = {
    "__future__",
    "argparse",
    "functools",
    "html",
    "json",
    "math",
    "os",
    "pathlib",
    "typing",
}

# Coarsen the voxel grid so the multi-hundred-megabyte STL decode stays light in
# tests while still exercising the real parse -> normalize -> admit pipeline.
TEST_COARSEN = 3.0

requires_source = pytest.mark.skipif(
    not source_library_available(),
    reason="David ScanRef source library not present locally",
)


def test_module_only_uses_stdlib_imports() -> None:
    tree = ast.parse(CODE_FILE.read_text(encoding="utf-8"))
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module.split(".")[0])
    assert roots <= ALLOWED_IMPORTS, roots - ALLOWED_IMPORTS


def test_structure_specs_cover_all_required_roles_and_modes() -> None:
    roles_with_structures = {
        spec["required_role"]
        for spec in STRUCTURE_SPECS
        if spec["required_role"] is not None
    }
    assert set(REQUIRED_ADMISSION_ROLES) <= roles_with_structures
    modes = {spec["render"] for spec in STRUCTURE_SPECS}
    assert modes == {"tube", "surface"}


@requires_source
def test_geometry_admits_full_labyrinth_from_real_decode() -> None:
    packet = build_full_labyrinth_scanref_geometry(TEST_COARSEN)
    assert validate_full_labyrinth_scanref_geometry(packet) == []
    assert packet["status"] == FULL_LABYRINTH_SCANREF_VIEWER_V1_STATUS
    assert packet["full_labyrinth_admission_passed"] is True
    assert packet["single_source_full_labyrinth"] is True
    assert packet["cross_source_frame_alignment_required"] is False

    admission = packet["admission"]
    assert admission["full_labyrinth_admission_passed"] is True
    assert admission["required_roles_present_count"] == len(REQUIRED_ADMISSION_ROLES)
    assert set(admission["required_roles_present"]) == set(REQUIRED_ADMISSION_ROLES)
    assert admission["all_structures_have_real_geometry"] is True
    assert admission["tube_structure_count"] >= 4
    assert admission["surface_structure_count"] >= 7


@requires_source
def test_tube_and_surface_structures_have_real_geometry() -> None:
    packet = build_full_labyrinth_scanref_geometry(TEST_COARSEN)
    assert len(packet["structures"]) == len(STRUCTURE_SPECS)
    for record in packet["structures"]:
        assert record["has_real_geometry"] is True, record["key"]
        assert record["source_facet_count_total"] > 0, record["key"]
        if record["render"] == "tube":
            assert len(record["centerline"]) >= 2, record["key"]
            assert all(len(p) == 3 for p in record["centerline"]), record["key"]
            assert record["tube_radius"] > 0, record["key"]
        else:
            count = record["render_triangle_count"]
            assert count > 0, record["key"]
            assert len(record["positions"]) == count * 9, record["key"]


@requires_source
def test_guardrails_keep_red_lane_closed() -> None:
    packet = build_full_labyrinth_scanref_geometry(TEST_COARSEN)
    assert packet["guardrails"] == EXPECTED_GUARDRAILS
    assert packet["guardrails"]["runtime_geometry_created"] is False
    assert packet["guardrails"]["clinical_output_created"] is False
    assert packet["guardrails"]["source_values_promoted_to_physics"] is False
    assert packet["guardrails"]["presentation_surfaces_are_viewer_cues"] is True


@requires_source
def test_structures_share_one_coherent_coordinate_frame() -> None:
    # All STL files must live in a single specimen frame: the bony shell should
    # enclose the rest (largest extent), and the cochlea should sit apart from
    # the anterior duct (distinct centroid), not co-located.
    packet = build_full_labyrinth_scanref_geometry(TEST_COARSEN)
    by_key = {s["key"]: s for s in packet["structures"]}

    def surface_extent(key: str) -> float:
        pos = by_key[key]["positions"]
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        return max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))

    def centroid(record: dict) -> tuple[float, float, float]:
        if record["render"] == "tube":
            pts = record["centerline"]
            n = len(pts)
            return (
                sum(p[0] for p in pts) / n,
                sum(p[1] for p in pts) / n,
                sum(p[2] for p in pts) / n,
            )
        pos = record["positions"]
        n = len(pos) // 3
        return (sum(pos[0::3]) / n, sum(pos[1::3]) / n, sum(pos[2::3]) / n)

    bony_extent = surface_extent("bony_labyrinth_shell")
    for key in ("cochlea", "utricle"):
        assert surface_extent(key) < bony_extent, key

    duct = centroid(by_key["anterior_semicircular_duct"])
    cochlea = centroid(by_key["cochlea"])
    separation = sum((duct[i] - cochlea[i]) ** 2 for i in range(3)) ** 0.5
    assert separation > 0.1, separation


@requires_source
def test_html_viewer_renders_all_structures(tmp_path: Path) -> None:
    packet = build_full_labyrinth_scanref_geometry(TEST_COARSEN)
    html = render_full_labyrinth_scanref_viewer_html(packet)
    assert "three.module.js" in html
    assert "TubeGeometry" in html
    assert "OrbitControls" in html
    for spec in STRUCTURE_SPECS:
        assert spec["display_name"] in html

    outputs = write_full_labyrinth_scanref_viewer(
        json_path=tmp_path / "viewer.json",
        html_path=tmp_path / "viewer.html",
        coarsen=TEST_COARSEN,
    )
    assert outputs["json"].is_file()
    assert outputs["html"].is_file()
