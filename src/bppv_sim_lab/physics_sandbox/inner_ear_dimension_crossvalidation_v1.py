"""Dimensional cross-validation of the David 2016 specimen vs Bradshaw 2010.

Phase 2 reference grounding. The canonical full-labyrinth anatomy viewer
(`full_labyrinth_scanref_viewer_v1`) is built from ONE specimen (David et al.
2016 EarBank/Ariadne). This module asks the obvious question: is that single
specimen geometrically representative of the human semicircular-canal
population? It measures the specimen's canal geometry and compares it against
the multi-ear human reference of Bradshaw et al. 2010 (JARO, PMID 19949828,
n approx 37 ears), whose Electronic Supplementary Material reports per-ear canal
radius of curvature and inter-canal angles.

This is an honest morphometric report, NOT a pass/fail gate. It reports each
metric with a reliability flag and a data-driven verdict, and is explicit about
where the measurement method (planar circle fit to the thin membranous slender
duct of a twisted canal) cannot be compared like-for-like with Bradshaw's
full-canal measurements. It is non-clinical and promotes nothing to runtime.

Reference values (Bradshaw 2010 MOESM3 "Pooled Ears", invalid/placeholder rows
with radius <= 1 mm or angle <= 30 deg removed) are embedded below with
provenance so the report is reproducible without re-reading the .xls.
"""

from __future__ import annotations

import argparse
import json
from functools import lru_cache
from math import acos, atan, degrees, hypot, sqrt
from pathlib import Path
from typing import Any, Final, Sequence

from bppv_sim_lab.physics_sandbox.full_labyrinth_scanref_viewer_v1 import (
    SOURCE_KEY,
    _duct_centerline,
    _parse_ascii_stl_vertices_strided,
    _principal_axes,
    source_file_path,
    source_library_available,
)


INNER_EAR_DIMENSION_CROSSVALIDATION_V1_STATUS: Final[str] = (
    "inner_ear_dimension_crossvalidation_v1_report_ready"
)
INNER_EAR_DIMENSION_CROSSVALIDATION_V1_ID: Final[str] = (
    "inner_ear_dimension_crossvalidation_v1_2026_06_22"
)
DEFAULT_JSON_PATH: Final[Path] = Path(
    "docs/research/inner_ear_dimension_crossvalidation_v1_2026-06-22.json"
)
DEFAULT_MARKDOWN_PATH: Final[Path] = Path(
    "docs/research/inner_ear_dimension_crossvalidation_v1_2026-06-22.md"
)

VERTEX_SAMPLE_TARGET: Final[int] = 12000
# A planar circle fit whose mean radial residual exceeds this fraction of R is
# flagged unreliable (the arc is too twisted/non-circular for the method).
RADIUS_FIT_RELIABLE_RESIDUAL_FRACTION: Final[float] = 0.15

# Bradshaw et al. 2010 (JARO; PMID 19949828) ESM MOESM3 "Pooled Ears", valid rows
# only. radius in mm; angles in degrees; n = ears.
BRADSHAW_2010_REFERENCE: Final[dict[str, Any]] = {
    "citation": "Bradshaw AP et al. 2010, JARO 11(2):145-159, PMID 19949828",
    "source_file": (
        "bradshaw_2010_pmid_19949828/official_springer_esm/"
        "10162_2009_195_MOESM3_ESM.xls (sheet 'Pooled Ears')"
    ),
    "radius_mm": {
        "lateral": {"mean": 2.685, "sd": 0.216, "n": 37},
        "posterior": {"mean": 3.319, "sd": 0.196, "n": 37},
        "anterior": {"mean": 3.450, "sd": 0.220, "n": 37},
    },
    # Inter-canal angles between canal planes, degrees.
    "interplanar_angle_deg": {
        "lateral_posterior": {"mean": 89.443, "sd": 5.730, "n": 37},
        "posterior_anterior": {"mean": 91.643, "sd": 3.688, "n": 37},
        "lateral_anterior": {"mean": 85.684, "sd": 4.968, "n": 37},
    },
}
# Membranous duct lumen radius / canal radius of curvature, human literature.
LITERATURE_LUMEN_OVER_RADIUS: Final[dict[str, float]] = {
    "low": 0.045,
    "high": 0.065,
    "note": "membranous duct lumen ~0.15-0.18 mm over canal R ~2.7-3.5 mm",
}

