"""Single-source full-labyrinth review viewer (David 2016 EarBank ScanRef).

Phase 2, loop 553+. This module replaces the fail-closed
"full_labyrinth_admission_passed = False" gate chain with a REAL pipeline that
actually materializes the inner-ear geometry and computes admission from the
decoded geometry that is present.

Every structure is decoded from ONE specimen -- the David et al. 2016
(Sci. Rep. srep32772, PMID 27604473) EarBank/Ariadne Homo sapiens ScanRef STL
set. Because all structures come from a single specimen in a single coordinate
frame, no cross-source frame alignment is required: the historical multi-source
overlay problem is dissolved rather than solved.

Anatomical labelling follows the paper's Fig. 1 / Supplementary legend:
  Sa, Sl, Sp  -> slender ducts of the anterior, lateral, posterior SCCs
  Aa, Al, Ap  -> anterior, lateral, posterior ampullae
  CCa, CCp    -> common crus (anterior + posterior limbs)
  UCa/UCl/UCp -> utricle (anterior / lateral-common / posterior portions)
  Sacculus    -> sacculus
  Cochlea     -> cochlea
  *_Cup_*     -> cupulae (gelatinous caps inside each ampulla)
  Bony        -> bony labyrinth shell

Rendering. The membranous semicircular ducts are, anatomically, the
endolymph-filled lumina the Ariadne dataset segmented ("digital description of
the endolymphatic fill"); the paper renders them as solid tubes. We reproduce
that faithfully by extracting each duct's centerline from its STL vertices
(PCA plane + angular binning for the planar arcs; principal-axis binning for the
near-linear common crus) and rendering a smooth solid tube of the measured
radius. The bulkier structures (ampullae, utricle, sacculus, cochlea, cupulae,
bony shell) are rendered as voxel-decimated surfaces.

This is a non-clinical visual review surface only. It does NOT promote source
coordinates to runtime physics, and it produces no clinical / diagnostic /
treatment / patient-specific output (see guardrails).
"""

from __future__ import annotations

import argparse
import json
from functools import lru_cache
from html import escape
from math import atan2, cos, dist, pi, sin
from pathlib import Path
from typing import Any, Final, Sequence


FULL_LABYRINTH_SCANREF_VIEWER_V1_STATUS: Final[str] = (
    "full_labyrinth_scanref_viewer_v1_ready_single_source_full_labyrinth_admitted"
)
FULL_LABYRINTH_SCANREF_VIEWER_V1_ID: Final[str] = (
    "full_labyrinth_scanref_viewer_v1_2026_06_21"
)
SOURCE_KEY: Final[str] = "david_2016_pmid_27604473"
TARGET_SIDE_FRAME: Final[str] = "right_normalized_labyrinth_view"

SOURCE_LIBRARY_ROOT: Final[Path] = (
    Path(__file__).resolve().parents[4] / "bppv-source-library"
)
DAVID_SCANREF_PREFIX: Final[str] = (
    "source_geometry_intake/david_2016_pmid_27604473/"
    "earbank_testdata_extracted_probe/TestData/TestData/Hsapiens/ScanRef"
)

THREE_JS_VERSION: Final[str] = "0.184.0"
THREE_JS_MODULE_URL: Final[str] = (
    f"https://cdn.jsdelivr.net/npm/three@{THREE_JS_VERSION}/build/three.module.js"
)
THREE_JS_CONTROLS_URL: Final[str] = (
    f"https://cdn.jsdelivr.net/npm/three@{THREE_JS_VERSION}/"
    "examples/jsm/controls/OrbitControls.js"
)

DEFAULT_JSON_PATH: Final[Path] = Path(
    "docs/research/visualization/full_labyrinth_scanref_viewer_v1_2026-06-21.json"
)
DEFAULT_HTML_PATH: Final[Path] = Path(
    "docs/research/visualization/full_labyrinth_scanref_viewer_v1_2026-06-21.html"
)

# Vertices loaded per duct STL for centerline extraction (strided sample).
_CENTERLINE_SAMPLE_TARGET: Final[int] = 8000
# Angular / axial bins along a duct; occupied bins become centerline nodes.
_CENTERLINE_BIN_COUNT: Final[int] = 80
# Default voxel cell (source units) for a surface spec that leaves it unset.
_DEFAULT_VOXEL_CELL_SIZE: Final[float] = 40.0
_ASCII_STL_BYTES_PER_FACET_ESTIMATE: Final[int] = 285

