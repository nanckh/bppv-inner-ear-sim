"""Simulator-anatomy integration viewer: BPPV otoconia inside the real labyrinth.

Phase 2, option (C). Connects the two halves of the project:
- the simulator `particle_fluid_runtime_v1` (real BPPV physics: otoconia particles,
  fluid coupling, cupula response, nystagmus proxy over a positional maneuver),
- the validated single-source full-labyrinth anatomy (`full_labyrinth_scanref_viewer_v1`,
  David 2016, cross-validated vs Bradshaw 2010 + Spedaliere 2025).

The simulator represents each otoconium by a 1-D canal-local arc position
`position_norm` in [0, 1] (0 = ampulla end). This module maps that arc position
onto the matching David semicircular DUCT centerline (oriented ampulla->far, with
a small in-lumen radial spread) so the otoconia animate travelling through the
anatomically real, reference-validated canal across the maneuver, with the cupula
deflection and nystagmus proxy shown as a HUD. Three single-canal BPPV episodes
are provided with an in-viewer selector:
- posterior canal canalithiasis (Dix-Hallpike) -- free otoconia transported,
- lateral/horizontal canal canalithiasis (supine roll test) -- free otoconia,
- lateral canal cupulolithiasis -- otoconia ADHERED to the cupula, which then
  bows with a PERSISTENT (non-fatiguing) deflection while the posture is held
  (from `horizontal_cupulolithiasis_synthetic_solver_v1`).

Non-clinical educational visualization only. The simulator uses synthetic scaled
values (no source/patient values promoted), and this viewer promotes nothing to
runtime physics, diagnosis, laterality, or treatment (see guardrails).
"""

from __future__ import annotations

import argparse
import json
from functools import lru_cache
from html import escape
from math import cos, dist, sin, sqrt
from pathlib import Path
from typing import Any, Final, Sequence

from bppv_sim_lab.physics_sandbox.full_labyrinth_scanref_viewer_v1 import (
    THREE_JS_CONTROLS_URL,
    THREE_JS_MODULE_URL,
    build_full_labyrinth_scanref_geometry,
)
from bppv_sim_lab.physics_sandbox.horizontal_cupulolithiasis_synthetic_solver_v1 import (
    build_horizontal_cupulolithiasis_synthetic_solver_report,
)
from bppv_sim_lab.physics_sandbox.particle_fluid_runtime_v1 import (
    build_single_canal_particle_fluid_runtime_v1_report,
)


BPPV_SIMULATOR_ANATOMY_VIEWER_V1_STATUS: Final[str] = (
    "bppv_simulator_anatomy_viewer_v1_ready_nonclinical_episodes_in_validated_anatomy"
)
BPPV_SIMULATOR_ANATOMY_VIEWER_V1_ID: Final[str] = (
    "bppv_simulator_anatomy_viewer_v1_2026_06_24"
)
DEFAULT_JSON_PATH: Final[Path] = Path(
    "docs/research/visualization/bppv_simulator_anatomy_viewer_v1_2026-06-24.json"
)
DEFAULT_HTML_PATH: Final[Path] = Path(
    "docs/research/visualization/bppv_simulator_anatomy_viewer_v1_2026-06-24.html"
)

ANATOMY_COARSEN: Final[float] = 2.5
PARTICLE_COLOR: Final[str] = "#eafcff"
_GOLDEN_ANGLE: Final[float] = 2.399963229728653
_LUMEN_SPREAD_FRACTION: Final[float] = 0.62

