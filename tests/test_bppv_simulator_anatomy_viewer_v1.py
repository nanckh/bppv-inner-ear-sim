from __future__ import annotations

import ast
from pathlib import Path

import pytest

from bppv_sim_lab.physics_sandbox.bppv_simulator_anatomy_viewer_v1 import (
    BPPV_SIMULATOR_ANATOMY_VIEWER_V1_STATUS,
    CANAL_ORDER,
    EPISODE_ORDER,
    EXPECTED_GUARDRAILS,
    build_simulator_anatomy_episodes,
    render_simulator_anatomy_html,
    validate_simulator_anatomy_episodes,
    write_simulator_anatomy_viewer,
)
from bppv_sim_lab.physics_sandbox.full_labyrinth_scanref_viewer_v1 import (
    source_library_available,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
CODE_FILE = (
    REPO_ROOT
    / "src"
    / "bppv_sim_lab"
    / "physics_sandbox"
    / "bppv_simulator_anatomy_viewer_v1.py"
)
ALLOWED_IMPORT_ROOTS = {
    "__future__",
    "argparse",
    "functools",
    "html",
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


def test_episode_order_has_three_episodes() -> None:
    assert set(CANAL_ORDER) == {"posterior", "lateral"}
    assert set(EPISODE_ORDER) == {"posterior", "lateral", "lateral_cupulolithiasis"}


def _mean_point(pos: list[float], pc: int) -> tuple[float, float, float]:
    return (sum(pos[0::3]) / pc, sum(pos[1::3]) / pc, sum(pos[2::3]) / pc)


def _displacement(episode: dict) -> float:
    pc = episode["particle_count"]
    a = _mean_point(episode["frames"][0]["particle_positions"], pc)
    b = _mean_point(episode["frames"][-1]["particle_positions"], pc)
    return sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5


@requires_source
def test_all_episodes_are_well_formed() -> None:
    payload = build_simulator_anatomy_episodes()
    assert validate_simulator_anatomy_episodes(payload) == []
    assert payload["status"] == BPPV_SIMULATOR_ANATOMY_VIEWER_V1_STATUS
    assert set(payload["episodes"]) == set(EPISODE_ORDER)
    for episode in payload["episodes"].values():
        assert episode["particle_count"] > 0
        assert episode["frame_count"] > 1
        for frame in episode["frames"]:
            assert len(frame["particle_positions"]) == episode["particle_count"] * 3


@requires_source
def test_canalithiasis_transports_otoconia_through_its_own_canal() -> None:
    payload = build_simulator_anatomy_episodes()
    expected_canal = {
        "posterior": "posterior_semicircular_duct",
        "lateral": "lateral_semicircular_duct",
    }
    for canal in CANAL_ORDER:
        ep = payload["episodes"][canal]
        assert ep["transport_canal_key"] == expected_canal[canal]
        # Free otoconia travel a long way down the canal.
        assert _displacement(ep) > 0.3, (canal, _displacement(ep))
        assert (
            ep["frames"][-1]["mean_position_norm"]
            > ep["frames"][0]["mean_position_norm"]
        ), canal


@requires_source
def test_cupulolithiasis_is_adhered_and_persistent() -> None:
    ep = build_simulator_anatomy_episodes()["episodes"]["lateral_cupulolithiasis"]
    assert ep["mechanism"] == "cupulolithiasis"
    # Adhered: the otoconia cluster barely moves (vs canalithiasis transport).
    assert _displacement(ep) < 0.15, _displacement(ep)
    # Persistent: deflection holds near plateau rather than decaying.
    assert ep["persistence_ratio"] > 0.9
    cup = [f["cupula_displacement_proxy"] for f in ep["frames"]]
    assert cup[-1] >= 0.9 * max(cup)  # still near plateau at the end of the hold


@requires_source
def test_posterior_and_lateral_episodes_are_spatially_distinct() -> None:
    # Otoconia of the two episodes travel through different canals, so their
    # mean particle locations must differ.
    payload = build_simulator_anatomy_episodes()

    def mid_mean(canal: str) -> tuple[float, float, float]:
        ep = payload["episodes"][canal]
        pc = ep["particle_count"]
        pos = ep["frames"][len(ep["frames"]) // 2]["particle_positions"]
        return (sum(pos[0::3]) / pc, sum(pos[1::3]) / pc, sum(pos[2::3]) / pc)

    p = mid_mean("posterior")
    lat = mid_mean("lateral")
    assert sum((p[i] - lat[i]) ** 2 for i in range(3)) ** 0.5 > 0.1


@requires_source
def test_guardrails_keep_red_lane_closed() -> None:
    payload = build_simulator_anatomy_episodes()
    assert payload["guardrails"] == EXPECTED_GUARDRAILS
    for flag in (
        "clinical_output_created",
        "diagnostic_or_laterality_output_created",
        "treatment_recommendation_created",
        "source_values_promoted_to_physics",
        "patient_data_included",
    ):
        assert payload["guardrails"][flag] is False


@requires_source
def test_html_renders_selector_and_animation(tmp_path: Path) -> None:
    payload = build_simulator_anatomy_episodes()
    html = render_simulator_anatomy_html(payload)
    assert "InstancedMesh" in html  # otoconia
    assert 'id="episode"' in html  # canal/episode selector
    assert 'id="scrub"' in html and 'id="play"' in html  # timeline controls
    assert "Posterior canal" in html and "Lateral canal" in html
    assert "cupulolithiasis" in html  # third episode in the selector
    outputs = write_simulator_anatomy_viewer(
        json_path=tmp_path / "ep.json", html_path=tmp_path / "ep.html"
    )
    assert outputs["json"].is_file() and outputs["html"].is_file()