# Each structure: key, render mode ("tube" | "surface"), display, paper
# abbreviation, anatomical group, the admission "required role" it satisfies
# (or None), colour/opacity, the ScanRef-relative STL file(s), and -- per mode --
# a surface voxel "cell_size_mm"/"max_triangles" or nothing extra for tubes.
STRUCTURE_SPECS: Final[tuple[dict[str, Any], ...]] = (
    {
        "key": "anterior_semicircular_duct",
        "render": "tube",
        "display_name": "Anterior semicircular duct",
        "paper_abbrev": "Sa",
        "group": "membranous_duct",
        "required_role": "anterior_semicircular_canal",
        "color": "#e2524a",
        "opacity": 1.0,
        "files": ("Surfaces/ls_Hsapiens_Sa.stl",),
    },
    {
        "key": "lateral_semicircular_duct",
        "render": "tube",
        "display_name": "Lateral (horizontal) semicircular duct",
        "paper_abbrev": "Sl",
        "group": "membranous_duct",
        "required_role": None,
        "color": "#f0922b",
        "opacity": 1.0,
        "files": ("Surfaces/ls_Hsapiens_Sl.stl",),
    },
    {
        "key": "posterior_semicircular_duct",
        "render": "tube",
        "display_name": "Posterior semicircular duct",
        "paper_abbrev": "Sp",
        "group": "membranous_duct",
        "required_role": None,
        "color": "#d24fa0",
        "opacity": 1.0,
        "files": ("Surfaces/ls_Hsapiens_Sp.stl",),
    },
    {
        "key": "common_crus",
        "render": "tube",
        "display_name": "Common crus",
        "paper_abbrev": "CC",
        "group": "membranous_duct",
        "required_role": None,
        "color": "#b15bd0",
        "opacity": 1.0,
        "files": ("Surfaces/ls_Hsapiens_CCa.stl", "Surfaces/ls_Hsapiens_CCp.stl"),
    },
    {
        "key": "anterior_ampulla",
        "render": "surface",
        "cell_size_mm": 22,
        "max_triangles": 6000,
        "display_name": "Anterior ampulla",
        "paper_abbrev": "Aa",
        "group": "ampulla",
        "required_role": "ampulla",
        "color": "#b83d36",
        "opacity": 0.95,
        "files": ("Surfaces/ls_Hsapiens_Aa.stl",),
    },
    {
        "key": "lateral_ampulla",
        "render": "surface",
        "cell_size_mm": 22,
        "max_triangles": 6000,
        "display_name": "Lateral ampulla",
        "paper_abbrev": "Al",
        "group": "ampulla",
        "required_role": "ampulla",
        "color": "#c9741a",
        "opacity": 0.95,
        "files": ("Surfaces/ls_Hsapiens_Al.stl",),
    },
    {
        "key": "posterior_ampulla",
        "render": "surface",
        "cell_size_mm": 22,
        "max_triangles": 6000,
        "display_name": "Posterior ampulla",
        "paper_abbrev": "Ap",
        "group": "ampulla",
        "required_role": "ampulla",
        "color": "#a83b7f",
        "opacity": 0.95,
        "files": ("Surfaces/ls_Hsapiens_Ap.stl",),
    },
    {
        "key": "utricle",
        "render": "surface",
        "cell_size_mm": 55,
        "max_triangles": 9000,
        "display_name": "Utricle",
        "paper_abbrev": "U",
        "group": "vestibule",
        "required_role": "vestibule",
        "color": "#3f8f4f",
        "opacity": 0.9,
        "files": (
            "Surfaces/ls_Hsapiens_UCa.stl",
            "Surfaces/ls_Hsapiens_UCl.stl",
            "Surfaces/ls_Hsapiens_UCp.stl",
        ),
    },
    {
        "key": "sacculus",
        "render": "surface",
        "cell_size_mm": None,
        "display_name": "Sacculus",
        "paper_abbrev": "S",
        "group": "vestibule",
        "required_role": "vestibule",
        "color": "#2f9e8f",
        "opacity": 0.9,
        "files": ("Other/l_Hsapiens_Sacculus.stl",),
    },
    {
        "key": "cochlea",
        "render": "surface",
        "cell_size_mm": None,
        "display_name": "Cochlea",
        "paper_abbrev": "Cochlea",
        "group": "cochlea",
        "required_role": "cochlea",
        "color": "#3478c4",
        "opacity": 0.92,
        "files": ("Other/l_Hsapiens_Cochlea.stl",),
    },
    {
        "key": "anterior_cupula",
        "render": "surface",
        "cell_size_mm": None,
        "display_name": "Anterior cupula",
        "paper_abbrev": "Ant Cup",
        "group": "cupula",
        "required_role": "ampulla",
        "color": "#f4d03f",
        "opacity": 0.6,
        "files": (
            "Surfaces/ls_Hsapiens_Ant_Cup_Wall.stl",
            "Surfaces/ls_Hsapiens_Ant_Cup_Duct.stl",
            "Surfaces/ls_Hsapiens_Ant_Cup_Mid.stl",
            "Surfaces/ls_Hsapiens_Ant_Cup_Ut.stl",
        ),
    },
    {
        "key": "lateral_cupula",
        "render": "surface",
        "cell_size_mm": None,
        "display_name": "Lateral cupula",
        "paper_abbrev": "Lat Cup",
        "group": "cupula",
        "required_role": "ampulla",
        "color": "#e8c33a",
        "opacity": 0.6,
        "files": (
            "Surfaces/ls_Hsapiens_Lat_Cup_Wall.stl",
            "Surfaces/ls_Hsapiens_Lat_Cup_Duct.stl",
            "Surfaces/ls_Hsapiens_Lat_Cup_Mid.stl",
            "Surfaces/ls_Hsapiens_Lat_Cup_Ut.stl",
        ),
    },
    {
        "key": "posterior_cupula",
        "render": "surface",
        "cell_size_mm": None,
        "display_name": "Posterior cupula",
        "paper_abbrev": "Post Cup",
        "group": "cupula",
        "required_role": "ampulla",
        "color": "#d9b441",
        "opacity": 0.6,
        "files": (
            "Surfaces/ls_Hsapiens_Post_Cup_Wall.stl",
            "Surfaces/ls_Hsapiens_Post_Cup_Duct.stl",
            "Surfaces/ls_Hsapiens_Post_Cup_Mid.stl",
            "Surfaces/ls_Hsapiens_Post_Cup_Ut.stl",
        ),
    },
    {
        "key": "bony_labyrinth_shell",
        "render": "surface",
        "cell_size_mm": 95,
        "max_triangles": 9000,
        "display_name": "Bony labyrinth shell",
        "paper_abbrev": "Bony",
        "group": "bony",
        "required_role": "bony_labyrinth_shell",
        "color": "#9fb4c8",
        "opacity": 0.1,
        "files": ("Other/l_Hsapiens_Bony.stl",),
    },
)

REQUIRED_ADMISSION_ROLES: Final[tuple[str, ...]] = (
    "anterior_semicircular_canal",
    "cochlea",
    "vestibule",
    "ampulla",
    "bony_labyrinth_shell",
)

EXPECTED_GUARDRAILS: Final[dict[str, bool]] = {
    "runtime_geometry_created": False,
    "source_values_promoted_to_physics": False,
    "source_mesh_points_promoted_to_runtime": False,
    "clinical_output_created": False,
    "diagnosis_output_created": False,
    "treatment_recommendation_created": False,
    "patient_specific_output_created": False,
    "presentation_surfaces_are_viewer_cues": True,
    "single_source_specimen_only": True,
    "cross_source_frame_alignment_required": False,
}

Vec3 = tuple[float, float, float]


def _round(value: float) -> float:
    return round(float(value), 5)


def source_file_path(scanref_relative: str) -> Path:
    """Absolute path of a ScanRef-relative STL file in the source library."""

    return SOURCE_LIBRARY_ROOT / DAVID_SCANREF_PREFIX / scanref_relative


def source_library_available() -> bool:
    """True when the David ScanRef source tree is present locally."""

    return (SOURCE_LIBRARY_ROOT / DAVID_SCANREF_PREFIX).is_dir()