# Canalithiasis episodes map a simulator canal onto a David anatomical canal.
CANAL_ORDER: Final[tuple[str, ...]] = ("posterior", "lateral")
# Full episode list shown in the viewer selector (canalithiasis + cupulolithiasis).
EPISODE_ORDER: Final[tuple[str, ...]] = (
    "posterior",
    "lateral",
    "lateral_cupulolithiasis",
)
# Cupulolithiasis: otoconia adhered to the lateral cupula -> persistent deflection.
CUPULOLITHIASIS_CONFIG: Final[dict[str, str]] = {
    "scenario_key": "solver_input_canal_side_site_down",
    "duct_key": "lateral_semicircular_duct",
    "ampulla_key": "lateral_ampulla",
    "cupula_key": "lateral_cupula",
    "episode": "lateral_canal_cupulolithiasis_persistent",
    "label": "Lateral canal — cupulolithiasis (persistent)",
}
CANAL_CONFIG: Final[dict[str, dict[str, str]]] = {
    "posterior": {
        "simulator_canal_id": "posterior",
        "duct_key": "posterior_semicircular_duct",
        "ampulla_key": "posterior_ampulla",
        "cupula_key": "posterior_cupula",
        "episode": "posterior_canal_canalithiasis_dix_hallpike",
        "label": "Posterior canal — Dix-Hallpike",
    },
    "lateral": {
        "simulator_canal_id": "horizontal",
        "duct_key": "lateral_semicircular_duct",
        "ampulla_key": "lateral_ampulla",
        "cupula_key": "lateral_cupula",
        "episode": "lateral_canal_canalithiasis_supine_roll",
        "label": "Lateral canal — supine roll test",
    },
}

EXPECTED_GUARDRAILS: Final[dict[str, bool]] = {
    "runtime_geometry_created": False,
    "source_values_promoted_to_physics": False,
    "patient_data_included": False,
    "clinical_output_created": False,
    "diagnostic_or_laterality_output_created": False,
    "treatment_recommendation_created": False,
    "simulator_uses_synthetic_scaled_values_only": True,
    "presentation_surfaces_are_viewer_cues": True,
    "anatomy_is_reference_validated_single_source": True,
}


def _round(value: float, places: int = 5) -> float:
    return round(float(value), places)


def _normalize(v: Sequence[float]) -> list[float]:
    length = sqrt(sum(c * c for c in v)) or 1.0
    return [c / length for c in v]


def _cross(a: Sequence[float], b: Sequence[float]) -> list[float]:
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]


def _structure_centroid(record: dict[str, Any]) -> list[float]:
    if record["render"] == "tube":
        pts = record["centerline"]
        n = len(pts)
        return [sum(p[i] for p in pts) / n for i in range(3)]
    pos = record["positions"]
    n = len(pos) // 3
    return [sum(pos[i::3]) / n for i in range(3)]


def _oriented_canal_path(
    by_key: dict[str, Any],
    duct_key: str,
    ampulla_key: str,
) -> tuple[list[list[float]], float, list[float]]:
    """Duct centerline oriented ampulla->far + tube radius + arc-length table."""

    centerline = [list(p) for p in by_key[duct_key]["centerline"]]
    tube_radius = by_key[duct_key]["tube_radius"]
    ampulla_centroid = _structure_centroid(by_key[ampulla_key])
    if dist(centerline[0], ampulla_centroid) > dist(centerline[-1], ampulla_centroid):
        centerline = centerline[::-1]
    arclen = [0.0]
    for i in range(1, len(centerline)):
        arclen.append(arclen[-1] + dist(centerline[i], centerline[i - 1]))
    return centerline, tube_radius, arclen


def _map_particle(
    centerline: Sequence[Sequence[float]],
    arclen: Sequence[float],
    fraction: float,
    particle_id: int,
    tube_radius: float,
) -> list[float]:
    """Map a canal arc fraction [0,1] to a 3D point on the centerline, with a
    deterministic in-lumen radial offset per particle so the ensemble reads as a
    cloud inside the tube rather than a single file."""

    total = arclen[-1] or 1.0
    target = total * min(max(fraction, 0.0), 1.0)
    j = 1
    while j < len(arclen) - 1 and arclen[j] < target:
        j += 1
    span = arclen[j] - arclen[j - 1] or 1e-12
    u = (target - arclen[j - 1]) / span
    base = [
        centerline[j - 1][a] + u * (centerline[j][a] - centerline[j - 1][a])
        for a in range(3)
    ]
    tangent = _normalize([centerline[j][a] - centerline[j - 1][a] for a in range(3)])
    up = [0.0, 0.0, 1.0] if abs(tangent[2]) < 0.9 else [0.0, 1.0, 0.0]
    perp1 = _normalize(_cross(tangent, up))
    perp2 = _normalize(_cross(tangent, perp1))
    theta = particle_id * _GOLDEN_ANGLE
    rho = sqrt(((particle_id % 16) + 0.5) / 16.0) * _LUMEN_SPREAD_FRACTION
    offset = [
        (perp1[a] * cos(theta) + perp2[a] * sin(theta)) * rho * tube_radius
        for a in range(3)
    ]
    return [_round(base[a] + offset[a]) for a in range(3)]


