from __future__ import annotations

import hashlib
import json
from pathlib import Path


RELEASE_ROOT = Path(__file__).resolve().parents[1]
METADATA_PATH = RELEASE_ROOT / "data" / "openear_bone_lod_v0_1_metadata.json"
PROVENANCE_PATH = RELEASE_ROOT / "data" / "PROVENANCE.md"
REALTIME_HTML_PATH = RELEASE_ROOT / "web" / "realtime_head_rotation.html"
if not REALTIME_HTML_PATH.is_file():
    REALTIME_HTML_PATH = RELEASE_ROOT / "realtime_head_rotation.html"


def _embedded_bone_lod() -> tuple[str, dict[str, list[float]]]:
    prefix = "const BONE_LOD = "
    line = next(
        line
        for line in REALTIME_HTML_PATH.read_text(encoding="utf-8").splitlines()
        if line.startswith(prefix)
    )
    assert line.endswith(";")
    serialized = line[len(prefix) : -1]
    return serialized, json.loads(serialized)


def test_openear_metadata_record_is_self_contained_and_redacted() -> None:
    payload = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    serialized = json.dumps(payload, sort_keys=True)

    assert payload["record_kind"] == "public_safe_metadata_only"
    assert payload["source"]["doi"] == "10.5281/zenodo.1473724"
    assert payload["source"]["license"] == "CC BY 4.0"
    assert payload["source"]["sha256"] == (
        "380e7ab49bbcb57ac62bd1fd0a1670391c648a7021186ee514d7fe68a67a4573"
    )
    assert payload["source_bounds_xyz_mm"] == {
        "x": [-17.337502, 62.759331],
        "y": [-7.444052, 64.921951],
        "z": [-0.182838, 59.176502],
    }
    assert payload["derivative"]["face_count"] == 40_000
    assert payload["derivative"]["context_only"] is True
    assert all(value is False for value in payload["guardrails"].values())
    for forbidden in (
        "source_ply_path",
        "positions_xyz_mm",
        '"faces"',
        "/Users/",
        "bppv-source-library",
    ):
        assert forbidden not in serialized

    provenance = PROVENANCE_PATH.read_text(encoding="utf-8")
    assert "data/openear_bone_lod_v0_1_metadata.json" in provenance
    assert "docs/research/geometry/openear_bone_lod" not in provenance


def test_openear_metadata_matches_embedded_serialized_payload() -> None:
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    derivative = metadata["derivative"]
    serialized, embedded = _embedded_bone_lod()

    assert derivative["embedded_surface"] == (
        "BONE_LOD in realtime_head_rotation.html"
    )
    assert derivative["embedded_payload_sha256"] == hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()
    assert derivative["serialization_precision_decimals"] == 4
    assert len(embedded["positions_xyz_mm"]) // 3 == derivative["vertex_count"]
    assert len(embedded["faces"]) // 3 == derivative["face_count"]

    positions = embedded["positions_xyz_mm"]
    serialized_bounds = {
        axis: [min(positions[offset::3]), max(positions[offset::3])]
        for axis, offset in (("x", 0), ("y", 1), ("z", 2))
    }
    assert derivative["serialized_bounds_xyz_mm"] == serialized_bounds
    assert derivative["pre_serialization_bounds_xyz_mm"] == {
        "x": [-17.398827, 62.683321],
        "y": [-7.457007, 64.915882],
        "z": [-0.147186, 59.235614],
    }