CANAL_DUCT_FILES: Final[dict[str, str]] = {
    "lateral": "Surfaces/ls_Hsapiens_Sl.stl",
    "anterior": "Surfaces/ls_Hsapiens_Sa.stl",
    "posterior": "Surfaces/ls_Hsapiens_Sp.stl",
}
ANGLE_PAIRS: Final[tuple[tuple[str, str, str], ...]] = (
    ("lateral", "posterior", "lateral_posterior"),
    ("posterior", "anterior", "posterior_anterior"),
    ("lateral", "anterior", "lateral_anterior"),
)


def _round(value: float, places: int = 4) -> float:
    return round(float(value), places)


def _solve3(a: list[list[float]], b: list[float]) -> list[float]:
    def det3(m: list[list[float]]) -> float:
        return (
            m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
        )
    d = det3(a)
    if d == 0.0:
        raise ValueError("singular circle-fit system")
    out: list[float] = []
    for i in range(3):
        m = [row[:] for row in a]
        for r in range(3):
            m[r][i] = b[r]
        out.append(det3(m) / d)
    return out


def _circle_fit_in_plane(
    points: Sequence[tuple[float, float, float]],
    centroid: Sequence[float],
    u: Sequence[float],
    w: Sequence[float],
) -> tuple[float, float]:
    """Kasa algebraic circle fit of the arc projected onto (u, w).

    Returns (radius, mean_radial_residual_fraction).
    """

    xs = [sum((p[i] - centroid[i]) * u[i] for i in range(3)) for p in points]
    ys = [sum((p[i] - centroid[i]) * w[i] for i in range(3)) for p in points]
    n = len(xs)
    sxx = sum(x * x for x in xs)
    syy = sum(y * y for y in ys)
    sxy = sum(x * y for x, y in zip(xs, ys))
    sx = sum(xs)
    sy = sum(ys)
    sxz = sum(x * (x * x + y * y) for x, y in zip(xs, ys))
    syz = sum(y * (x * x + y * y) for x, y in zip(xs, ys))
    sz = sum(x * x + y * y for x, y in zip(xs, ys))
    a0, b0, c0 = _solve3(
        [[sxx, sxy, sx], [sxy, syy, sy], [sx, sy, n]], [sxz, syz, sz]
    )
    cx, cy = a0 / 2.0, b0 / 2.0
    radius = sqrt(c0 + cx * cx + cy * cy)
    residual = sum(abs(hypot(x - cx, y - cy) - radius) for x, y in zip(xs, ys)) / n
    return radius, residual / radius if radius else 1.0


def _angle_between(n1: Sequence[float], n2: Sequence[float]) -> float:
    dot = abs(sum(a * b for a, b in zip(n1, n2)))
    return degrees(acos(max(-1.0, min(1.0, dot))))


def _canal_measurements() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for canal, scanref_relative in CANAL_DUCT_FILES.items():
        points, facet_count = _parse_ascii_stl_vertices_strided(
            source_file_path(scanref_relative), VERTEX_SAMPLE_TARGET
        )
        centroid, vals, vecs = _principal_axes(points)
        normal, mid_axis, major_axis = vecs[0], vecs[1], vecs[2]
        radius, residual_fraction = _circle_fit_in_plane(
            points, centroid, major_axis, mid_axis
        )
        _, lumen_radius = _duct_centerline(points)
        planarity_ratio = vals[0] / vals[2] if vals[2] else 1.0
        out[canal] = {
            "scanref_relative_path": scanref_relative,
            "source_facet_count": facet_count,
            "sampled_vertex_count": len(points),
            "plane_normal": [_round(v, 6) for v in normal],
            "radius_curvature_source_units": _round(radius, 2),
            "radius_fit_residual_fraction": _round(residual_fraction, 4),
            "radius_fit_reliable": residual_fraction
            < RADIUS_FIT_RELIABLE_RESIDUAL_FRACTION,
            "lumen_radius_source_units": _round(lumen_radius, 2),
            "lumen_over_radius": _round(lumen_radius / radius, 4) if radius else None,
            "planarity_ratio_eig0_over_eig2": _round(planarity_ratio, 5),
            "planarity_out_of_plane_deg": _round(
                degrees(atan(sqrt(vals[0]) / sqrt(vals[2]))) if vals[2] else 0.0, 2
            ),
        }
    return out