def _simulator_frames(simulator_canal_id: str) -> list[dict[str, Any]]:
    report = build_single_canal_particle_fluid_runtime_v1_report(simulator_canal_id)
    return list(report["runtime_report"]["step_records"])


def _build_episode(canal: str, by_key: dict[str, Any]) -> dict[str, Any]:
    config = CANAL_CONFIG[canal]
    centerline, tube_radius, arclen = _oriented_canal_path(
        by_key, config["duct_key"], config["ampulla_key"]
    )
    frames: list[dict[str, Any]] = []
    particle_count = 0
    for record in _simulator_frames(config["simulator_canal_id"]):
        frame = record["visualization_frame"]
        tracks = frame["particle_tracks"]
        particle_count = len(tracks)
        positions: list[float] = []
        for track in tracks:
            positions.extend(
                _map_particle(
                    centerline,
                    arclen,
                    float(track["position_norm"]),
                    int(track["particle_id"]),
                    tube_radius,
                )
            )
        frames.append(
            {
                "step_index": frame["step_index"],
                "phase_label": frame["phase_label"],
                "mean_position_norm": _round(frame["mean_position_norm"]),
                "cupula_displacement_proxy": _round(frame["cupula_displacement_proxy"]),
                "nystagmus_slow_phase_proxy": _round(
                    frame["nystagmus_slow_phase_proxy"]
                ),
                "particle_positions": positions,
            }
        )
    cupula_values = [f["cupula_displacement_proxy"] for f in frames]
    nystagmus_values = [f["nystagmus_slow_phase_proxy"] for f in frames]
    return {
        "canal": canal,
        "episode": config["episode"],
        "label": config["label"],
        "transport_canal_key": config["duct_key"],
        "cupula_key": config["cupula_key"],
        "particle_count": particle_count,
        "frame_count": len(frames),
        "transport_tube_radius": tube_radius,
        "phase_sequence": [f["phase_label"] for f in frames],
        "cupula_proxy_range": [min(cupula_values), max(cupula_values)],
        "nystagmus_proxy_range": [min(nystagmus_values), max(nystagmus_values)],
        "frames": frames,
    }