# --------------------------------------------------------------------------- #
# STL streaming                                                               #
# --------------------------------------------------------------------------- #
def _parse_ascii_stl_voxel_decimated(
    path: Path,
    cell_size: float | None,
    seen_voxels: set[tuple[int, int, int]] | None,
) -> tuple[list[list[Vec3]], int]:
    """Stream an ASCII STL, voxel-decimating to (triangles, total_facet_count).

    Voxel decimation keeps the first facet whose centroid lands in each occupied
    grid cell, giving uniform spatial coverage. ``cell_size is None`` keeps every
    facet; ``seen_voxels`` lets component files of one structure share a grid.
    """

    keep_all = cell_size is None or cell_size <= 0.0
    voxels = seen_voxels if seen_voxels is not None else set()
    triangles: list[list[Vec3]] = []
    current: list[Vec3] = []
    facet_index = -1
    with path.open(encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line = raw_line.lstrip()
            if line.startswith("facet"):
                facet_index += 1
                current = []
            elif line.startswith("vertex"):
                tokens = line.split()
                if len(tokens) != 4:
                    raise ValueError(f"{path}: malformed STL vertex line")
                current.append(
                    (float(tokens[1]), float(tokens[2]), float(tokens[3]))
                )
                if len(current) == 3:
                    if keep_all:
                        triangles.append(current)
                    else:
                        cx = (current[0][0] + current[1][0] + current[2][0]) / 3.0
                        cy = (current[0][1] + current[1][1] + current[2][1]) / 3.0
                        cz = (current[0][2] + current[1][2] + current[2][2]) / 3.0
                        key = (
                            round(cx / cell_size),
                            round(cy / cell_size),
                            round(cz / cell_size),
                        )
                        if key not in voxels:
                            voxels.add(key)
                            triangles.append(current)
    if facet_index < 0:
        raise ValueError(f"{path}: no STL facets found (not an ASCII STL?)")
    return triangles, facet_index + 1


def _parse_ascii_stl_vertices_strided(
    path: Path,
    target: int,
) -> tuple[list[Vec3], int]:
    """Stream an ASCII STL returning (strided vertex sample, total_facet_count)."""

    size = path.stat().st_size
    estimated_facets = max(1, size // _ASCII_STL_BYTES_PER_FACET_ESTIMATE)
    stride = max(1, estimated_facets // max(1, target))
    vertices: list[Vec3] = []
    facet_index = -1
    keep = False
    with path.open(encoding="utf-8", errors="replace") as handle:
        for raw_line in handle:
            line = raw_line.lstrip()
            if line.startswith("facet"):
                facet_index += 1
                keep = (facet_index % stride) == 0
            elif keep and line.startswith("vertex"):
                tokens = line.split()
                if len(tokens) != 4:
                    raise ValueError(f"{path}: malformed STL vertex line")
                vertices.append(
                    (float(tokens[1]), float(tokens[2]), float(tokens[3]))
                )
    if facet_index < 0:
        raise ValueError(f"{path}: no STL facets found (not an ASCII STL?)")
    return vertices, facet_index + 1


# --------------------------------------------------------------------------- #
# Centerline extraction (pure-Python PCA + binning)                           #
# --------------------------------------------------------------------------- #
def _jacobi_eigen_3x3(
    matrix: list[list[float]],
) -> tuple[list[float], list[list[float]]]:
    """Eigenvalues + eigenvectors of a symmetric 3x3 via Jacobi.

    The returned eigvecs are ROWS: eigvecs[k] is the eigenvector for eigvals[k].
    Reading them as columns transposes the basis, which leaves the eigenvalues
    and the orthonormality intact and is therefore invisible to both.
    """

    a = [row[:] for row in matrix]
    v = [[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)]
    for _ in range(100):
        p, q = 0, 1
        if abs(a[0][2]) > abs(a[p][q]):
            p, q = 0, 2
        if abs(a[1][2]) > abs(a[p][q]):
            p, q = 1, 2
        if abs(a[p][q]) < 1e-12:
            break
        phi = 0.5 * atan2(2.0 * a[p][q], a[q][q] - a[p][p])
        c, s = cos(phi), sin(phi)
        for k in range(3):
            akp, akq = a[k][p], a[k][q]
            a[k][p] = c * akp - s * akq
            a[k][q] = s * akp + c * akq
        for k in range(3):
            apk, aqk = a[p][k], a[q][k]
            a[p][k] = c * apk - s * aqk
            a[q][k] = s * apk + c * aqk
        for k in range(3):
            vkp, vkq = v[k][p], v[k][q]
            v[k][p] = c * vkp - s * vkq
            v[k][q] = s * vkp + c * vkq
    eigvals = [a[i][i] for i in range(3)]
    eigvecs = [[v[r][col] for r in range(3)] for col in range(3)]
    return eigvals, eigvecs


def _principal_axes(
    points: Sequence[Vec3],
) -> tuple[list[float], list[float], list[list[float]]]:
    """Return (centroid, eigvals ascending, eigvecs ascending) of the point set."""

    n = len(points)
    centroid = [sum(p[i] for p in points) / n for i in range(3)]
    cov = [[0.0] * 3 for _ in range(3)]
    for p in points:
        d = (p[0] - centroid[0], p[1] - centroid[1], p[2] - centroid[2])
        for i in range(3):
            for j in range(i, 3):
                cov[i][j] += d[i] * d[j]
    for i in range(3):
        for j in range(i, 3):
            cov[i][j] /= n
            cov[j][i] = cov[i][j]
    vals, vecs = _jacobi_eigen_3x3(cov)
    order = sorted(range(3), key=lambda k: vals[k])
    sorted_vals = [vals[k] for k in order]
    sorted_vecs = [list(vecs[k]) for k in order]
    return centroid, sorted_vals, sorted_vecs


def _duct_centerline(points: Sequence[Vec3]) -> tuple[list[Vec3], float]:
    """Ordered centerline polyline + median tube radius for a duct point cloud.

    Planar arcs (smallest eigenvalue << the next) are binned by angle within the
    fitted plane and the ring is broken at its largest gap; near-linear ducts
    (the common crus) are binned along their principal axis instead.
    """

    centroid, vals, vecs = _principal_axes(points)
    # vecs ascending by eigenvalue: vecs[0] is the plane normal (least spread).
    mid_axis, major_axis = vecs[1], vecs[2]
    planar_arc = vals[2] > 0.0 and (vals[1] / vals[2]) > 0.15

    def proj(p: Vec3, axis: Sequence[float]) -> float:
        return (
            (p[0] - centroid[0]) * axis[0]
            + (p[1] - centroid[1]) * axis[1]
            + (p[2] - centroid[2]) * axis[2]
        )

    bins: dict[int, list[Vec3]] = {}
    if planar_arc:
        for p in points:
            a = proj(p, major_axis)
            b = proj(p, mid_axis)
            theta = atan2(b, a)
            idx = int((theta + pi) / (2.0 * pi) * _CENTERLINE_BIN_COUNT)
            idx %= _CENTERLINE_BIN_COUNT
            bins.setdefault(idx, []).append(p)
        occupied = sorted(bins)
        # Break the ring at the largest circular gap -> open arc path.
        gaps = [
            ((occupied[(i + 1) % len(occupied)] - occupied[i]) % _CENTERLINE_BIN_COUNT, i)
            for i in range(len(occupied))
        ]
        _, gap_at = max(gaps)
        ordered = [
            occupied[(gap_at + 1 + k) % len(occupied)] for k in range(len(occupied))
        ]
    else:
        ts = [proj(p, major_axis) for p in points]
        t_min, t_max = min(ts), max(ts)
        span = (t_max - t_min) or 1.0
        for p, t in zip(points, ts):
            idx = min(
                _CENTERLINE_BIN_COUNT - 1,
                int((t - t_min) / span * _CENTERLINE_BIN_COUNT),
            )
            bins.setdefault(idx, []).append(p)
        ordered = sorted(bins)

    centerline: list[Vec3] = []
    radii: list[float] = []
    for idx in ordered:
        group = bins[idx]
        m = len(group)
        if m < 3:
            continue
        cp = (
            sum(g[0] for g in group) / m,
            sum(g[1] for g in group) / m,
            sum(g[2] for g in group) / m,
        )
        centerline.append(cp)
        radii.append(sum(dist(g, cp) for g in group) / m)
    median_radius = sorted(radii)[len(radii) // 2] if radii else 0.0
    return centerline, median_radius


# --------------------------------------------------------------------------- #
# Decode + normalize + admit                                                  #
# --------------------------------------------------------------------------- #
def _decode_structures_raw(coarsen: float) -> list[dict[str, Any]]:
    """Decode each structure to raw (unnormalized) tube or surface geometry."""

    decoded: list[dict[str, Any]] = []
    for spec in STRUCTURE_SPECS:
        file_records: list[dict[str, Any]] = []
        total_facets = 0
        record: dict[str, Any] = {"spec": spec}

        if spec["render"] == "tube":
            sample_target = max(800, int(_CENTERLINE_SAMPLE_TARGET / max(1.0, coarsen)))
            points: list[Vec3] = []
            for scanref_relative in spec["files"]:
                path = source_file_path(scanref_relative)
                verts, facet_count = _parse_ascii_stl_vertices_strided(
                    path, sample_target
                )
                points.extend(verts)
                total_facets += facet_count
                file_records.append(
                    {
                        "scanref_relative_path": scanref_relative,
                        "source_facet_count": facet_count,
                        "sampled_vertex_count": len(verts),
                    }
                )
            centerline, radius = _duct_centerline(points)
            record["raw_centerline"] = centerline
            record["raw_radius"] = radius
        else:
            base_cell = spec.get("cell_size_mm")
            if base_cell is None:
                cell_size: float | None = (
                    None if coarsen <= 1.0 else _DEFAULT_VOXEL_CELL_SIZE * coarsen
                )
            else:
                cell_size = float(base_cell) * coarsen
            seen: set[tuple[int, int, int]] = set()
            triangles: list[list[Vec3]] = []
            for scanref_relative in spec["files"]:
                path = source_file_path(scanref_relative)
                tris, facet_count = _parse_ascii_stl_voxel_decimated(
                    path, cell_size, seen
                )
                triangles.extend(tris)
                total_facets += facet_count
                file_records.append(
                    {
                        "scanref_relative_path": scanref_relative,
                        "source_facet_count": facet_count,
                        "sampled_triangle_count": len(tris),
                    }
                )
            record["raw_triangles"] = triangles

        record["source_facet_count_total"] = total_facets
        record["file_records"] = file_records
        decoded.append(record)
    return decoded


def _global_normalization(decoded: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Shared center + uniform scale so all structures share one frame."""

    min_xyz = [float("inf")] * 3
    max_xyz = [float("-inf")] * 3

    def accumulate(point: Vec3) -> None:
        for axis in range(3):
            if point[axis] < min_xyz[axis]:
                min_xyz[axis] = point[axis]
            if point[axis] > max_xyz[axis]:
                max_xyz[axis] = point[axis]

    for structure in decoded:
        if structure["spec"]["render"] == "tube":
            for point in structure["raw_centerline"]:
                accumulate(point)
        else:
            for triangle in structure["raw_triangles"]:
                for vertex in triangle:
                    accumulate(vertex)
    center = [(min_xyz[axis] + max_xyz[axis]) / 2.0 for axis in range(3)]
    half_extent = max((max_xyz[axis] - min_xyz[axis]) / 2.0 for axis in range(3))
    if half_extent <= 0.0:
        raise ValueError("degenerate bounding box for full-labyrinth geometry")
    scale = 0.9 / half_extent
    return {
        "source_bounds_min_mm": [_round(v) for v in min_xyz],
        "source_bounds_max_mm": [_round(v) for v in max_xyz],
        "source_center_mm": [_round(v) for v in center],
        "source_max_half_extent_mm": _round(half_extent),
        "scale": _round(scale),
        "mirror_x_to_right_normalized": True,
    }


def _normalize_point(point: Vec3, center: Sequence[float], scale: float) -> list[float]:
    # Mirror X about the specimen center (left specimen -> right-normalized view),
    # then center and uniformly scale into the shared unit-ish frame.
    return [
        _round(-(point[0] - center[0]) * scale),
        _round((point[1] - center[1]) * scale),
        _round((point[2] - center[2]) * scale),
    ]


def _build_full_labyrinth_scanref_geometry_unchecked(
    coarsen: float = 1.0,
) -> dict[str, Any]:
    """UNCHECKED. Decode, normalize, and admit -- WITHOUT the s=0-is-ampulla
    contract. Deliberately uncached, and deliberately private.

    The only legitimate callers are ``build_full_labyrinth_scanref_geometry``,
    which adds the contract, and the two mutation tests that must hold an
    INVERTED packet in their hands to prove the contract has teeth (one
    enumerates the per-duct failures and feeds them to the validator; the other
    scores Hashimoto Table 2 against prefix-PCA geometry to document an honest
    negative). Neither can settle for merely observing a refusal.

    Production code must never call this. It is the bypass that
    ``build_full_labyrinth_scanref_geometry`` exists to close, and a test pins
    that no module under ``src/`` names it but this one -- without that test the
    seam would just be a quieter version of the hole being closed.

    Admission flags are COMPUTED from the decoded geometry, not hardcoded:
    ``full_labyrinth_admission_passed`` is True iff every required anatomical
    role is backed by at least one structure carrying real geometry (a tube with
    >= 2 centerline nodes or a surface with >= 1 triangle). ``coarsen`` (>= 1.0)
    thins the build for faster/cheaper runs without changing the decision.
    """

    if not source_library_available():
        raise FileNotFoundError(
            f"David ScanRef source tree not found under {SOURCE_LIBRARY_ROOT}"
        )

    decoded = _decode_structures_raw(coarsen)
    normalization = _global_normalization(decoded)
    center = normalization["source_center_mm"]
    scale = normalization["scale"]

    structure_records: list[dict[str, Any]] = []
    for structure in decoded:
        spec = structure["spec"]
        common = {
            "key": spec["key"],
            "render": spec["render"],
            "display_name": spec["display_name"],
            "paper_abbrev": spec["paper_abbrev"],
            "group": spec["group"],
            "required_role": spec["required_role"],
            "color": spec["color"],
            "opacity": spec["opacity"],
            "source_files": list(spec["files"]),
            "source_facet_count_total": structure["source_facet_count_total"],
            "file_records": structure["file_records"],
        }
        if spec["render"] == "tube":
            centerline = [
                _normalize_point(p, center, scale)
                for p in structure["raw_centerline"]
            ]
            radius = _round(structure["raw_radius"] * scale)
            common.update(
                {
                    "centerline": centerline,
                    "centerline_point_count": len(centerline),
                    "tube_radius": radius,
                    "has_real_geometry": len(centerline) >= 2 and radius > 0.0,
                }
            )
        else:
            raw_triangles = structure["raw_triangles"]
            max_triangles = spec.get("max_triangles")
            if max_triangles is not None and len(raw_triangles) > max_triangles:
                cap_stride = (len(raw_triangles) + max_triangles - 1) // max_triangles
                raw_triangles = raw_triangles[::cap_stride]
            positions: list[float] = []
            for triangle in raw_triangles:
                for vertex in triangle:
                    positions.extend(_normalize_point(vertex, center, scale))
            common.update(
                {
                    "positions": positions,
                    "render_triangle_count": len(raw_triangles),
                    "has_real_geometry": len(raw_triangles) > 0,
                }
            )
        structure_records.append(common)

    roles_present = {
        record["required_role"]
        for record in structure_records
        if record["required_role"] is not None and record["has_real_geometry"]
    }
    required_present = sorted(
        role for role in REQUIRED_ADMISSION_ROLES if role in roles_present
    )
    all_real = all(record["has_real_geometry"] for record in structure_records)
    admission_passed = (
        set(required_present) == set(REQUIRED_ADMISSION_ROLES) and all_real
    )

    admission = {
        "required_role_count": len(REQUIRED_ADMISSION_ROLES),
        "required_roles": list(REQUIRED_ADMISSION_ROLES),
        "required_roles_present": required_present,
        "required_roles_present_count": len(required_present),
        "structure_count": len(structure_records),
        "tube_structure_count": sum(
            1 for r in structure_records if r["render"] == "tube"
        ),
        "surface_structure_count": sum(
            1 for r in structure_records if r["render"] == "surface"
        ),
        "structures_with_real_geometry_count": sum(
            1 for r in structure_records if r["has_real_geometry"]
        ),
        "all_structures_have_real_geometry": all_real,
        "full_labyrinth_admission_passed": admission_passed,
        "single_labyrinth_model_valid": admission_passed,
        "complete_inner_ear_model_present": admission_passed,
    }

    return {
        "viewer_id": FULL_LABYRINTH_SCANREF_VIEWER_V1_ID,
        "status": FULL_LABYRINTH_SCANREF_VIEWER_V1_STATUS,
        "source_key": SOURCE_KEY,
        "specimen": "Homo sapiens (David 2016 EarBank/Ariadne ScanRef)",
        "target_side_frame": TARGET_SIDE_FRAME,
        "single_source_full_labyrinth": True,
        "cross_source_frame_alignment_required": False,
        "coarsen": coarsen,
        "normalization": normalization,
        "total_render_triangle_count": sum(
            r.get("render_triangle_count", 0) for r in structure_records
        ),
        "total_centerline_node_count": sum(
            r.get("centerline_point_count", 0) for r in structure_records
        ),
        "total_source_facet_count": sum(
            r["source_facet_count_total"] for r in structure_records
        ),
        "structures": structure_records,
        "admission": admission,
        "full_labyrinth_admission_passed": admission_passed,
        "guardrails": dict(EXPECTED_GUARDRAILS),
    }


@lru_cache(maxsize=4)
def build_full_labyrinth_scanref_geometry(coarsen: float = 1.0) -> dict[str, Any]:
    """The only supported way to obtain David geometry. Refuses to hand out a
    packet whose s=0 is not the ampulla.

    Commit 249c37e8 put the contract into
    ``validate_full_labyrinth_scanref_geometry`` and
    ``write_full_labyrinth_scanref_viewer``. Measured afterwards: five production
    call sites -- ``multi_source_overlay_assessment_v1`` at four, and
    ``bppv_simulator_anatomy_viewer_v1`` at one -- took their geometry straight
    from the builder and met neither. A gate a caller can miss by not knowing it
    exists is not a gate, so it moved HERE, where the geometry is made. There is
    no supported way to obtain a packet and skip it.

    Raises ValueError, rather than returning a packet with a failed flag, for the
    reason the placement chain gives at ``_checked_full_labyrinth_geometry``: the
    measured lesson of this defect is that consumers do not read flags. The
    message keeps the substring ``s=0-is-the-ampulla contract``, which the
    placement suite matches on.

    ``lru_cache`` stays on the PUBLIC entry point, not the private one. Measured:
    lru_cache does not cache exceptions (a rejected build leaves currsize=0), so
    a refusal cannot poison the cache; the private stays uncached, so this repo
    still has exactly TWO stacked caches rather than three -- and the second one,
    ``_default_static_packet``, has already voided four measurements on its own
    (see the note there). ``.cache_clear()`` also stays on this name, so no
    existing call site churns.
    """

    packet = _build_full_labyrinth_scanref_geometry_unchecked(coarsen)
    failures = _s0_is_ampulla_failures(packet, _MIN_ORIENTATION_MARGIN)
    if failures:
        raise ValueError(
            "centerline_orientation: the David geometry violates the "
            "s=0-is-the-ampulla contract, so every ampullofugal/ampullopetal "
            "claim read off it would be inverted while still reporting the old "
            "direction: " + "; ".join(failures)
        )
    return packet


# --------------------------------------------------------------------------- #
# Centerline orientation contract: s=0 is the AMPULLA end                     #
#                                                                             #
# Every ampullofugal/ampullopetal claim downstream of this packet reads its    #
# direction off the centerline's own s-labelling, so a reversed centerline     #
# reverses the verdict AND the report of the verdict at once: the packet goes  #
# on saying "ampullofugal" while the debris now runs the other way. Reversing  #
# the posterior centerline alone makes the right Dix-Hallpike ampullopetal --  #
# the exact clinical inversion this chain exists to cure -- and no eigen-      #
# relation, orthonormality check or folded plane angle can see it: negating a  #
# PCA eigenvector is mathematically free (A(-v) = lambda(-v)) and reverses all #
# three centerlines while leaving every one of those quantities bit-identical. #
#                                                                             #
# So the check must be anchored OUTSIDE the centerline's own frame. It is.     #
# The witnesses are decoded from STL files DISJOINT from the duct's own file:  #
# the posterior duct reads only ls_Hsapiens_Sp.stl, posterior_ampulla only     #
# ls_Hsapiens_Ap.stl, the cupula its own four Post_Cup_*.stl, the crus         #
# CCa/CCp.stl -- and _duct_centerline is handed nothing but its own duct's     #
# point cloud, so it structurally cannot read a label. The only coupling is    #
# _global_normalization, which applies one shared center, one uniform scale    #
# and one mirror to every structure alike; a RATIO of two distances measured   #
# in that frame is exactly invariant to all three. The comparison is therefore #
# frame-valid without being circular.                                          #
# --------------------------------------------------------------------------- #

# Baseline margins, measured at every coarsen the consumers use (1.0 / 2.5 /
# 3.0): 5.37-6.26x (ampulla), 5.49-5.64x (cupula), 3.45-5.46x (crus); the worst
# case over all three coarsens is 3.452x. A reversal scores 0.182x. Gate at
# 2.0x: far enough above 1.0 that a near-miss cannot pass by ordering alone,
# far enough below 3.45x to leave real headroom for specimen variation.
_MIN_ORIENTATION_MARGIN: Final[float] = 2.0

# duct -> (ampulla marker, cupula marker). The cupula physically sits IN the
# ampulla, so it is a second, independently segmented witness to the same end.
_DUCT_END_MARKERS: Final[tuple[tuple[str, str, str], ...]] = (
    ("posterior_semicircular_duct", "posterior_ampulla", "posterior_cupula"),
    ("lateral_semicircular_duct", "lateral_ampulla", "lateral_cupula"),
    ("anterior_semicircular_duct", "anterior_ampulla", "anterior_cupula"),
)

_CRUS_MARKER: Final[str] = "common_crus"


def _structure_centroid(record: dict[str, Any]) -> tuple[float, float, float]:
    if record["render"] == "tube":
        pts = record["centerline"]
        n = len(pts)
        return tuple(sum(p[i] for p in pts) / n for i in range(3))
    pos = record["positions"]
    n = len(pos) // 3
    return tuple(sum(pos[i::3]) / n for i in range(3))


def _s0_is_ampulla_failures(
    packet: dict[str, Any], min_margin: float = _MIN_ORIENTATION_MARGIN
) -> list[str]:
    """Report every way the centerlines fail to run ampulla (s=0) -> crus (s=-1).

    Returns a list of human-readable failures; empty means the contract holds.
    Shared by ``validate_full_labyrinth_scanref_geometry``, the contract test and
    its mutation guard, so that the mutation test proves THIS predicate has
    teeth, not a weaker restatement of it.

    Fails CLOSED: if a witness mesh or a centerline is missing or unusable, the
    contract is unverifiable, and unverifiable is reported as a failure rather
    than passed over. A check that silently no-ops when the labels are absent is
    a false green, and this repo has shipped several of those.
    """

    by_key = {
        s.get("key"): s for s in packet.get("structures", []) if isinstance(s, dict)
    }
    failures: list[str] = []

    def centroid_of(key: str) -> tuple[float, float, float] | None:
        record = by_key.get(key)
        if record is None:
            return None
        try:
            if record["render"] == "tube":
                if len(record["centerline"]) < 1:
                    return None
            elif len(record["positions"]) < 3:
                return None
            return _structure_centroid(record)
        except (KeyError, TypeError, IndexError, ZeroDivisionError):
            return None

    crus = centroid_of(_CRUS_MARKER)
    if crus is None:
        failures.append(
            f"{_CRUS_MARKER}: missing or unusable; the s=0-is-ampulla contract "
            "cannot be verified against the crus end (failing closed)"
        )

    for duct_key, ampulla_key, cupula_key in _DUCT_END_MARKERS:
        duct = by_key.get(duct_key)
        centerline = duct.get("centerline") if isinstance(duct, dict) else None
        if not isinstance(centerline, list) or len(centerline) < 2:
            failures.append(
                f"{duct_key}: missing or unusable centerline; the "
                "s=0-is-ampulla contract cannot be verified (failing closed)"
            )
            continue
        head, tail = centerline[0], centerline[-1]

        # s=0 must be nearer the ampulla end than s=-1 is, by a real margin.
        for marker_key in (ampulla_key, cupula_key):
            marker = centroid_of(marker_key)
            if marker is None:
                failures.append(
                    f"{duct_key}: witness {marker_key} is missing or unusable; "
                    "the s=0-is-ampulla contract cannot be verified against it "
                    "(failing closed)"
                )
                continue
            d_head, d_tail = dist(head, marker), dist(tail, marker)
            if d_head <= 0.0 or d_tail < d_head * min_margin:
                failures.append(
                    f"{duct_key}: centerline[0] is not decisively nearer "
                    f"{marker_key} than centerline[-1] is "
                    f"(d0={d_head:.4f}, d1={d_tail:.4f}, "
                    f"margin={d_tail / d_head if d_head else float('inf'):.3f}x "
                    f"< {min_margin}x)"
                )

        # ...and the far end must be the crus end, by the same standard.
        if crus is None:
            continue
        d_head_crus, d_tail_crus = dist(head, crus), dist(tail, crus)
        if d_tail_crus <= 0.0 or d_head_crus < d_tail_crus * min_margin:
            failures.append(
                f"{duct_key}: centerline[-1] is not decisively nearer common_crus "
                f"than centerline[0] is (d0={d_head_crus:.4f}, d1={d_tail_crus:.4f}, "
                f"margin={d_head_crus / d_tail_crus if d_tail_crus else float('inf'):.3f}x "
                f"< {min_margin}x)"
            )

    return failures


def validate_full_labyrinth_scanref_geometry(packet: dict[str, Any]) -> list[str]:
    """Return validation errors. Admission must be a COMPUTED, real True."""

    errors: list[str] = []
    if packet.get("status") != FULL_LABYRINTH_SCANREF_VIEWER_V1_STATUS:
        errors.append("status: unexpected")
    if packet.get("source_key") != SOURCE_KEY:
        errors.append("source_key: unexpected")
    if packet.get("target_side_frame") != TARGET_SIDE_FRAME:
        errors.append("target_side_frame: unexpected")
    if packet.get("single_source_full_labyrinth") is not True:
        errors.append("single_source_full_labyrinth: expected true")
    if packet.get("cross_source_frame_alignment_required") is not False:
        errors.append("cross_source_frame_alignment_required: expected false")

    structures = packet.get("structures")
    if not isinstance(structures, list) or len(structures) != len(STRUCTURE_SPECS):
        errors.append("structures: unexpected count")
        structures = []
    if [r.get("key") for r in structures] != [s["key"] for s in STRUCTURE_SPECS]:
        errors.append("structures: key/order mismatch")
    for record in structures:
        key = record.get("key")
        if record.get("has_real_geometry") is not True:
            errors.append(f"{key}: has_real_geometry expected true")
        if record.get("render") == "tube":
            centerline = record.get("centerline")
            if not isinstance(centerline, list) or len(centerline) < 2:
                errors.append(f"{key}: tube needs >= 2 centerline nodes")
            elif any(not isinstance(p, list) or len(p) != 3 for p in centerline):
                errors.append(f"{key}: centerline nodes must be xyz triples")
            if not isinstance(record.get("tube_radius"), (int, float)) or (
                record.get("tube_radius", 0) <= 0
            ):
                errors.append(f"{key}: tube_radius must be > 0")
        else:
            count = record.get("render_triangle_count")
            positions = record.get("positions")
            if not isinstance(count, int) or count <= 0:
                errors.append(f"{key}: render_triangle_count must be > 0")
            elif not isinstance(positions, list) or len(positions) != count * 9:
                errors.append(f"{key}: positions length != triangles * 9")

    admission = packet.get("admission")
    if not isinstance(admission, dict):
        errors.append("admission: expected dict")
    else:
        if admission.get("required_roles_present_count") != len(
            REQUIRED_ADMISSION_ROLES
        ):
            errors.append("admission.required_roles_present_count")
        if set(admission.get("required_roles_present", [])) != set(
            REQUIRED_ADMISSION_ROLES
        ):
            errors.append("admission.required_roles_present")
        for flag in (
            "all_structures_have_real_geometry",
            "full_labyrinth_admission_passed",
            "single_labyrinth_model_valid",
            "complete_inner_ear_model_present",
        ):
            if admission.get(flag) is not True:
                errors.append(f"admission.{flag}: expected true")

    if packet.get("full_labyrinth_admission_passed") is not True:
        errors.append("full_labyrinth_admission_passed: expected true")
    if packet.get("guardrails") != EXPECTED_GUARDRAILS:
        errors.append("guardrails: unexpected")

    # The orientation contract. Everything above this line stays true under a
    # reversed centerline -- the packet would validate, render, and ship while
    # driving the right Dix-Hallpike ampullopetally. Refuse to build inverted.
    errors.extend(
        f"centerline_orientation: {failure}"
        for failure in _s0_is_ampulla_failures(packet, _MIN_ORIENTATION_MARGIN)
    )
    return errors


# --------------------------------------------------------------------------- #
# Artifact writers                                                            #
# --------------------------------------------------------------------------- #
def _json_manifest_packet(packet: dict[str, Any]) -> dict[str, Any]:
    """Compact manifest for the committed JSON: drop the bulky per-structure
    geometry (vertex ``positions`` / ``centerline``), which lives in the
    self-contained HTML, and keep the admission decision and provenance."""

    drop = {"positions", "centerline"}
    manifest = {k: v for k, v in packet.items() if k != "structures"}
    manifest["structures"] = [
        {k: v for k, v in record.items() if k not in drop}
        for record in packet["structures"]
    ]
    return manifest


def render_full_labyrinth_scanref_viewer_html(packet: dict[str, Any]) -> str:
    """Render a self-contained three.js review viewer for the packet."""

    structures_payload = []
    for record in packet["structures"]:
        entry = {
            "key": record["key"],
            "render": record["render"],
            "display_name": record["display_name"],
            "color": record["color"],
            "opacity": record["opacity"],
        }
        if record["render"] == "tube":
            entry["centerline"] = record["centerline"]
            entry["tube_radius"] = record["tube_radius"]
        else:
            entry["positions"] = record["positions"]
        structures_payload.append(entry)
    data_json = json.dumps(structures_payload, separators=(",", ":"))

    admission = packet["admission"]
    legend_rows = "".join(
        "<label class='row'>"
        f"<input type='checkbox' checked data-key='{escape(rec['key'])}'>"
        f"<span class='swatch' style='background:{escape(rec['color'])}'></span>"
        f"<span class='name'>{escape(rec['display_name'])}</span>"
        f"<span class='abbr'>{escape(rec['paper_abbrev'])}</span>"
        f"<span class='mode'>{escape(rec['render'])}</span>"
        "</label>"
        for rec in packet["structures"]
    )
    subtitle = (
        f"Single specimen: {escape(packet['specimen'])} &middot; "
        f"{admission['tube_structure_count']} duct tubes + "
        f"{admission['surface_structure_count']} surfaces &middot; "
        f"admission {'PASS' if admission['full_labyrinth_admission_passed'] else 'FAIL'} "
        f"({admission['required_roles_present_count']}/"
        f"{admission['required_role_count']} required roles)"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Full labyrinth ScanRef review viewer</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; font-family: system-ui, sans-serif; background: #0c1118; color: #e7edf5; }}
  #app {{ position: fixed; inset: 0; }}
  header {{ position: absolute; top: 0; left: 0; right: 0; padding: 10px 16px;
    background: linear-gradient(#0c1118ee, #0c111800); z-index: 2; pointer-events: none; }}
  header h1 {{ margin: 0; font-size: 15px; font-weight: 650; max-width: calc(100% - 200px); }}
  header p {{ margin: 3px 0 0; font-size: 12px; color: #9fb0c4; }}
  #legend {{ background: #131c28dd; border: 1px solid #243245; border-radius: 8px;
    padding: 8px; max-height: 64vh; overflow: auto; font-size: 12px; margin-top: 6px; }}
  nav.topnav {{ position: absolute; top: 10px; right: 12px; z-index: 3; display: flex; gap: 8px; }}
  nav.topnav a, nav.topnav button {{ background: #16202ecc; color: #cfe0f2; border: 1px solid #2a3a4d;
    border-radius: 6px; padding: 5px 10px; font-size: 12px; text-decoration: none; cursor: pointer; }}
  nav.topnav a:hover, nav.topnav button:hover {{ border-color: #4a6a8d; }}
  details.legal {{ margin: 4px 0 0; max-width: 760px; }}
  details.legal > summary {{ cursor: pointer; color: #d9b27a; font-size: 11px; list-style: none; }}
  details.legal > summary::-webkit-details-marker {{ display: none; }}
  details.legal > summary::before {{ content: "\\2139 "; }}
  details.legal p {{ margin: 5px 0 0; font-size: 11px; color: #d9b27a; line-height: 1.45; }}
  #legendbox {{ position: absolute; top: 94px; left: 16px; z-index: 2; max-width: 250px; opacity: 0.9; }}
  #legendbox > summary {{ cursor: pointer; list-style: none; background: #16202ecc; color: #cfe0f2;
    border: 1px solid #2a3a4d; border-radius: 6px; padding: 5px 10px; font-size: 12px; display: inline-block; }}
  #legendbox > summary::-webkit-details-marker {{ display: none; }}
  .row {{ display: flex; align-items: center; gap: 7px; padding: 3px 4px; cursor: pointer; white-space: nowrap; }}
  .row:hover {{ background: #1c2737; border-radius: 5px; }}
  .swatch {{ width: 12px; height: 12px; border-radius: 3px; flex: none; }}
  .name {{ flex: 1; }}
  .abbr {{ color: #8294aa; font-size: 11px; }}
  .mode {{ color: #5f7387; font-size: 10px; min-width: 44px; text-align: right; }}
  #hint {{ position: absolute; bottom: 12px; left: 16px; z-index: 2; font-size: 11px; color: #6d8197; }}
</style>
</head>
<body>
<div id="app"></div>
<nav class="topnav"><a href="index.html">&larr; Home</a><button id="resetView" title="Reset camera">&#x21bb; Reset view</button></nav>
<header>
  <h1>Inner-ear membranous + bony labyrinth &mdash; ScanRef review</h1>
  <p>{subtitle}</p>
  <details class="legal"><summary>disclaimer &amp; sources</summary>
  <p><strong>Educational / research use only &mdash; not a medical device, not for diagnosis or treatment.</strong> Geometry derived (decimated, normalized, mirrored, re-rendered as centerline tubes) from David et&nbsp;al. 2016 (Sci.&nbsp;Rep. 6:32772, CC&nbsp;BY&nbsp;4.0); cross-validated to normative ranges (Bradshaw et&nbsp;al. 2010). See NOTICE / LICENSE-DATA.</p></details>
</header>
<details id="legendbox" open><summary>Structures</summary><div id="legend">{legend_rows}</div></details>
<div id="hint">drag to orbit &middot; scroll to zoom &middot; toggle structures in the legend</div>
<script type="importmap">
{{ "imports": {{ "three": "{THREE_JS_MODULE_URL}",
   "three/addons/controls/OrbitControls.js": "{THREE_JS_CONTROLS_URL}" }} }}
</script>
<script type="module">
import * as THREE from "three";
import {{ OrbitControls }} from "three/addons/controls/OrbitControls.js";

const STRUCTURES = {data_json};

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0c1118);
const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.01, 100);
camera.position.set(2.5, 1.6, 2.9);
const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setPixelRatio(window.devicePixelRatio);
renderer.setSize(window.innerWidth, window.innerHeight);
document.getElementById("app").appendChild(renderer.domElement);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
const camHome = camera.position.clone();
document.getElementById("resetView").addEventListener("click", () => {{ camera.position.copy(camHome); controls.target.set(0,0,0); controls.update(); }});
addEventListener("error", (e) => {{ console.error("[viewer] uncaught error:", e.message || e.error || e); }});

scene.add(new THREE.AmbientLight(0xffffff, 0.62));
const key = new THREE.DirectionalLight(0xffffff, 0.9); key.position.set(2, 3, 2); scene.add(key);
const fill = new THREE.DirectionalLight(0x88aaff, 0.4); fill.position.set(-2, -1, -2); scene.add(fill);

const meshesByKey = {{}};
for (const s of STRUCTURES) {{
  let geom;
  if (s.render === "tube") {{
    const pts = s.centerline.map((p) => new THREE.Vector3(p[0], p[1], p[2]));
    const curve = new THREE.CatmullRomCurve3(pts, false, "catmullrom", 0.5);
    geom = new THREE.TubeGeometry(curve, Math.max(16, pts.length * 4), s.tube_radius, 16, false);
  }} else {{
    geom = new THREE.BufferGeometry();
    geom.setAttribute("position", new THREE.Float32BufferAttribute(s.positions, 3));
    geom.computeVertexNormals();
  }}
  const mat = new THREE.MeshStandardMaterial({{
    color: new THREE.Color(s.color), transparent: s.opacity < 1.0, opacity: s.opacity,
    roughness: 0.5, metalness: 0.05, side: THREE.DoubleSide, depthWrite: s.opacity > 0.5 }});
  const mesh = new THREE.Mesh(geom, mat);
  meshesByKey[s.key] = mesh;
  scene.add(mesh);
}}

document.querySelectorAll("#legend input").forEach((cb) => {{
  cb.addEventListener("change", () => {{ meshesByKey[cb.dataset.key].visible = cb.checked; }});
}});

addEventListener("resize", () => {{
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}});

(function animate() {{ requestAnimationFrame(animate); controls.update(); renderer.render(scene, camera); }})();
</script>
</body>
</html>
"""


def write_full_labyrinth_scanref_viewer(
    json_path: Path | str = DEFAULT_JSON_PATH,
    html_path: Path | str = DEFAULT_HTML_PATH,
    coarsen: float = 1.0,
) -> dict[str, Path]:
    """Build and write the JSON manifest + the HTML review viewer."""

    packet = build_full_labyrinth_scanref_geometry(coarsen)
    errors = validate_full_labyrinth_scanref_geometry(packet)
    if errors:
        raise ValueError("; ".join(errors))

    json_out = Path(json_path)
    json_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(
        json.dumps(_json_manifest_packet(packet), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    html_out = Path(html_path)
    html_out.parent.mkdir(parents=True, exist_ok=True)
    html_out.write_text(
        render_full_labyrinth_scanref_viewer_html(packet), encoding="utf-8"
    )
    return {"json": json_out, "html": html_out}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json-path", type=Path, default=DEFAULT_JSON_PATH)
    parser.add_argument("--html-path", type=Path, default=DEFAULT_HTML_PATH)
    parser.add_argument("--coarsen", type=float, default=1.0)
    args = parser.parse_args(argv)
    outputs = write_full_labyrinth_scanref_viewer(
        args.json_path, args.html_path, args.coarsen
    )
    print(json.dumps({k: str(v) for k, v in outputs.items()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