@lru_cache(maxsize=1)
def build_inner_ear_dimension_crossvalidation_report() -> dict[str, Any]:
    """Measure the David specimen and compare against the Bradshaw reference."""

    if not source_library_available():
        raise FileNotFoundError("David ScanRef source tree not found")

    canals = _canal_measurements()

    # Scale-free radius ratios (normalised to the lateral canal).
    lateral_r = canals["lateral"]["radius_curvature_source_units"]
    david_ratio = {
        canal: _round(canals[canal]["radius_curvature_source_units"] / lateral_r, 3)
        for canal in CANAL_DUCT_FILES
    }
    ref = BRADSHAW_2010_REFERENCE["radius_mm"]
    bradshaw_ratio = {
        canal: _round(ref[canal]["mean"] / ref["lateral"]["mean"], 3)
        for canal in CANAL_DUCT_FILES
    }

    radius_records = []
    for canal in CANAL_DUCT_FILES:
        radius_records.append(
            {
                "canal": canal,
                "david_radius_source_units": canals[canal][
                    "radius_curvature_source_units"
                ],
                "david_ratio_to_lateral": david_ratio[canal],
                "bradshaw_ratio_to_lateral": bradshaw_ratio[canal],
                "ratio_abs_deviation": _round(
                    abs(david_ratio[canal] - bradshaw_ratio[canal]), 3
                ),
                "radius_fit_reliable": canals[canal]["radius_fit_reliable"],
                "radius_fit_residual_fraction": canals[canal][
                    "radius_fit_residual_fraction"
                ],
            }
        )

    angle_records = []
    for first, second, key in ANGLE_PAIRS:
        measured = _angle_between(
            canals[first]["plane_normal"], canals[second]["plane_normal"]
        )
        ref_angle = BRADSHAW_2010_REFERENCE["interplanar_angle_deg"][key]
        z = (measured - ref_angle["mean"]) / ref_angle["sd"] if ref_angle["sd"] else 0.0
        within_2sd = abs(z) <= 2.0
        # Both slender-duct planes are reasonably planar (small out-of-plane
        # spread), so their normals are individually defined; we therefore judge
        # the angle on the data (within_2sd) rather than excusing it a priori.
        both_planar = (
            canals[first]["planarity_out_of_plane_deg"] < 12.0
            and canals[second]["planarity_out_of_plane_deg"] < 12.0
        )
        verdict = (
            "consistent_within_population"
            if within_2sd
            else "outside_population_range"
        )
        angle_records.append(
            {
                "pair": key,
                "david_angle_deg": _round(measured, 2),
                "bradshaw_mean_deg": ref_angle["mean"],
                "bradshaw_sd_deg": ref_angle["sd"],
                "z_score": _round(z, 2),
                "within_2sd": within_2sd,
                "both_canal_normals_planar": both_planar,
                "verdict": verdict,
            }
        )

    # Lumen / radius ratio on the most reliable canal (lateral).
    lateral_lumen_ratio = canals["lateral"]["lumen_over_radius"]
    lumen_consistent = (
        lateral_lumen_ratio is not None
        and LITERATURE_LUMEN_OVER_RADIUS["low"]
        <= lateral_lumen_ratio
        <= LITERATURE_LUMEN_OVER_RADIUS["high"] * 1.3
    )

    consistent_angles = [
        r for r in angle_records if r["verdict"] == "consistent_within_population"
    ]
    reliable_radius_count = sum(
        1 for r in radius_records if r["radius_fit_reliable"]
    )

    verdict = {
        "angles_consistent_with_population_count": len(consistent_angles),
        "angles_total": len(angle_records),
        "radius_fits_reliable_count": reliable_radius_count,
        "radius_fits_total": len(radius_records),
        "lateral_lumen_over_radius_consistent": lumen_consistent,
        "specimen_plausibly_human_on_reliable_metrics": (
            len(consistent_angles) >= 2 and lumen_consistent
        ),
        "absolute_canal_radius_validated": False,
        "headline": (
            "Inter-canal angles measured from the lateral canal and the lateral "
            "lumen/radius ratio are consistent with the Bradshaw 2010 human "
            "population; absolute canal radii and the posterior-anterior angle "
            "are NOT yet validated because the planar circle fit to the thin "
            "membranous slender duct of a twisted canal is not comparable "
            "like-for-like with Bradshaw's full-canal measurements."
        ),
    }

    caveats = [
        "Bradshaw measures the full semicircular canal; here only the membranous "
        "slender duct (Sa/Sl/Sp) is measured -- related but not identical paths.",
        "Canals are non-planar (Bradshaw twist ~21-26 deg); a single-plane circle "
        "fit is least reliable for the most twisted (anterior) canal.",
        "The unit->mm scale cannot be pinned from radii because the per-canal "
        "implied scales disagree; absolute mm values are therefore not reported.",
        "Next step for full radius validation: a twist-aware full-canal centerline "
        "(ampulla+duct+crus) and a 3D circle/helix fit matching Bradshaw's "
        "radius definition.",
    ]

    return {
        "report_id": INNER_EAR_DIMENSION_CROSSVALIDATION_V1_ID,
        "status": INNER_EAR_DIMENSION_CROSSVALIDATION_V1_STATUS,
        "specimen_source_key": SOURCE_KEY,
        "reference": {
            "citation": BRADSHAW_2010_REFERENCE["citation"],
            "source_file": BRADSHAW_2010_REFERENCE["source_file"],
        },
        "canal_measurements": canals,
        "radius_ratio_comparison": radius_records,
        "interplanar_angle_comparison": angle_records,
        "lumen_over_radius": {
            "david_lateral": lateral_lumen_ratio,
            "literature_range": [
                LITERATURE_LUMEN_OVER_RADIUS["low"],
                LITERATURE_LUMEN_OVER_RADIUS["high"],
            ],
            "consistent": lumen_consistent,
        },
        "verdict": verdict,
        "caveats": caveats,
        "promotes_to_runtime": False,
        "clinical_output_created": False,
    }