def _build_cupulolithiasis_episode(by_key: dict[str, Any]) -> dict[str, Any]:
    """Otoconia adhered to the lateral cupula -> persistent deflection episode.

    Unlike canalithiasis (free particles transported along the canal), here the
    otoconia stay clustered on the cupula and the cupula bows persistently while
    the posture is held. The simulator's cupulolithiasis solver supplies the
    persistent cupula-deflection + nystagmus timeline; the otoconia cluster is
    placed on the lateral cupula and displaced along the canal axis in proportion
    to the (signed) deflection.
    """

    config = CUPULOLITHIASIS_CONFIG
    cupula = by_key[config["cupula_key"]]
    positions = cupula["positions"]
    n = len(positions) // 3
    centroid = [sum(positions[a::3]) / n for a in range(3)]
    half_extent = [
        (max(positions[a::3]) - min(positions[a::3])) / 2.0 for a in range(3)
    ]
    mean_extent = sum(half_extent) / 3.0
    centerline, _, _ = _oriented_canal_path(
        by_key, config["duct_key"], config["ampulla_key"]
    )
    deflection_axis = _normalize(
        [centerline[1][a] - centerline[0][a] for a in range(3)]
    )

    # Deterministic otoconia cluster within the cupula bounding ellipsoid.
    cluster: list[list[float]] = []
    for i in range(64):
        jitter = (
            2.0 * ((i * 0.7548776662) % 1.0) - 1.0,
            2.0 * ((i * 0.5698402909) % 1.0) - 1.0,
            2.0 * ((i * 0.3247359797) % 1.0) - 1.0,
        )
        cluster.append(
            [centroid[a] + jitter[a] * 0.5 * half_extent[a] for a in range(3)]
        )

    report = build_horizontal_cupulolithiasis_synthetic_solver_report()
    scenario = next(
        s
        for s in report["scenario_results"]
        if s["solver_input_key"] == config["scenario_key"]
    )
    plateau_abs = abs(scenario["plateau_deflection"]) or 1.0
    amplitude = 0.75 * mean_extent

    frames: list[dict[str, Any]] = []
    for step in scenario["steps"]:
        deflection = float(step["cupula_deflection"])
        shift = (deflection / plateau_abs) * amplitude
        positions_frame: list[float] = []
        for base in cluster:
            positions_frame.extend(
                _round(base[a] + shift * deflection_axis[a]) for a in range(3)
            )
        frames.append(
            {
                "step_index": step["step_index"],
                "phase_label": step["phase_label"],
                "mean_position_norm": _round(abs(deflection) / plateau_abs),
                "cupula_displacement_proxy": _round(abs(deflection)),
                "nystagmus_slow_phase_proxy": _round(abs(step["nystagmus_proxy"])),
                "particle_positions": positions_frame,
            }
        )
    cupula_values = [f["cupula_displacement_proxy"] for f in frames]
    nystagmus_values = [f["nystagmus_slow_phase_proxy"] for f in frames]
    return {
        "canal": "lateral_cupulolithiasis",
        "episode": config["episode"],
        "label": config["label"],
        "mechanism": "cupulolithiasis",
        "attachment_site_token": scenario["attachment_site_token"],
        "persistence_ratio": _round(scenario["persistence_ratio"]),
        "transport_canal_key": config["duct_key"],
        "cupula_key": config["cupula_key"],
        "particle_count": 64,
        "frame_count": len(frames),
        "transport_tube_radius": by_key[config["duct_key"]]["tube_radius"],
        "phase_sequence": [f["phase_label"] for f in frames],
        "cupula_proxy_range": [min(cupula_values), max(cupula_values)],
        "nystagmus_proxy_range": [min(nystagmus_values), max(nystagmus_values)],
        "frames": frames,
    }


@lru_cache(maxsize=1)
def build_simulator_anatomy_episodes() -> dict[str, Any]:
    """Run both single-canal BPPV episodes and place their otoconia in the anatomy."""

    david = build_full_labyrinth_scanref_geometry(ANATOMY_COARSEN)
    by_key = {s["key"]: s for s in david["structures"]}

    anatomy_structures = []
    for record in david["structures"]:
        item = {
            "key": record["key"],
            "display_name": record["display_name"],
            "render": record["render"],
            "color": record["color"],
            "opacity": min(record["opacity"], 0.85),
            "group": record["group"],
        }
        if record["render"] == "tube":
            item["centerline"] = record["centerline"]
            item["tube_radius"] = record["tube_radius"]
        else:
            item["positions"] = record["positions"]
        anatomy_structures.append(item)

    episodes = {canal: _build_episode(canal, by_key) for canal in CANAL_ORDER}
    episodes["lateral_cupulolithiasis"] = _build_cupulolithiasis_episode(by_key)

    return {
        "viewer_id": BPPV_SIMULATOR_ANATOMY_VIEWER_V1_ID,
        "status": BPPV_SIMULATOR_ANATOMY_VIEWER_V1_STATUS,
        "anatomy_source": "david_2016_pmid_27604473 (reference-validated single source)",
        "simulator": (
            "particle_fluid_runtime_v1 (canalithiasis) + "
            "horizontal_cupulolithiasis_synthetic_solver_v1 (cupulolithiasis); "
            "synthetic scaled, no source values"
        ),
        "episode_order": list(EPISODE_ORDER),
        "anatomy_structures": anatomy_structures,
        "episodes": episodes,
        "guardrails": dict(EXPECTED_GUARDRAILS),
    }