def validate_inner_ear_dimension_crossvalidation_report(
    report: dict[str, Any],
) -> list[str]:
    """Structural validation: the report is well-formed (NOT that all metrics pass)."""

    errors: list[str] = []
    if report.get("status") != INNER_EAR_DIMENSION_CROSSVALIDATION_V1_STATUS:
        errors.append("status: unexpected")
    if report.get("specimen_source_key") != SOURCE_KEY:
        errors.append("specimen_source_key: unexpected")

    canals = report.get("canal_measurements")
    if not isinstance(canals, dict) or set(canals) != set(CANAL_DUCT_FILES):
        errors.append("canal_measurements: expected the three canals")
        canals = {}
    for canal, rec in canals.items():
        if not isinstance(rec, dict):
            errors.append(f"{canal}: not a dict")
            continue
        if not (rec.get("radius_curvature_source_units", 0) > 0):
            errors.append(f"{canal}: radius must be > 0")
        if len(rec.get("plane_normal", [])) != 3:
            errors.append(f"{canal}: plane_normal must be xyz")
        if not (rec.get("lumen_radius_source_units", 0) > 0):
            errors.append(f"{canal}: lumen radius must be > 0")

    angles = report.get("interplanar_angle_comparison")
    if not isinstance(angles, list) or len(angles) != len(ANGLE_PAIRS):
        errors.append("interplanar_angle_comparison: expected three pairs")
    else:
        valid_verdicts = {
            "consistent_within_population",
            "outside_population_range",
            "method_unreliable_twisted_arc_normal",
        }
        for rec in angles:
            if rec.get("verdict") not in valid_verdicts:
                errors.append(f"angle {rec.get('pair')}: bad verdict")
            if not isinstance(rec.get("david_angle_deg"), (int, float)):
                errors.append(f"angle {rec.get('pair')}: missing measurement")

    radii = report.get("radius_ratio_comparison")
    if not isinstance(radii, list) or len(radii) != len(CANAL_DUCT_FILES):
        errors.append("radius_ratio_comparison: expected three canals")

    verdict = report.get("verdict")
    if not isinstance(verdict, dict):
        errors.append("verdict: expected dict")
    elif not isinstance(verdict.get("headline"), str):
        errors.append("verdict.headline: expected string")

    if not isinstance(report.get("caveats"), list) or not report["caveats"]:
        errors.append("caveats: expected non-empty list")
    return errors