def validate_simulator_anatomy_episodes(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if payload.get("status") != BPPV_SIMULATOR_ANATOMY_VIEWER_V1_STATUS:
        errors.append("status: unexpected")

    structures = payload.get("anatomy_structures")
    structure_keys = (
        {s["key"] for s in structures} if isinstance(structures, list) else set()
    )
    if not structure_keys:
        errors.append("anatomy_structures: expected non-empty list")

    episodes = payload.get("episodes")
    if not isinstance(episodes, dict) or set(episodes) != set(EPISODE_ORDER):
        errors.append("episodes: expected one per canal")
        episodes = {}
    for canal, episode in episodes.items():
        frames = episode.get("frames")
        pc = episode.get("particle_count")
        if not isinstance(frames, list) or not frames:
            errors.append(f"{canal}: frames empty")
            continue
        if not isinstance(pc, int) or pc <= 0:
            errors.append(f"{canal}: particle_count")
            continue
        for frame in frames:
            if len(frame.get("particle_positions", [])) != pc * 3:
                errors.append(f"{canal} frame {frame.get('step_index')}: positions")
                break
        if episode.get("transport_canal_key") not in structure_keys:
            errors.append(f"{canal}: transport canal not in anatomy")
        if episode.get("cupula_key") not in structure_keys:
            errors.append(f"{canal}: cupula not in anatomy")

    if payload.get("guardrails") != EXPECTED_GUARDRAILS:
        errors.append("guardrails: unexpected")
    return errors


def render_simulator_anatomy_html(payload: dict[str, Any]) -> str:
    structures_payload = []
    for s in payload["anatomy_structures"]:
        entry = {
            "key": s["key"],
            "render": s["render"],
            "color": s["color"],
            "opacity": s["opacity"],
        }
        if s["render"] == "tube":
            entry["centerline"] = s["centerline"]
            entry["tube_radius"] = s["tube_radius"]
        else:
            entry["positions"] = s["positions"]
        structures_payload.append(entry)

    episodes_payload = {}
    for canal, episode in payload["episodes"].items():
        episodes_payload[canal] = {
            "label": episode["label"],
            "cupulaKey": episode["cupula_key"],
            "particleCount": episode["particle_count"],
            "cupulaRange": episode["cupula_proxy_range"],
            "nystagmusRange": episode["nystagmus_proxy_range"],
            "particleRadius": _round(episode["transport_tube_radius"] * 0.5, 5),
            "frames": [
                {
                    "phase": f["phase_label"],
                    "cupula": f["cupula_displacement_proxy"],
                    "nystagmus": f["nystagmus_slow_phase_proxy"],
                    "p": f["particle_positions"],
                }
                for f in episode["frames"]
            ],
        }
    data = json.dumps(
        {
            "structures": structures_payload,
            "episodes": episodes_payload,
            "episodeOrder": payload["episode_order"],
            "particleColor": PARTICLE_COLOR,
        },
        separators=(",", ":"),
    )
    options = "".join(
        f"<option value='{escape(c)}'>{escape(payload['episodes'][c]['label'])}</option>"
        for c in payload["episode_order"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BPPV otoconia in a published human labyrinth geometry</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; font-family: system-ui, sans-serif; background: #0c1118; color: #e7edf5; }}
  #app {{ position: fixed; inset: 0; }}
  header {{ position: absolute; top: 0; left: 0; right: 0; padding: 10px 16px;
    background: linear-gradient(#0c1118ee, #0c111800); z-index: 2; }}
  header h1 {{ margin: 0; font-size: 15px; font-weight: 650; max-width: calc(100% - 200px); }}
  header p {{ margin: 3px 0 0; font-size: 12px; color: #9fb0c4; }}
  #episode {{ margin-top: 6px; background: #16202e; color: #e7edf5; border: 1px solid #2a3a4d;
    border-radius: 6px; padding: 5px 8px; font-size: 13px; }}
  #hud {{ position: absolute; top: 96px; left: 16px; z-index: 2; background: #131c28dd;
    border: 1px solid #243245; border-radius: 8px; padding: 10px 12px; font-size: 12px; min-width: 230px; }}
  #hud .phase {{ font-weight: 650; font-size: 13px; margin-bottom: 6px; }}
  .bar {{ height: 8px; background: #1c2737; border-radius: 4px; margin: 3px 0 8px; overflow: hidden; }}
  .bar > div {{ height: 100%; width: 0; }}
  #cupFill {{ background: #f0922b; }}
  #nysFill {{ background: #e2524a; }}
  #controls {{ position: absolute; bottom: 0; left: 0; right: 0; padding: 12px 16px; z-index: 2;
    background: linear-gradient(#0c111800, #0c1118ee); display: flex; gap: 12px; align-items: center; }}
  #controls button {{ background: #1f8fff; color: #fff; border: 0; border-radius: 6px; padding: 6px 14px; cursor: pointer; font-size: 13px; }}
  #scrub {{ flex: 1; }}
  #stepLabel {{ font-size: 12px; color: #9fb0c4; min-width: 64px; }}
  nav.topnav {{ position: absolute; top: 10px; right: 12px; z-index: 3; display: flex; gap: 8px; }}
  nav.topnav a, nav.topnav button {{ background: #16202ecc; color: #cfe0f2; border: 1px solid #2a3a4d;
    border-radius: 6px; padding: 5px 10px; font-size: 12px; text-decoration: none; cursor: pointer; }}
  nav.topnav a:hover, nav.topnav button:hover {{ border-color: #4a6a8d; }}
  details.legal {{ margin: 4px 0 0; max-width: 760px; }}
  details.legal > summary {{ cursor: pointer; color: #d9b27a; font-size: 11px; list-style: none; }}
  details.legal > summary::-webkit-details-marker {{ display: none; }}
  details.legal > summary::before {{ content: "\\2139 "; }}
  details.legal p {{ margin: 5px 0 0; font-size: 11px; color: #d9b27a; line-height: 1.45; }}
  #guide {{ position: absolute; left: 16px; bottom: 64px; z-index: 2; max-width: 330px;
    background: #131c28e6; border: 1px solid #243245; border-radius: 8px; padding: 9px 11px;
    font-size: 11.5px; color: #b8c6d8; line-height: 1.5; }}
  #guide b {{ color: #e7edf5; }} #guide .hint {{ color: #8aa0b8; margin-top: 6px; display: block; }}
</style>
</head>
<body>
<div id="app"></div>
<nav class="topnav"><a href="index.html">&larr; Home</a><button id="resetView" title="Reset camera">&#x21bb; Reset view</button></nav>
<header>
  <h1>BPPV otoconia travelling through a published human semicircular-canal geometry</h1>
  <p>anatomy: David 2016 single specimen (cross-validated to normative ranges) &middot; simulator: particle_fluid_runtime_v1 (synthetic, qualitative) &middot; non-clinical</p>
  <details class="legal"><summary>disclaimer &amp; sources</summary>
  <p><strong>Educational / research use only &mdash; not a medical device, not for diagnosis or treatment.</strong> Geometry derived (decimated, normalized, mirrored) from David et&nbsp;al. 2016 (Sci.&nbsp;Rep. 6:32772, CC&nbsp;BY&nbsp;4.0); canal dimensions cross-validated to Bradshaw et&nbsp;al. 2010. Particle dynamics are synthetic and qualitative, not source-calibrated CFD. See NOTICE / LICENSE-DATA.</p></details>
  <select id="episode">{options}</select>
</header>
<div id="guide"><b>What you are seeing.</b> Otoconia (displaced crystals) drift along the semicircular canal under gravity through the maneuver. The <b>cupula deflection</b> bar rises as they reach the ampullary end; the <b>nystagmus</b> bar is a qualitative slow-phase proxy &mdash; not a measured clinical sign.<span class="hint">drag to orbit &middot; scroll to zoom</span></div>
<div id="hud">
  <div class="phase" id="phase">—</div>
  <div>cupula deflection</div><div class="bar"><div id="cupFill"></div></div>
  <div>nystagmus (slow-phase proxy)</div><div class="bar"><div id="nysFill"></div></div>
</div>
<div id="controls">
  <button id="play">⏸ Pause</button>
  <input type="range" id="scrub" min="0" max="100" value="0" step="0.1">
  <span id="stepLabel">step 0</span>
</div>
<script type="importmap">
{{ "imports": {{ "three": "{THREE_JS_MODULE_URL}",
   "three/addons/controls/OrbitControls.js": "{THREE_JS_CONTROLS_URL}" }} }}
</script>
<script type="module">
import * as THREE from "three";
import {{ OrbitControls }} from "three/addons/controls/OrbitControls.js";
const D = {data};
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0c1118);
const camera = new THREE.PerspectiveCamera(42, innerWidth/innerHeight, 0.01, 100);
camera.position.set(2.5, 1.6, 2.9);
const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setPixelRatio(devicePixelRatio); renderer.setSize(innerWidth, innerHeight);
document.getElementById("app").appendChild(renderer.domElement);
const controls = new OrbitControls(camera, renderer.domElement); controls.enableDamping = true;
const camHome = camera.position.clone();
document.getElementById("resetView").addEventListener("click", () => {{ camera.position.copy(camHome); controls.target.set(0,0,0); controls.update(); }});
addEventListener("error", (e) => {{ console.error("[viewer] uncaught error:", e.message || e.error || e); }});
scene.add(new THREE.AmbientLight(0xffffff, 0.62));
const kl = new THREE.DirectionalLight(0xffffff, 0.9); kl.position.set(2,3,2); scene.add(kl);
const fl = new THREE.DirectionalLight(0x88aaff, 0.4); fl.position.set(-2,-1,-2); scene.add(fl);

const cupulaByKey = {{}};
for (const s of D.structures) {{
  let geom;
  if (s.render === "tube") {{
    const pts = s.centerline.map(p => new THREE.Vector3(p[0],p[1],p[2]));
    const curve = new THREE.CatmullRomCurve3(pts, false, "catmullrom", 0.5);
    geom = new THREE.TubeGeometry(curve, Math.max(16, pts.length*4), s.tube_radius, 14, false);
  }} else {{
    geom = new THREE.BufferGeometry();
    geom.setAttribute("position", new THREE.Float32BufferAttribute(s.positions, 3));
    geom.computeVertexNormals();
  }}
  const mat = new THREE.MeshStandardMaterial({{ color: new THREE.Color(s.color),
    transparent: s.opacity < 1.0, opacity: s.opacity, roughness: 0.5, metalness: 0.05,
    side: THREE.DoubleSide, depthWrite: s.opacity > 0.5 }});
  const mesh = new THREE.Mesh(geom, mat); scene.add(mesh);
  if (s.key.endsWith("_cupula")) {{ cupulaByKey[s.key] = mesh; mesh.material.emissive = new THREE.Color(0xf0922b); mesh.material.emissiveIntensity = 0; }}
}}

// one instanced-sphere pool sized to the largest episode
let maxN = 0;
for (const c of D.episodeOrder) maxN = Math.max(maxN, D.episodes[c].particleCount);
let sphere = new THREE.SphereGeometry(1, 8, 8);
const pmat = new THREE.MeshStandardMaterial({{ color: new THREE.Color(D.particleColor), roughness: 0.35, emissive: new THREE.Color(0x6fd8ff), emissiveIntensity: 0.55 }});
const inst = new THREE.InstancedMesh(sphere, pmat, maxN);
inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(inst);
const dummy = new THREE.Object3D();

let current = D.episodeOrder[0];
function ep() {{ return D.episodes[current]; }}
function setFrame(ft) {{
  const E = ep(), F = E.frames, nF = F.length;
  if (!nF) return;
  if (!Number.isFinite(ft)) ft = 0;
  let i0 = Math.floor(ft); if (i0 < 0) i0 = 0; else if (i0 > nF-1) i0 = nF-1;
  const i1 = i0 < nF-1 ? i0+1 : i0, u = ft-i0;
  const a = F[i0].p, b = F[i1].p, N = E.particleCount, r = E.particleRadius;
  for (let k=0;k<maxN;k++) {{
    if (k < N) {{
      dummy.position.set(a[k*3]+(b[k*3]-a[k*3])*u, a[k*3+1]+(b[k*3+1]-a[k*3+1])*u, a[k*3+2]+(b[k*3+2]-a[k*3+2])*u);
      dummy.scale.setScalar(r);
    }} else {{ dummy.position.set(0,0,0); dummy.scale.setScalar(0); }}
    dummy.updateMatrix(); inst.setMatrixAt(k, dummy.matrix);
  }}
  inst.instanceMatrix.needsUpdate = true;
  const cup = F[i0].cupula+(F[i1].cupula-F[i0].cupula)*u;
  const nys = F[i0].nystagmus+(F[i1].nystagmus-F[i0].nystagmus)*u;
  const cupSpan = (E.cupulaRange[1]-E.cupulaRange[0])||1, nysSpan=(E.nystagmusRange[1]-E.nystagmusRange[0])||1;
  document.getElementById("phase").textContent = F[i0].phase.replace(/_/g," ");
  document.getElementById("cupFill").style.width = (100*(cup-E.cupulaRange[0])/cupSpan)+"%";
  document.getElementById("nysFill").style.width = (100*(nys-E.nystagmusRange[0])/nysSpan)+"%";
  document.getElementById("stepLabel").textContent = "step "+i0;
  for (const key in cupulaByKey) cupulaByKey[key].material.emissiveIntensity = 0;
  if (cupulaByKey[E.cupulaKey]) cupulaByKey[E.cupulaKey].material.emissiveIntensity = 0.9*(cup-E.cupulaRange[0])/cupSpan;
}}

let playing = true, t = 0;
const scrub = document.getElementById("scrub");
document.getElementById("play").addEventListener("click", (e) => {{
  playing = !playing; e.target.textContent = playing ? "⏸ Pause" : "▶ Play";
}});
scrub.addEventListener("input", () => {{ playing = false; document.getElementById("play").textContent = "▶ Play"; t = parseFloat(scrub.value)/100*(ep().frames.length-1); setFrame(t); }});
document.getElementById("episode").addEventListener("change", (e) => {{ current = e.target.value; t = 0; setFrame(0); }});
let last = performance.now();
addEventListener("resize", () => {{ camera.aspect = innerWidth/innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); }});
(function loop(now) {{
  requestAnimationFrame(loop);
  const nF = ep().frames.length;
  if (playing) {{ t += (now-last)/1000 * 2.2; if (t > nF-1) t = 0; scrub.value = (t/(nF-1)*100).toFixed(1); }}
  last = now;
  setFrame(t); controls.update(); renderer.render(scene, camera);
}})(last);
</script>
</body>
</html>
"""


def write_simulator_anatomy_viewer(
    json_path: Path | str = DEFAULT_JSON_PATH,
    html_path: Path | str = DEFAULT_HTML_PATH,
) -> dict[str, Path]:
    payload = build_simulator_anatomy_episodes()
    errors = validate_simulator_anatomy_episodes(payload)
    if errors:
        raise ValueError("; ".join(errors))
    # Compact JSON manifest: drop bulky anatomy positions + per-frame particles.
    manifest = {k: v for k, v in payload.items() if k not in ("anatomy_structures", "episodes")}
    manifest["anatomy_structure_keys"] = [s["key"] for s in payload["anatomy_structures"]]
    manifest["episode_summaries"] = {
        canal: {
            "episode": ep["episode"],
            "label": ep["label"],
            "particle_count": ep["particle_count"],
            "frame_count": ep["frame_count"],
            "phase_sequence": ep["phase_sequence"],
            "cupula_proxy_range": ep["cupula_proxy_range"],
            "nystagmus_proxy_range": ep["nystagmus_proxy_range"],
            "frame_summaries": [
                {
                    "step_index": f["step_index"],
                    "phase_label": f["phase_label"],
                    "mean_position_norm": f["mean_position_norm"],
                    "cupula_displacement_proxy": f["cupula_displacement_proxy"],
                    "nystagmus_slow_phase_proxy": f["nystagmus_slow_phase_proxy"],
                }
                for f in ep["frames"]
            ],
        }
        for canal, ep in payload["episodes"].items()
    }
    json_out = Path(json_path)
    json_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    html_out = Path(html_path)
    html_out.parent.mkdir(parents=True, exist_ok=True)
    html_out.write_text(render_simulator_anatomy_html(payload), encoding="utf-8")
    return {"json": json_out, "html": html_out}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json-path", type=Path, default=DEFAULT_JSON_PATH)
    parser.add_argument("--html-path", type=Path, default=DEFAULT_HTML_PATH)
    args = parser.parse_args(argv)
    outputs = write_simulator_anatomy_viewer(args.json_path, args.html_path)
    print(json.dumps({k: str(v) for k, v in outputs.items()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