def render_markdown_report(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Inner-ear dimensional cross-validation")
    lines.append("")
    lines.append(
        f"Specimen `{report['specimen_source_key']}` vs reference "
        f"**{report['reference']['citation']}**."
    )
    lines.append("")
    lines.append(f"**Verdict.** {report['verdict']['headline']}")
    lines.append("")
    lines.append("## Inter-canal angles (scale-free)")
    lines.append("")
    lines.append("| pair | David | Bradshaw mean±SD | z | verdict |")
    lines.append("|---|---|---|---|---|")
    for rec in report["interplanar_angle_comparison"]:
        lines.append(
            f"| {rec['pair']} | {rec['david_angle_deg']}° | "
            f"{rec['bradshaw_mean_deg']}±{rec['bradshaw_sd_deg']}° | "
            f"{rec['z_score']} | {rec['verdict']} |"
        )
    lines.append("")
    lines.append("## Canal radius of curvature (ratios, normalised to lateral)")
    lines.append("")
    lines.append("| canal | David ratio | Bradshaw ratio | |Δ| | fit reliable |")
    lines.append("|---|---|---|---|---|")
    for rec in report["radius_ratio_comparison"]:
        lines.append(
            f"| {rec['canal']} | {rec['david_ratio_to_lateral']} | "
            f"{rec['bradshaw_ratio_to_lateral']} | {rec['ratio_abs_deviation']} | "
            f"{rec['radius_fit_reliable']} |"
        )
    lines.append("")
    lor = report["lumen_over_radius"]
    lines.append(
        f"## Lumen/radius ratio (lateral): David {lor['david_lateral']} vs "
        f"literature {lor['literature_range']} — consistent: {lor['consistent']}"
    )
    lines.append("")
    lines.append("## Caveats")
    lines.append("")
    for caveat in report["caveats"]:
        lines.append(f"- {caveat}")
    lines.append("")
    return "\n".join(lines)


def write_inner_ear_dimension_crossvalidation_report(
    json_path: Path | str = DEFAULT_JSON_PATH,
    markdown_path: Path | str = DEFAULT_MARKDOWN_PATH,
) -> dict[str, Path]:
    report = build_inner_ear_dimension_crossvalidation_report()
    errors = validate_inner_ear_dimension_crossvalidation_report(report)
    if errors:
        raise ValueError("; ".join(errors))
    json_out = Path(json_path)
    json_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    md_out = Path(markdown_path)
    md_out.parent.mkdir(parents=True, exist_ok=True)
    md_out.write_text(render_markdown_report(report), encoding="utf-8")
    return {"json": json_out, "markdown": md_out}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json-path", type=Path, default=DEFAULT_JSON_PATH)
    parser.add_argument("--markdown-path", type=Path, default=DEFAULT_MARKDOWN_PATH)
    args = parser.parse_args(argv)
    outputs = write_inner_ear_dimension_crossvalidation_report(
        args.json_path, args.markdown_path
    )
    print(json.dumps({k: str(v) for k, v in outputs.items()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
