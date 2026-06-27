"""Particle-center containment audit for visible endolymph lumen envelopes."""

from __future__ import annotations

from math import acos, cos, degrees, radians, sin
from typing import Any, Sequence


ENDOLYMPH_LUMEN_PARTICLE_CONTAINMENT_AUDIT_STATUS = (
    "endolymph_lumen_particle_center_containment_audit_v1_ready"
)
ENDOLYMPH_LUMEN_PARTICLE_CLOUD_PROFILE_STATUS = (
    "endolymph_lumen_particle_cloud_profile_v1_ready"
)
ENDOLYMPH_LUMEN_CROSS_SECTION_FRAME_PROFILE_STATUS = (
    "endolymph_lumen_cross_section_frame_profile_v1_ready"
)
ENDOLYMPH_LUMEN_PARTICLE_CLOUD_FRAMES_STATUS = (
    "endolymph_lumen_particle_cloud_frames_v1_ready"
)
ENDOLYMPH_LUMEN_LOCAL_SURFACE_FRAME_HINT_PROFILE_STATUS = (
    "endolymph_lumen_local_surface_frame_hint_profile_v1_ready"
)
ENDOLYMPH_LUMEN_LOCAL_SHAPE_CONTAINMENT_AUDIT_STATUS = (
    "endolymph_lumen_local_shape_containment_audit_v1_ready"
)
ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY = "endolymphatic_lumen_edge"
ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS = (
    "active_endolymph_lumen_edge_ribbon_half_width"
)
ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_BINDING_STATUS = (
    "particle_offsets_scaled_to_active_endolymph_lumen_edge_ribbon"
)
LUMEN_SIGNED_OFFSET_FRACTION_SEQUENCE = (
    -0.52,
    -0.39,
    -0.26,
    -0.13,
    0.0,
    0.13,
    0.26,
    0.39,
    0.52,
)
LUMEN_BINORMAL_OFFSET_FRACTION_SEQUENCE = (
    0.0,
    -0.18,
    0.18,
    0.09,
    -0.09,
    0.24,
    -0.24,
    0.15,
    -0.15,
)


def _vector_length(values: Sequence[float]) -> float:
    return max(sum(float(value) * float(value) for value in values) ** 0.5, 0.000001)


def _normalize(values: Sequence[float]) -> tuple[float, float, float]:
    length = _vector_length(values)
    return tuple(float(value) / length for value in values[:3])  # type: ignore[return-value]


def _cross(
    left: Sequence[float],
    right: Sequence[float],
) -> tuple[float, float, float]:
    return (
        float(left[1]) * float(right[2]) - float(left[2]) * float(right[1]),
        float(left[2]) * float(right[0]) - float(left[0]) * float(right[2]),
        float(left[0]) * float(right[1]) - float(left[1]) * float(right[0]),
    )


def _dot(left: Sequence[float], right: Sequence[float]) -> float:
    return sum(float(left[index]) * float(right[index]) for index in range(3))


def _subtract(
    left: Sequence[float],
    right: Sequence[float],
) -> tuple[float, float, float]:
    return tuple(float(left[index]) - float(right[index]) for index in range(3))  # type: ignore[return-value]


def _scale(values: Sequence[float], scalar: float) -> tuple[float, float, float]:
    return tuple(float(value) * float(scalar) for value in values[:3])  # type: ignore[return-value]


def _angle_degrees(
    left: Sequence[float],
    right: Sequence[float],
    *,
    sign_invariant: bool = False,
) -> float:
    left_normalized = _normalize(left)
    right_normalized = _normalize(right)
    dot_product = max(-1.0, min(1.0, _dot(left_normalized, right_normalized)))
    if sign_invariant:
        dot_product = abs(dot_product)
    return round(degrees(acos(dot_product)), 6)


def _round_vector(values: Sequence[float]) -> list[float]:
    return [round(float(value), 6) for value in values[:3]]


def _interpolate_width_px(
    samples: Sequence[dict[str, Any]],
    s_norm: float,
    width_key: str,
) -> float:
    if not samples:
        return 0.0
    bounded = max(0.0, min(1.0, float(s_norm)))
    for left, right in zip(samples, samples[1:]):
        left_s = float(left["s_norm"])
        right_s = float(right["s_norm"])
        if left_s <= bounded <= right_s:
            local = (bounded - left_s) / max(right_s - left_s, 0.000001)
            left_width = float(left[width_key])
            right_width = float(right[width_key])
            return left_width + (right_width - left_width) * local
    return float(samples[-1][width_key])


def _active_endolymph_lumen_edge_ribbon(
    compartment_profile: dict[str, Any],
) -> dict[str, Any] | None:
    envelope = compartment_profile.get("source_guided_compartment_envelope", {})
    ribbons = envelope.get("compartment_boundary_edge_ribbons", [])
    if not isinstance(ribbons, list):
        return None
    for ribbon in ribbons:
        if (
            isinstance(ribbon, dict)
            and ribbon.get("boundary_key") == ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY
            and ribbon.get("active_particle_boundary") is True
        ):
            return ribbon
    for ribbon in ribbons:
        if (
            isinstance(ribbon, dict)
            and ribbon.get("boundary_key") == ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY
        ):
            return ribbon
    return None


def active_endolymph_lumen_edge_ribbon_key(
    compartment_profile: dict[str, Any],
) -> str | None:
    ribbon = _active_endolymph_lumen_edge_ribbon(compartment_profile)
    if not ribbon:
        return None
    key = ribbon.get("edge_ribbon_key")
    return str(key) if isinstance(key, str) else None


def particle_lumen_signed_offset_fraction(
    particle_id: int,
    particle_cloud_profile: dict[str, Any] | None = None,
) -> float:
    sequence = (
        particle_cloud_profile.get("signed_offset_fraction_sequence")
        if particle_cloud_profile
        else LUMEN_SIGNED_OFFSET_FRACTION_SEQUENCE
    )
    if not isinstance(sequence, (list, tuple)) or not sequence:
        sequence = LUMEN_SIGNED_OFFSET_FRACTION_SEQUENCE
    return float(sequence[int(particle_id) % len(sequence)])


def particle_lumen_binormal_offset_fraction(
    particle_id: int,
    particle_cloud_profile: dict[str, Any] | None = None,
) -> float:
    sequence = (
        particle_cloud_profile.get("binormal_offset_fraction_sequence")
        if particle_cloud_profile
        else LUMEN_BINORMAL_OFFSET_FRACTION_SEQUENCE
    )
    if not isinstance(sequence, (list, tuple)) or not sequence:
        sequence = LUMEN_BINORMAL_OFFSET_FRACTION_SEQUENCE
    return float(sequence[int(particle_id) % len(sequence)])


def particle_lumen_radial_offset_fraction(
    particle_id: int,
    particle_cloud_profile: dict[str, Any] | None = None,
) -> float:
    radial = particle_lumen_signed_offset_fraction(particle_id, particle_cloud_profile)
    binormal = particle_lumen_binormal_offset_fraction(
        particle_id,
        particle_cloud_profile,
    )
    return (radial * radial + binormal * binormal) ** 0.5


def interpolate_endolymph_lumen_half_width_px(
    compartment_profile: dict[str, Any],
    s_norm: float,
) -> float:
    active_edge_ribbon = _active_endolymph_lumen_edge_ribbon(compartment_profile)
    if active_edge_ribbon:
        half_width_samples = active_edge_ribbon.get("half_width_samples", [])
        if isinstance(half_width_samples, list) and half_width_samples:
            return _interpolate_width_px(
                half_width_samples,
                s_norm,
                "centerline_to_boundary_half_width_px",
            )
    envelope = compartment_profile["source_guided_compartment_envelope"]
    samples = envelope["viewer_width_samples"]
    return _interpolate_width_px(
        samples,
        s_norm,
        "endolymphatic_canal_lumen_width_px",
    ) / 2.0


def build_endolymph_lumen_particle_cloud_profile(
    *,
    compartment_profile: dict[str, Any],
    path_id: str,
) -> dict[str, Any]:
    envelope = compartment_profile["source_guided_compartment_envelope"]
    active_edge_ribbon_key = active_endolymph_lumen_edge_ribbon_key(
        compartment_profile
    )
    max_abs_fraction = max(abs(value) for value in LUMEN_SIGNED_OFFSET_FRACTION_SEQUENCE)
    max_radial_fraction = max(
        (
            radial * radial + binormal * binormal
        )
        ** 0.5
        for radial, binormal in zip(
            LUMEN_SIGNED_OFFSET_FRACTION_SEQUENCE,
            LUMEN_BINORMAL_OFFSET_FRACTION_SEQUENCE,
        )
    )
    return {
        "profile_key": f"{path_id}_endolymph_lumen_particle_cloud_profile_v1",
        "status": ENDOLYMPH_LUMEN_PARTICLE_CLOUD_PROFILE_STATUS,
        "path_id": path_id,
        "compartment_profile_key": compartment_profile["compartment_key"],
        "source_guided_compartment_envelope_key": envelope["envelope_key"],
        "active_compartment_key": "endolymphatic_canal_lumen",
        "active_lumen_boundary_key": ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY,
        "active_lumen_edge_ribbon_key": active_edge_ribbon_key,
        "particle_corridor_basis": ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS,
        "boundary_binding_status": ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_BINDING_STATUS,
        "perilymphatic_particle_motion_allowed": False,
        "offset_basis": "local_endolymph_lumen_half_width_px",
        "frame_basis": "source_guided_3d_centerline_cross_section_frame",
        "signed_offset_fraction_sequence": list(LUMEN_SIGNED_OFFSET_FRACTION_SEQUENCE),
        "binormal_offset_fraction_sequence": list(
            LUMEN_BINORMAL_OFFSET_FRACTION_SEQUENCE
        ),
        "max_abs_signed_offset_fraction": round(max_abs_fraction, 6),
        "max_radial_offset_fraction": round(max_radial_fraction, 6),
        "minimum_reserved_lumen_margin_fraction": round(
            1.0 - max_radial_fraction,
            6,
        ),
        "viewer_mapping": (
            "particles are placed in a source-guided 3d centerline cross-section "
            "frame and then projected into the 2d viewers"
        ),
        "runtime_use": (
            "visual particle-cloud placement inside the endolymphatic lumen; "
            "particle offsets are scaled to the active endolymphatic lumen edge "
            "ribbon, not the surrounding perilymphatic sleeve; not Brownian "
            "motion, not a collision solver, not measured lumen radius, and "
            "not a particle-fluid parameter"
        ),
    }


def _zone_anchor_s_norm(zone: dict[str, Any]) -> float:
    s_range = zone.get("s_norm_range", [0.0, 1.0])
    start = float(s_range[0])
    end = float(s_range[1])
    for key in ("anchor_s_norm", "arm_to_utricle_split_s_norm"):
        candidate = zone.get(key)
        if isinstance(candidate, (int, float)) and start <= float(candidate) <= end:
            return float(candidate)
    return start + (end - start) / 2.0


def _local_lumen_shape_hint_from_zone(zone: dict[str, Any]) -> dict[str, Any]:
    style = zone.get("viewer_surface_style", {})
    raw_radius = style.get("endolymph_lumen_radius_px", 1.0)
    if isinstance(raw_radius, (list, tuple)):
        axis_radius = [float(raw_radius[0]), float(raw_radius[1])]
        shape_kind = "elliptic_local_lumen_shape_cue"
    else:
        radius = float(raw_radius)
        axis_radius = [radius, radius]
        shape_kind = "round_local_lumen_shape_cue"
    major_axis = max(axis_radius)
    minor_axis = min(axis_radius)
    radial_axis_scale = axis_radius[0] / max(major_axis, 0.000001)
    binormal_axis_scale = axis_radius[1] / max(major_axis, 0.000001)
    return {
        "shape_key": f"{zone['zone_key']}_endolymph_lumen_shape_hint_v1",
        "shape_kind": shape_kind,
        "source_field": "viewer_surface_style.endolymph_lumen_radius_px",
        "axis_radius_px": [round(axis_radius[0], 6), round(axis_radius[1], 6)],
        "major_axis_radius_px": round(major_axis, 6),
        "minor_axis_radius_px": round(minor_axis, 6),
        "minor_to_major_ratio": round(minor_axis / max(major_axis, 0.000001), 6),
        "radial_axis_scale_fraction": round(radial_axis_scale, 6),
        "binormal_axis_scale_fraction": round(binormal_axis_scale, 6),
        "axis_mapping_policy": (
            "first style axis maps to the local radial normal and second style "
            "axis maps to the local radial binormal for visible particle-cloud "
            "placement inside this source-local lumen zone"
        ),
        "source_value_status": (
            "source-linked viewer lumen shape cue; not a measured radius, not a "
            "CFD parameter, and not a membrane collision surface"
        ),
    }


def _source_surface_axis_hint_from_zone(zone: dict[str, Any]) -> dict[str, Any] | None:
    hint = zone.get("source_surface_axis_hint")
    if not isinstance(hint, dict):
        return None
    return dict(hint)


def _source_surface_evidence_binding_from_zone(
    zone: dict[str, Any],
) -> dict[str, Any] | None:
    binding = zone.get("source_surface_evidence_binding")
    if not isinstance(binding, dict):
        return None
    return dict(binding)


def _active_source_surface_evidence_bindings(
    active_hints: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    return [
        dict(hint["source_surface_evidence_binding"])
        for hint in active_hints
        if isinstance(hint.get("source_surface_evidence_binding"), dict)
    ]


def build_endolymph_lumen_local_surface_frame_hint_profile(
    *,
    local_surface_profile: dict[str, Any],
    path_id: str,
) -> dict[str, Any]:
    hint_records = []
    coverage_fraction = 0.0
    for zone in local_surface_profile.get("local_surface_zones", []):
        s_range = [float(zone["s_norm_range"][0]), float(zone["s_norm_range"][1])]
        coverage_fraction += max(0.0, s_range[1] - s_range[0])
        record = {
            "surface_frame_hint_key": (
                f"{zone['zone_key']}_endolymph_lumen_frame_hint_v1"
            ),
            "zone_key": zone["zone_key"],
            "zone_role": zone["zone_role"],
            "s_norm_range": [round(s_range[0], 6), round(s_range[1], 6)],
            "anchor_s_norm": round(_zone_anchor_s_norm(zone), 6),
            "source_evidence_keys": list(zone.get("source_evidence_keys", [])),
            "compartment_surface_roles": dict(
                zone.get("compartment_surface_roles", {})
            ),
            "viewer_surface_style": dict(zone.get("viewer_surface_style", {})),
            "local_lumen_shape_hint": _local_lumen_shape_hint_from_zone(zone),
            "particle_motion_compartment_key": "endolymphatic_canal_lumen",
            "excluded_particle_compartment_keys": [
                "perilymphatic_space_sleeve",
                "bony_labyrinth_outer_wall",
            ],
            "frame_annotation_policy": (
                "active when frame or particle s_norm falls inside this "
                "source-linked local surface zone"
            ),
            "surface_normal_source_status": (
                "no measured local membrane surface normal is promoted here; "
                "source surface-axis hints can audit or project local frame "
                "agreement but do not become collision surfaces"
            ),
        }
        source_surface_evidence_binding = _source_surface_evidence_binding_from_zone(
            zone
        )
        if source_surface_evidence_binding:
            record["source_surface_evidence_binding"] = (
                source_surface_evidence_binding
            )
        source_axis_hint = _source_surface_axis_hint_from_zone(zone)
        if source_axis_hint:
            record["source_surface_axis_hint"] = source_axis_hint
        for optional_key in (
            "anchor_point_norm",
            "secondary_anchor_point_norm",
            "source_measurement_context_mm",
            "source_surface_summary",
        ):
            if optional_key in zone:
                record[optional_key] = zone[optional_key]
        hint_records.append(record)

    return {
        "profile_key": f"{path_id}_endolymph_lumen_local_surface_frame_hint_profile_v1",
        "status": ENDOLYMPH_LUMEN_LOCAL_SURFACE_FRAME_HINT_PROFILE_STATUS,
        "path_id": path_id,
        "source_local_compartment_surface_profile_key": local_surface_profile[
            "profile_key"
        ],
        "active_particle_compartment_key": "endolymphatic_canal_lumen",
        "linked_context_keys": dict(local_surface_profile.get("linked_context_keys", {})),
        "local_surface_zone_count": len(hint_records),
        "source_surface_axis_hint_count": sum(
            1 for record in hint_records if "source_surface_axis_hint" in record
        ),
        "source_surface_evidence_binding_count": sum(
            1
            for record in hint_records
            if "source_surface_evidence_binding" in record
        ),
        "source_polygon_backed_surface_evidence_count": sum(
            1
            for record in hint_records
            if (
                record.get("source_surface_evidence_binding", {}).get(
                    "source_polygon_topology_backed"
                )
                is True
            )
        ),
        "s_norm_coverage_fraction": round(coverage_fraction, 6),
        "source_keys": list(local_surface_profile.get("source_keys", [])),
        "source_value_status": local_surface_profile.get("source_value_status"),
        "frame_hint_policy": (
            "source-local ampullary/terminal surface zones annotate lumen "
            "frames and particle centers while keeping particle motion confined "
            "to the endolymphatic canal lumen"
        ),
        "local_surface_hint_records": hint_records,
        "runtime_use": (
            "viewer/runtime provenance binding for local lumen surface context; "
            "not a membrane collision surface, not a patient-specific mesh, and "
            "not a new physics parameter"
        ),
    }


def _active_local_surface_hints_for_s_norm(
    hint_records: Sequence[dict[str, Any]],
    s_norm: float,
) -> list[dict[str, Any]]:
    bounded = max(0.0, min(1.0, float(s_norm)))
    active_hints = []
    for hint in hint_records:
        s_range = hint.get("s_norm_range", [0.0, 0.0])
        if not isinstance(s_range, list) or len(s_range) != 2:
            continue
        start = float(s_range[0])
        end = float(s_range[1])
        if start <= bounded <= end:
            active_hints.append(hint)
    return active_hints


def _active_local_lumen_shape_hint(
    active_hints: Sequence[dict[str, Any]],
) -> dict[str, Any] | None:
    if not active_hints:
        return None
    shape_hint = active_hints[0].get("local_lumen_shape_hint")
    return shape_hint if isinstance(shape_hint, dict) else None


def _active_source_surface_axis_hint(
    active_hints: Sequence[dict[str, Any]],
) -> dict[str, Any] | None:
    for hint in active_hints:
        axis_hint = hint.get("source_surface_axis_hint")
        if isinstance(axis_hint, dict):
            return axis_hint
    return None


def _project_axis_from_tangent_angle(
    *,
    tangent: Sequence[float],
    radial_normal: Sequence[float],
    angle_deg: float,
) -> tuple[float, float, float]:
    angle = radians(float(angle_deg))
    tangent_unit = _normalize(tangent)
    radial_unit = _normalize(radial_normal)
    return _normalize(
        tuple(
            tangent_unit[index] * cos(angle) + radial_unit[index] * sin(angle)
            for index in range(3)
        )
    )


def _source_surface_axis_alignment_record(
    *,
    axis_hint: dict[str, Any] | None,
    tangent: Sequence[float],
    radial_normal: Sequence[float],
    radial_binormal: Sequence[float],
) -> dict[str, Any] | None:
    if not axis_hint:
        return None

    hint_kind = axis_hint.get("axis_hint_kind")
    if hint_kind == "direct_sign_invariant_vector_agreement":
        source_radial = axis_hint.get("source_radial_axis_unit")
        source_binormal = axis_hint.get("source_binormal_axis_unit")
        if not (
            isinstance(source_radial, list)
            and len(source_radial) == 3
            and isinstance(source_binormal, list)
            and len(source_binormal) == 3
        ):
            return {
                "axis_hint_key": axis_hint.get("axis_hint_key"),
                "alignment_kind": "direct_sign_invariant_vector_agreement",
                "alignment_status": "source_surface_axis_hint_incomplete",
            }
        radial_angle = _angle_degrees(
            radial_normal,
            source_radial,
            sign_invariant=True,
        )
        binormal_angle = _angle_degrees(
            radial_binormal,
            source_binormal,
            sign_invariant=True,
        )
        max_angle = max(radial_angle, binormal_angle)
        alignment_record = {
            "axis_hint_key": axis_hint.get("axis_hint_key"),
            "source_alignment_key": axis_hint.get("source_alignment_key"),
            "alignment_kind": "direct_sign_invariant_vector_agreement",
            "coordinate_system": axis_hint.get("coordinate_system"),
            "radial_to_source_radial_sign_invariant_angle_deg": radial_angle,
            "binormal_to_source_binormal_sign_invariant_angle_deg": (
                binormal_angle
            ),
            "max_sign_invariant_axis_angle_deg": round(max_angle, 6),
            "alignment_status": (
                "source_surface_axis_agrees_with_cross_section_frame"
                if max_angle <= 5.0
                else "source_surface_axis_local_tangent_deviation_recorded"
            ),
            "axis_value_boundary": axis_hint.get("axis_value_boundary"),
        }
        source_surface_normal = axis_hint.get(
            "source_surface_normal_candidate_unit_reid_viewer"
        )
        if isinstance(source_surface_normal, list) and len(source_surface_normal) == 3:
            normal_angle = _angle_degrees(
                tangent,
                source_surface_normal,
                sign_invariant=True,
            )
            alignment_record.update(
                {
                    "source_surface_normal_candidate_key": axis_hint.get(
                        "source_surface_normal_candidate_key"
                    ),
                    "source_surface_normal_candidate_unit_reid_viewer": (
                        source_surface_normal
                    ),
                    "source_surface_normal_to_tangent_sign_invariant_angle_deg": (
                        normal_angle
                    ),
                    "source_surface_normal_candidate_status": axis_hint.get(
                        "source_surface_normal_candidate_status"
                    ),
                    "source_surface_normal_boundary": axis_hint.get(
                        "source_surface_normal_boundary"
                    ),
                    "surface_normal_bridge_status": (
                        "source_cupula_plane_normal_candidate_agrees_with_cross_section_tangent"
                        if normal_angle <= 5.0
                        else "source_cupula_plane_normal_candidate_deviates_from_cross_section_tangent"
                    ),
                }
            )
        return alignment_record

    if hint_kind == "target_contact_angle_projection":
        angle = float(axis_hint.get("target_contact_angle_deg", 0.0))
        projected_axis = _project_axis_from_tangent_angle(
            tangent=tangent,
            radial_normal=radial_normal,
            angle_deg=angle,
        )
        alignment_record = {
            "axis_hint_key": axis_hint.get("axis_hint_key"),
            "source_contact_frame_key": axis_hint.get("source_contact_frame_key"),
            "alignment_kind": "target_contact_angle_projection",
            "coordinate_system": axis_hint.get("coordinate_system"),
            "target_s_norm": axis_hint.get("target_s_norm"),
            "target_contact_angle_deg": round(angle, 6),
            "projected_surface_axis_norm": _round_vector(projected_axis),
            "projected_axis_to_tangent_angle_deg": _angle_degrees(
                projected_axis,
                tangent,
            ),
            "projected_axis_to_radial_normal_angle_deg": _angle_degrees(
                projected_axis,
                radial_normal,
                sign_invariant=True,
            ),
            "alignment_status": "source_contact_angle_projected_on_current_frame",
            "source_coordinate_boundary": axis_hint.get(
                "source_coordinate_boundary"
            ),
        }
        normal_angle = axis_hint.get(
            "source_surface_normal_to_contact_axis_angle_deg"
        )
        if normal_angle is not None:
            normal_angle_float = float(normal_angle)
            alignment_record.update(
                {
                    "source_surface_normal_candidate_key": axis_hint.get(
                        "source_surface_normal_candidate_key"
                    ),
                    "source_surface_normal_candidate_unit_ras": axis_hint.get(
                        "source_surface_normal_candidate_unit_ras"
                    ),
                    "source_surface_normal_polygon_count": axis_hint.get(
                        "source_surface_normal_polygon_count"
                    ),
                    "source_surface_normal_to_contact_axis_angle_deg": round(
                        normal_angle_float,
                        6,
                    ),
                    "source_surface_normal_contact_axis_dot": axis_hint.get(
                        "source_surface_normal_contact_axis_dot"
                    ),
                    "source_surface_normal_candidate_status": axis_hint.get(
                        "source_surface_normal_candidate_status"
                    ),
                    "source_surface_normal_boundary": axis_hint.get(
                        "source_surface_normal_boundary"
                    ),
                    "surface_normal_bridge_status": (
                        "source_polygon_normal_candidate_supports_contact_axis_projection"
                        if normal_angle_float <= 5.0
                        else "source_polygon_normal_candidate_deviates_from_contact_axis_projection"
                    ),
                }
            )
        return alignment_record

    return {
        "axis_hint_key": axis_hint.get("axis_hint_key"),
        "alignment_kind": str(hint_kind or "unknown_source_surface_axis_hint"),
        "alignment_status": "source_surface_axis_hint_not_applied",
    }


def _interpolate_centerline_point_and_tangent(
    source_centerline: Sequence[dict[str, Any]],
    s_norm: float,
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    bounded = max(0.0, min(1.0, float(s_norm)))
    for left, right in zip(source_centerline, source_centerline[1:]):
        left_s = float(left["s_norm"])
        right_s = float(right["s_norm"])
        if left_s <= bounded <= right_s:
            local = (bounded - left_s) / max(right_s - left_s, 0.000001)
            point = tuple(
                float(left[f"{axis}_norm"])
                + (float(right[f"{axis}_norm"]) - float(left[f"{axis}_norm"]))
                * local
                for axis in ("x", "y", "z")
            )
            tangent = _normalize(
                tuple(
                    float(right[f"{axis}_norm"]) - float(left[f"{axis}_norm"])
                    for axis in ("x", "y", "z")
                )
            )
            return point, tangent
    previous = source_centerline[-2]
    last = source_centerline[-1]
    point = tuple(float(last[f"{axis}_norm"]) for axis in ("x", "y", "z"))
    tangent = _normalize(
        tuple(
            float(last[f"{axis}_norm"]) - float(previous[f"{axis}_norm"])
            for axis in ("x", "y", "z")
        )
    )
    return point, tangent


def _centerline_point_tuple(record: dict[str, Any]) -> tuple[float, float, float]:
    return tuple(float(record[f"{axis}_norm"]) for axis in ("x", "y", "z"))  # type: ignore[return-value]


def _segment_tangent(
    source_centerline: Sequence[dict[str, Any]],
    left_index: int,
    right_index: int,
) -> tuple[float, float, float]:
    left = _centerline_point_tuple(source_centerline[left_index])
    right = _centerline_point_tuple(source_centerline[right_index])
    return _normalize(_subtract(right, left))


def _source_centerline_curvature_frame_candidate(
    *,
    source_centerline: Sequence[dict[str, Any]],
    s_norm: float,
    tangent: Sequence[float],
    orientation_radial_normal: Sequence[float],
    orientation_radial_binormal: Sequence[float],
) -> dict[str, Any]:
    if len(source_centerline) < 3:
        return {
            "candidate_status": "source_centerline_curvature_frame_unavailable",
            "source_value_boundary": (
                "source centerline curvature frame candidate unavailable; not a "
                "membrane surface normal, not a collision normal, and not a "
                "physics parameter"
            ),
        }
    nearest_index = min(
        range(len(source_centerline)),
        key=lambda index: abs(float(source_centerline[index]["s_norm"]) - s_norm),
    )
    if nearest_index <= 0:
        before_index, middle_index, after_index = 0, 1, 2
        tangent_before = _segment_tangent(source_centerline, 0, 1)
        tangent_after = _segment_tangent(source_centerline, 1, 2)
    elif nearest_index >= len(source_centerline) - 1:
        before_index = len(source_centerline) - 3
        middle_index = len(source_centerline) - 2
        after_index = len(source_centerline) - 1
        tangent_before = _segment_tangent(
            source_centerline,
            before_index,
            middle_index,
        )
        tangent_after = _segment_tangent(
            source_centerline,
            middle_index,
            after_index,
        )
    else:
        before_index = nearest_index - 1
        middle_index = nearest_index
        after_index = nearest_index + 1
        tangent_before = _segment_tangent(
            source_centerline,
            before_index,
            middle_index,
        )
        tangent_after = _segment_tangent(
            source_centerline,
            middle_index,
            after_index,
        )
    tangent_unit = _normalize(tangent)
    tangent_change = _subtract(tangent_after, tangent_before)
    tangent_component = _scale(tangent_unit, _dot(tangent_change, tangent_unit))
    curvature_vector = _subtract(tangent_change, tangent_component)
    curvature_norm = _vector_length(curvature_vector)
    tangent_change_angle = _angle_degrees(tangent_before, tangent_after)
    if curvature_norm <= 0.00001 or tangent_change_angle < 0.01:
        return {
            "candidate_key": "source_centerline_curvature_local_frame_candidate_v1",
            "nearest_source_point_index": nearest_index,
            "neighbor_source_point_indices": [
                before_index,
                middle_index,
                after_index,
            ],
            "nearest_s_norm": round(float(source_centerline[nearest_index]["s_norm"]), 6),
            "tangent_change_angle_deg": tangent_change_angle,
            "curvature_vector_norm": round(curvature_norm, 6),
            "candidate_status": "source_centerline_curvature_frame_unresolved",
            "source_value_boundary": (
                "source centerline curvature frame candidate too weak at this "
                "sample; not a membrane surface normal, not a collision normal, "
                "and not a physics parameter"
            ),
        }
    curvature_normal = _normalize(curvature_vector)
    if _dot(curvature_normal, orientation_radial_normal) < 0.0:
        curvature_normal = _scale(curvature_normal, -1.0)
    curvature_binormal = _normalize(_cross(tangent_unit, curvature_normal))
    if _dot(curvature_binormal, orientation_radial_binormal) < 0.0:
        curvature_binormal = _scale(curvature_binormal, -1.0)
        curvature_normal = _scale(curvature_normal, -1.0)
    return {
        "candidate_key": "source_centerline_curvature_local_frame_candidate_v1",
        "candidate_kind": "neighboring_source_centerline_tangent_change_frame",
        "nearest_source_point_index": nearest_index,
        "neighbor_source_point_indices": [before_index, middle_index, after_index],
        "nearest_s_norm": round(float(source_centerline[nearest_index]["s_norm"]), 6),
        "curvature_normal_candidate_norm": _round_vector(curvature_normal),
        "curvature_binormal_candidate_norm": _round_vector(curvature_binormal),
        "tangent_change_angle_deg": tangent_change_angle,
        "curvature_vector_norm": round(curvature_norm, 6),
        "curvature_normal_to_orientation_radial_angle_deg": _angle_degrees(
            curvature_normal,
            orientation_radial_normal,
            sign_invariant=True,
        ),
        "curvature_binormal_to_orientation_binormal_angle_deg": _angle_degrees(
            curvature_binormal,
            orientation_radial_binormal,
            sign_invariant=True,
        ),
        "candidate_status": "source_centerline_curvature_frame_ready",
        "source_value_boundary": (
            "source centerline curvature-derived local frame candidate; not a "
            "decoded membrane surface normal, not a collision normal, and not a "
            "physics parameter"
        ),
    }


def _cross_section_frame_for_tangent(
    tangent: Sequence[float],
    reference_normal: Sequence[float] | None = None,
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    reference = _normalize(reference_normal or (0.0, 0.0, 1.0))
    if abs(sum(float(tangent[index]) * reference[index] for index in range(3))) > 0.92:
        reference = (0.0, 1.0, 0.0)
    radial_normal = _normalize(_cross(reference, tangent))
    radial_binormal = _normalize(_cross(tangent, radial_normal))
    return radial_normal, radial_binormal


def build_endolymph_lumen_cross_section_frame_profile(
    *,
    source_centerline: Sequence[dict[str, Any]],
    compartment_profile: dict[str, Any],
    path_id: str,
    source_orientation_anchor: dict[str, Any] | None = None,
    local_surface_frame_hint_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    records = []
    active_edge_ribbon_key = active_endolymph_lumen_edge_ribbon_key(
        compartment_profile
    )
    reference_normal = (
        source_orientation_anchor.get("unit_normal_reid_xyz")
        if source_orientation_anchor
        else None
    )
    local_surface_hint_records = (
        local_surface_frame_hint_profile.get("local_surface_hint_records", [])
        if local_surface_frame_hint_profile
        else []
    )
    for point in source_centerline:
        s_norm = float(point["s_norm"])
        center, tangent = _interpolate_centerline_point_and_tangent(
            source_centerline,
            s_norm,
        )
        orientation_radial_normal, orientation_radial_binormal = (
            _cross_section_frame_for_tangent(
                tangent,
                reference_normal,
            )
        )
        active_hints = _active_local_surface_hints_for_s_norm(
            local_surface_hint_records,
            s_norm,
        )
        curvature_frame = _source_centerline_curvature_frame_candidate(
            source_centerline=source_centerline,
            s_norm=s_norm,
            tangent=tangent,
            orientation_radial_normal=orientation_radial_normal,
            orientation_radial_binormal=orientation_radial_binormal,
        )
        use_curvature_frame = (
            not active_hints
            and curvature_frame.get("candidate_status")
            == "source_centerline_curvature_frame_ready"
        )
        radial_normal = (
            tuple(
                float(value)
                for value in curvature_frame["curvature_normal_candidate_norm"]
            )
            if use_curvature_frame
            else orientation_radial_normal
        )
        radial_binormal = (
            tuple(
                float(value)
                for value in curvature_frame["curvature_binormal_candidate_norm"]
            )
            if use_curvature_frame
            else orientation_radial_binormal
        )
        active_shape_hint = _active_local_lumen_shape_hint(active_hints)
        active_axis_hint = _active_source_surface_axis_hint(active_hints)
        active_evidence_bindings = _active_source_surface_evidence_bindings(
            active_hints
        )
        surface_axis_alignment = _source_surface_axis_alignment_record(
            axis_hint=active_axis_hint,
            tangent=tangent,
            radial_normal=radial_normal,
            radial_binormal=radial_binormal,
        )
        records.append(
            {
                "s_norm": round(s_norm, 6),
                "center_norm": _round_vector(center),
                "tangent_norm": _round_vector(tangent),
                "radial_normal_norm": _round_vector(radial_normal),
                "radial_binormal_norm": _round_vector(radial_binormal),
                "orientation_radial_normal_norm": _round_vector(
                    orientation_radial_normal
                ),
                "orientation_radial_binormal_norm": _round_vector(
                    orientation_radial_binormal
                ),
                "source_centerline_curvature_frame": curvature_frame,
                "frame_basis_kind": (
                    "source_centerline_curvature_local_frame"
                    if use_curvature_frame
                    else "orientation_anchor_surface_hint_frame"
                ),
                "endolymph_lumen_half_width_px": round(
                    interpolate_endolymph_lumen_half_width_px(
                        compartment_profile,
                        s_norm,
                    ),
                    6,
                ),
                "local_surface_hint_keys": [
                    hint["surface_frame_hint_key"] for hint in active_hints
                ],
                "local_surface_zone_keys": [
                    hint["zone_key"] for hint in active_hints
                ],
                "local_surface_hint_roles": [
                    hint["zone_role"] for hint in active_hints
                ],
                "local_surface_hint_count": len(active_hints),
                "local_surface_evidence_binding_keys": [
                    binding["binding_key"] for binding in active_evidence_bindings
                ],
                "local_surface_evidence_binding_statuses": [
                    binding["binding_status"] for binding in active_evidence_bindings
                ],
                "source_polygon_surface_evidence_bound": any(
                    binding.get("source_polygon_topology_backed") is True
                    for binding in active_evidence_bindings
                ),
                "local_lumen_shape_hint": active_shape_hint,
                "local_lumen_shape_applied": active_shape_hint is not None,
                "local_surface_axis_hint": active_axis_hint,
                "local_surface_axis_alignment": surface_axis_alignment,
                "local_surface_axis_alignment_status": (
                    surface_axis_alignment["alignment_status"]
                    if surface_axis_alignment
                    else "no_source_surface_axis_hint"
                ),
                "surface_context_status": (
                    "source_local_surface_zone_active"
                    if active_hints
                    else "central_duct_no_local_surface_zone"
                ),
            }
        )
    return {
        "profile_key": f"{path_id}_endolymph_lumen_cross_section_frame_profile_v1",
        "status": ENDOLYMPH_LUMEN_CROSS_SECTION_FRAME_PROFILE_STATUS,
        "path_id": path_id,
        "compartment_profile_key": compartment_profile["compartment_key"],
        "source_guided_compartment_envelope_key": (
            compartment_profile["source_guided_compartment_envelope"]["envelope_key"]
        ),
        "active_lumen_boundary_key": ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY,
        "active_lumen_edge_ribbon_key": active_edge_ribbon_key,
        "endolymph_lumen_half_width_basis": (
            ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS
        ),
        "source_orientation_anchor_key": (
            source_orientation_anchor.get("anchor_key")
            if source_orientation_anchor
            else "deterministic_fallback_reference"
        ),
        "source_orientation_anchor_unit_normal_reid_xyz": (
            _round_vector(source_orientation_anchor["unit_normal_reid_xyz"])
            if source_orientation_anchor
            else None
        ),
        "local_surface_frame_hint_profile_key": (
            local_surface_frame_hint_profile.get("profile_key")
            if local_surface_frame_hint_profile
            else None
        ),
        "local_surface_zone_hint_count": len(local_surface_hint_records),
        "source_surface_axis_hint_count": sum(
            1
            for record in local_surface_hint_records
            if "source_surface_axis_hint" in record
        ),
        "source_surface_evidence_binding_count": sum(
            1
            for record in local_surface_hint_records
            if "source_surface_evidence_binding" in record
        ),
        "source_polygon_backed_surface_evidence_count": sum(
            1
            for record in local_surface_hint_records
            if (
                record.get("source_surface_evidence_binding", {}).get(
                    "source_polygon_topology_backed"
                )
                is True
            )
        ),
        "local_surface_hint_records": list(local_surface_hint_records),
        "source_centerline_point_count": len(source_centerline),
        "source_centerline_curvature_frame_candidate_count": sum(
            1
            for record in records
            if record["source_centerline_curvature_frame"].get("candidate_status")
            == "source_centerline_curvature_frame_ready"
        ),
        "source_centerline_curvature_frame_used_count": sum(
            1
            for record in records
            if record["frame_basis_kind"] == "source_centerline_curvature_local_frame"
        ),
        "frame_basis_policy": (
            "source-guided centerline tangent with Della-Santina Reid-frame "
            "orientation normal as the endpoint/local-surface reference; central "
            "duct frames without active local surface zones use source-centerline "
            "curvature normal candidates when resolved. Source surface-axis "
            "hints can audit direct frame agreement or project a source contact "
            "angle, but this is not a decoded membrane surface normal or "
            "collision surface"
        ),
        "frame_records": records,
        "runtime_use": (
            "viewer cross-section frame for placing visible particles inside "
            "the endolymph lumen; not a collision surface, not patient-specific "
            "segmentation, and not a fluid parameter"
        ),
    }


def build_endolymph_lumen_particle_cloud_frames(
    *,
    frames: Sequence[dict[str, Any]],
    source_centerline: Sequence[dict[str, Any]],
    compartment_profile: dict[str, Any],
    particle_cloud_profile: dict[str, Any],
    cross_section_frame_profile: dict[str, Any],
    path_id: str,
) -> dict[str, Any]:
    cloud_frames = []
    active_edge_ribbon_key = active_endolymph_lumen_edge_ribbon_key(
        compartment_profile
    )
    min_margin_fraction: float | None = None
    reference_normal = cross_section_frame_profile.get(
        "source_orientation_anchor_unit_normal_reid_xyz"
    )
    local_surface_hint_records = cross_section_frame_profile.get(
        "local_surface_hint_records",
        [],
    )
    total_surface_hint_particle_count = 0
    total_curvature_frame_particle_count = 0
    for frame in frames:
        particle_cloud_tracks = []
        frame_hint_counts: dict[str, int] = {}
        frame_surface_hint_particle_count = 0
        frame_shape_scaled_particle_count = 0
        frame_curvature_particle_count = 0
        for particle in frame.get("particle_tracks", []):
            particle_id = int(particle["particle_id"])
            s_norm = float(particle["position_norm"])
            center, tangent = _interpolate_centerline_point_and_tangent(
                source_centerline,
                s_norm,
            )
            orientation_radial_normal, orientation_radial_binormal = (
                _cross_section_frame_for_tangent(
                    tangent,
                    reference_normal,
                )
            )
            active_hints = _active_local_surface_hints_for_s_norm(
                local_surface_hint_records,
                s_norm,
            )
            curvature_frame = _source_centerline_curvature_frame_candidate(
                source_centerline=source_centerline,
                s_norm=s_norm,
                tangent=tangent,
                orientation_radial_normal=orientation_radial_normal,
                orientation_radial_binormal=orientation_radial_binormal,
            )
            use_curvature_frame = (
                not active_hints
                and curvature_frame.get("candidate_status")
                == "source_centerline_curvature_frame_ready"
            )
            radial_normal = (
                tuple(
                    float(value)
                    for value in curvature_frame["curvature_normal_candidate_norm"]
                )
                if use_curvature_frame
                else orientation_radial_normal
            )
            radial_binormal = (
                tuple(
                    float(value)
                    for value in curvature_frame["curvature_binormal_candidate_norm"]
                )
                if use_curvature_frame
                else orientation_radial_binormal
            )
            radial_fraction = particle_lumen_signed_offset_fraction(
                particle_id,
                particle_cloud_profile,
            )
            binormal_fraction = particle_lumen_binormal_offset_fraction(
                particle_id,
                particle_cloud_profile,
            )
            active_shape_hint = _active_local_lumen_shape_hint(active_hints)
            active_axis_hint = _active_source_surface_axis_hint(active_hints)
            active_evidence_bindings = _active_source_surface_evidence_bindings(
                active_hints
            )
            surface_axis_alignment = _source_surface_axis_alignment_record(
                axis_hint=active_axis_hint,
                tangent=tangent,
                radial_normal=radial_normal,
                radial_binormal=radial_binormal,
            )
            radial_axis_scale = (
                float(active_shape_hint["radial_axis_scale_fraction"])
                if active_shape_hint
                else 1.0
            )
            binormal_axis_scale = (
                float(active_shape_hint["binormal_axis_scale_fraction"])
                if active_shape_hint
                else 1.0
            )
            shape_scaled_radial_fraction = radial_fraction * radial_axis_scale
            shape_scaled_binormal_fraction = binormal_fraction * binormal_axis_scale
            radial_distance_fraction = (
                radial_fraction * radial_fraction
                + binormal_fraction * binormal_fraction
            ) ** 0.5
            local_shape_normalized_distance_fraction = (
                (
                    (shape_scaled_radial_fraction / max(radial_axis_scale, 0.000001))
                    ** 2
                )
                + (
                    (
                        shape_scaled_binormal_fraction
                        / max(binormal_axis_scale, 0.000001)
                    )
                    ** 2
                )
            ) ** 0.5
            lumen_half_width = interpolate_endolymph_lumen_half_width_px(
                compartment_profile,
                s_norm,
            )
            margin_fraction = 1.0 - radial_distance_fraction
            local_shape_margin_fraction = (
                1.0 - local_shape_normalized_distance_fraction
            )
            min_margin_fraction = (
                margin_fraction
                if min_margin_fraction is None
                else min(min_margin_fraction, margin_fraction)
            )
            scale = 0.012
            particle_center = tuple(
                center[index]
                + radial_normal[index] * shape_scaled_radial_fraction * scale
                + radial_binormal[index] * shape_scaled_binormal_fraction * scale
                for index in range(3)
            )
            if active_hints:
                frame_surface_hint_particle_count += 1
                total_surface_hint_particle_count += 1
            if active_shape_hint:
                frame_shape_scaled_particle_count += 1
            if use_curvature_frame:
                frame_curvature_particle_count += 1
                total_curvature_frame_particle_count += 1
            for hint in active_hints:
                zone_key = str(hint["zone_key"])
                frame_hint_counts[zone_key] = frame_hint_counts.get(zone_key, 0) + 1
            particle_cloud_tracks.append(
                {
                    "particle_id": particle_id,
                    "position_norm": round(s_norm, 6),
                    "center_norm": _round_vector(particle_center),
                    "centerline_norm": _round_vector(center),
                    "radial_offset_fraction": round(radial_fraction, 6),
                    "binormal_offset_fraction": round(binormal_fraction, 6),
                    "shape_scaled_radial_offset_fraction": round(
                        shape_scaled_radial_fraction,
                        6,
                    ),
                    "shape_scaled_binormal_offset_fraction": round(
                        shape_scaled_binormal_fraction,
                        6,
                    ),
                    "radial_distance_fraction": round(radial_distance_fraction, 6),
                    "local_lumen_shape_normalized_distance_fraction": round(
                        local_shape_normalized_distance_fraction,
                        6,
                    ),
                    "local_lumen_shape_margin_fraction": round(
                        local_shape_margin_fraction,
                        6,
                    ),
                    "local_endolymph_lumen_half_width_px": round(
                        lumen_half_width,
                        6,
                    ),
                    "local_endolymph_lumen_half_width_basis": (
                        ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS
                    ),
                    "particle_corridor_boundary_key": (
                        ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY
                    ),
                    "active_lumen_edge_ribbon_key": active_edge_ribbon_key,
                    "lumen_margin_fraction": round(margin_fraction, 6),
                    "local_lumen_shape_applied": active_shape_hint is not None,
                    "local_lumen_shape_context_key": (
                        active_shape_hint["shape_key"] if active_shape_hint else None
                    ),
                    "local_lumen_shape_axis_radius_px": (
                        active_shape_hint["axis_radius_px"]
                        if active_shape_hint
                        else None
                    ),
                    "local_lumen_shape_axis_scale_fraction": [
                        round(radial_axis_scale, 6),
                        round(binormal_axis_scale, 6),
                    ],
                    "frame_basis_kind": (
                        "source_centerline_curvature_local_frame"
                        if use_curvature_frame
                        else "orientation_anchor_surface_hint_frame"
                    ),
                    "source_centerline_curvature_frame_status": (
                        curvature_frame.get("candidate_status")
                    ),
                    "source_centerline_curvature_tangent_change_angle_deg": (
                        curvature_frame.get("tangent_change_angle_deg")
                    ),
                    "local_surface_hint_keys": [
                        hint["surface_frame_hint_key"] for hint in active_hints
                    ],
                    "local_surface_zone_keys": [
                        hint["zone_key"] for hint in active_hints
                    ],
                    "local_surface_evidence_binding_keys": [
                        binding["binding_key"] for binding in active_evidence_bindings
                    ],
                    "local_surface_evidence_binding_statuses": [
                        binding["binding_status"]
                        for binding in active_evidence_bindings
                    ],
                    "source_polygon_surface_evidence_bound": any(
                        binding.get("source_polygon_topology_backed") is True
                        for binding in active_evidence_bindings
                    ),
                    "local_surface_axis_hint_key": (
                        active_axis_hint["axis_hint_key"]
                        if active_axis_hint
                        else None
                    ),
                    "local_surface_axis_alignment_status": (
                        surface_axis_alignment["alignment_status"]
                        if surface_axis_alignment
                        else "no_source_surface_axis_hint"
                    ),
                    "local_surface_axis_alignment": surface_axis_alignment,
                }
            )
        cloud_frames.append(
            {
                "step_index": frame.get("step_index"),
                "phase_label": frame.get("phase_label"),
                "local_surface_hint_particle_count": (
                    frame_surface_hint_particle_count
                ),
                "local_lumen_shape_scaled_particle_count": (
                    frame_shape_scaled_particle_count
                ),
                "source_centerline_curvature_frame_particle_count": (
                    frame_curvature_particle_count
                ),
                "local_surface_hint_counts": dict(sorted(frame_hint_counts.items())),
                "particle_cloud_tracks": particle_cloud_tracks,
            }
        )
    return {
        "cloud_frames_key": f"{path_id}_endolymph_lumen_particle_cloud_frames_v1",
        "status": ENDOLYMPH_LUMEN_PARTICLE_CLOUD_FRAMES_STATUS,
        "path_id": path_id,
        "particle_cloud_profile_key": particle_cloud_profile["profile_key"],
        "cross_section_frame_profile_key": cross_section_frame_profile["profile_key"],
        "active_lumen_boundary_key": ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY,
        "active_lumen_edge_ribbon_key": active_edge_ribbon_key,
        "particle_corridor_basis": ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS,
        "particle_corridor_boundary_key": ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY,
        "perilymphatic_particle_motion_allowed": False,
        "local_surface_frame_hint_profile_key": cross_section_frame_profile.get(
            "local_surface_frame_hint_profile_key"
        ),
        "frame_count": len(cloud_frames),
        "particle_count_per_frame": len(cloud_frames[0]["particle_cloud_tracks"])
        if cloud_frames
        else 0,
        "min_lumen_margin_fraction": round(min_margin_fraction or 0.0, 6),
        "local_surface_hint_particle_count_total": total_surface_hint_particle_count,
        "local_lumen_shape_scaled_particle_count_total": (
            total_surface_hint_particle_count
        ),
        "source_centerline_curvature_frame_particle_count_total": (
            total_curvature_frame_particle_count
        ),
        "source_surface_axis_hint_particle_count_total": sum(
            1
            for frame in cloud_frames
            for track in frame["particle_cloud_tracks"]
            if track.get("local_surface_axis_hint_key")
        ),
        "source_surface_evidence_bound_particle_count_total": sum(
            1
            for frame in cloud_frames
            for track in frame["particle_cloud_tracks"]
            if track.get("local_surface_evidence_binding_keys")
        ),
        "source_polygon_surface_evidence_bound_particle_count_total": sum(
            1
            for frame in cloud_frames
            for track in frame["particle_cloud_tracks"]
            if track.get("source_polygon_surface_evidence_bound") is True
        ),
        "local_lumen_shape_scaling_policy": (
            "when a particle center is inside a source-local ampullary or "
            "terminal surface zone, the visible 3d offset is scaled by that "
            "zone's endolymph_lumen_radius_px shape cue; this changes viewer "
            "cloud placement only and does not promote the cue to measured "
            "radius or physics input"
        ),
        "local_surface_hint_track_policy": (
            "each visible particle center carries active source-local surface "
            "zone keys when its s_norm lies in an ampullary or terminal lumen "
            "surface context"
        ),
        "source_surface_axis_track_policy": (
            "when a source-local surface zone includes an axis hint, each "
            "visible particle center carries the direct axis-agreement or "
            "source-contact-angle projection status; this is provenance for "
            "anatomical orientation, not a membrane collision normal"
        ),
        "coordinate_policy": (
            "particle centers are computed in source-guided normalized 3d "
            "centerline coordinates, scaled to the active endolymphatic lumen "
            "edge ribbon, then projected by the viewers"
        ),
        "frames": cloud_frames,
    }


def build_endolymph_lumen_local_shape_containment_audit(
    *,
    cloud_frames_payload: dict[str, Any],
    path_id: str,
) -> dict[str, Any]:
    frame_records = []
    total_checked = 0
    escaped_count = 0
    min_margin_fraction: float | None = None
    max_normalized_distance_fraction = 0.0

    for frame in cloud_frames_payload.get("frames", []):
        frame_checked = 0
        frame_escaped = 0
        frame_min_margin: float | None = None
        frame_max_normalized_distance = 0.0
        for track in frame.get("particle_cloud_tracks", []):
            if track.get("local_lumen_shape_applied") is not True:
                continue
            normalized_distance = float(
                track["local_lumen_shape_normalized_distance_fraction"]
            )
            margin = 1.0 - normalized_distance
            frame_checked += 1
            total_checked += 1
            if normalized_distance > 1.0:
                frame_escaped += 1
                escaped_count += 1
            frame_min_margin = (
                margin if frame_min_margin is None else min(frame_min_margin, margin)
            )
            frame_max_normalized_distance = max(
                frame_max_normalized_distance,
                normalized_distance,
            )
            min_margin_fraction = (
                margin
                if min_margin_fraction is None
                else min(min_margin_fraction, margin)
            )
            max_normalized_distance_fraction = max(
                max_normalized_distance_fraction,
                normalized_distance,
            )
        frame_records.append(
            {
                "step_index": frame.get("step_index"),
                "phase_label": frame.get("phase_label"),
                "shape_scaled_particle_center_count": frame_checked,
                "escaped_shape_scaled_particle_center_count": frame_escaped,
                "all_shape_scaled_particle_centers_within_local_lumen_shape": (
                    frame_escaped == 0
                ),
                "max_local_lumen_shape_normalized_distance_fraction": round(
                    frame_max_normalized_distance,
                    6,
                ),
                "min_local_lumen_shape_margin_fraction": round(
                    frame_min_margin or 0.0,
                    6,
                ),
                "local_surface_hint_counts": dict(
                    frame.get("local_surface_hint_counts", {})
                ),
            }
        )

    return {
        "audit_key": f"{path_id}_endolymph_lumen_local_shape_containment_audit_v1",
        "status": ENDOLYMPH_LUMEN_LOCAL_SHAPE_CONTAINMENT_AUDIT_STATUS,
        "path_id": path_id,
        "cloud_frames_key": cloud_frames_payload["cloud_frames_key"],
        "local_surface_frame_hint_profile_key": cloud_frames_payload[
            "local_surface_frame_hint_profile_key"
        ],
        "audited_compartment_key": "endolymphatic_canal_lumen",
        "containment_scope": (
            "shape_scaled_particle_center_inside_source_local_endolymph_lumen_ellipse"
        ),
        "shape_normalization_policy": (
            "shape-scaled local radial/binormal offsets are divided by the "
            "source-local lumen shape axis scale fractions before containment "
            "is evaluated"
        ),
        "shape_value_boundary": (
            "source-local viewer lumen shape cue only; not a measured radius, "
            "not a membrane collision surface, and not a physics parameter"
        ),
        "frame_count": len(frame_records),
        "total_shape_scaled_particle_centers_checked": total_checked,
        "escaped_shape_scaled_particle_center_count": escaped_count,
        "all_shape_scaled_particle_centers_within_local_lumen_shape": (
            escaped_count == 0
        ),
        "max_local_lumen_shape_normalized_distance_fraction": round(
            max_normalized_distance_fraction,
            6,
        ),
        "min_local_lumen_shape_margin_fraction": round(
            min_margin_fraction or 0.0,
            6,
        ),
        "frame_shape_audit_records": frame_records,
        "runtime_use": (
            "nonclinical viewer geometry audit for source-local endolymph "
            "lumen shape placement; not a solver collision test, not a patient "
            "segmentation, and not clinical validation"
        ),
    }


def build_endolymph_lumen_particle_containment_audit(
    *,
    frames: Sequence[dict[str, Any]],
    compartment_profile: dict[str, Any],
    path_id: str,
    particle_cloud_profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Verify rendered particle centers stay inside the endolymph lumen cue.

    The current viewers place particle centers at each particle's
    `position_norm` and apply a deterministic signed offset inside the local
    source-linked endolymph lumen half-width. This audit intentionally does not
    treat the drawn dot radius as biological particle radius because the viewer
    dots are an ensemble/clump symbol.
    """

    envelope = compartment_profile["source_guided_compartment_envelope"]
    active_edge_ribbon_key = active_endolymph_lumen_edge_ribbon_key(
        compartment_profile
    )
    active_cloud_profile = particle_cloud_profile or (
        build_endolymph_lumen_particle_cloud_profile(
            compartment_profile=compartment_profile,
            path_id=path_id,
        )
    )
    frame_records: list[dict[str, Any]] = []
    total_checked = 0
    escaped_count = 0
    min_half_width_px: float | None = None
    min_center_margin_px: float | None = None

    for frame in frames:
        particle_tracks = frame.get("particle_tracks", [])
        frame_escape_count = 0
        frame_min_half_width: float | None = None
        frame_min_margin: float | None = None
        for particle in particle_tracks:
            s_norm = float(particle["position_norm"])
            half_width = interpolate_endolymph_lumen_half_width_px(
                compartment_profile,
                s_norm,
            )
            signed_offset_fraction = particle_lumen_signed_offset_fraction(
                int(particle["particle_id"]),
                active_cloud_profile,
            )
            binormal_offset_fraction = particle_lumen_binormal_offset_fraction(
                int(particle["particle_id"]),
                active_cloud_profile,
            )
            centerline_offset_px = (
                signed_offset_fraction * signed_offset_fraction
                + binormal_offset_fraction * binormal_offset_fraction
            ) ** 0.5 * half_width
            margin = half_width - centerline_offset_px
            total_checked += 1
            if margin < 0:
                frame_escape_count += 1
                escaped_count += 1
            frame_min_half_width = (
                half_width
                if frame_min_half_width is None
                else min(frame_min_half_width, half_width)
            )
            frame_min_margin = (
                margin if frame_min_margin is None else min(frame_min_margin, margin)
            )
            min_half_width_px = (
                half_width
                if min_half_width_px is None
                else min(min_half_width_px, half_width)
            )
            min_center_margin_px = (
                margin
                if min_center_margin_px is None
                else min(min_center_margin_px, margin)
            )
        frame_records.append(
            {
                "step_index": frame.get("step_index"),
                "phase_label": frame.get("phase_label"),
                "particle_center_count": len(particle_tracks),
                "escaped_particle_center_count": frame_escape_count,
                "all_particle_centers_within_lumen": frame_escape_count == 0,
                "min_endolymph_lumen_half_width_px": round(
                    frame_min_half_width or 0.0,
                    6,
                ),
                "min_particle_center_margin_px": round(frame_min_margin or 0.0, 6),
                "max_position_norm": round(
                    max(
                        (float(particle["position_norm"]) for particle in particle_tracks),
                        default=0.0,
                    ),
                    6,
                ),
            }
        )

    return {
        "audit_key": f"{path_id}_endolymph_lumen_particle_center_containment_audit_v1",
        "status": ENDOLYMPH_LUMEN_PARTICLE_CONTAINMENT_AUDIT_STATUS,
        "path_id": path_id,
        "compartment_profile_key": compartment_profile["compartment_key"],
        "source_guided_compartment_envelope_key": envelope["envelope_key"],
        "particle_cloud_profile_key": active_cloud_profile["profile_key"],
        "audited_compartment_key": "endolymphatic_canal_lumen",
        "audited_boundary_key": ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY,
        "active_lumen_edge_ribbon_key": active_edge_ribbon_key,
        "containment_basis": (
            "particle_centers_within_active_endolymph_lumen_edge_ribbon"
        ),
        "perilymphatic_particle_motion_allowed": False,
        "containment_scope": (
            "particle_cloud_center_inside_source_guided_endolymph_lumen_stroke_envelope"
        ),
        "particle_center_offset_policy": (
            "viewer particles use deterministic signed offsets from the "
            "centerline scaled to the active endolymphatic lumen edge ribbon, "
            "capped by the source-linked cloud profile"
        ),
        "max_abs_lumen_offset_fraction": active_cloud_profile[
            "max_abs_signed_offset_fraction"
        ],
        "max_radial_lumen_offset_fraction": active_cloud_profile[
            "max_radial_offset_fraction"
        ],
        "marker_edge_containment_evaluated": False,
        "marker_edge_containment_note": (
            "visual dot radii are scaled ensemble symbols, not one biological "
            "otoconium radius, so edge containment is not used as an anatomy claim"
        ),
        "frame_count": len(frames),
        "total_particle_centers_checked": total_checked,
        "escaped_particle_center_count": escaped_count,
        "all_particle_centers_within_lumen": escaped_count == 0,
        "min_endolymph_lumen_half_width_px": round(min_half_width_px or 0.0, 6),
        "min_particle_center_margin_px": round(min_center_margin_px or 0.0, 6),
        "frame_audit_records": frame_records,
        "runtime_use": (
            "nonclinical visual containment audit for endolymph-only particle "
            "placement within the active lumen edge; not a collision solver, "
            "patient-specific segmentation, or clinical validation"
        ),
    }


def validate_endolymph_lumen_particle_containment_audit(
    audit: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    if audit.get("status") != ENDOLYMPH_LUMEN_PARTICLE_CONTAINMENT_AUDIT_STATUS:
        errors.append("containment_audit.status: unexpected")
    if audit.get("audited_compartment_key") != "endolymphatic_canal_lumen":
        errors.append("containment_audit: expected endolymph lumen")
    if audit.get("audited_boundary_key") != ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY:
        errors.append("containment_audit: expected active lumen boundary")
    if not str(audit.get("active_lumen_edge_ribbon_key", "")).endswith(
        "_endolymphatic_lumen_edge_edge_ribbon_v1"
    ):
        errors.append("containment_audit: expected active lumen edge ribbon")
    if audit.get("containment_basis") != (
        "particle_centers_within_active_endolymph_lumen_edge_ribbon"
    ):
        errors.append("containment_audit: expected active edge basis")
    if audit.get("perilymphatic_particle_motion_allowed") is not False:
        errors.append("containment_audit: expected no perilymph particle motion")
    if audit.get("containment_scope") != (
        "particle_cloud_center_inside_source_guided_endolymph_lumen_stroke_envelope"
    ):
        errors.append("containment_audit: expected cloud containment scope")
    if not str(audit.get("particle_cloud_profile_key", "")).endswith(
        "_endolymph_lumen_particle_cloud_profile_v1"
    ):
        errors.append("containment_audit: expected particle cloud profile key")
    if not isinstance(audit.get("max_abs_lumen_offset_fraction"), (int, float)) or (
        audit.get("max_abs_lumen_offset_fraction") <= 0
        or audit.get("max_abs_lumen_offset_fraction") >= 1
    ):
        errors.append("containment_audit: expected bounded offset fraction")
    if not isinstance(audit.get("max_radial_lumen_offset_fraction"), (int, float)) or (
        audit.get("max_radial_lumen_offset_fraction") <= 0
        or audit.get("max_radial_lumen_offset_fraction") >= 1
    ):
        errors.append("containment_audit: expected bounded radial offset fraction")
    if audit.get("marker_edge_containment_evaluated") is not False:
        errors.append("containment_audit: expected marker-edge exclusion")
    if audit.get("all_particle_centers_within_lumen") is not True:
        errors.append("containment_audit: expected all centers contained")
    if audit.get("escaped_particle_center_count") != 0:
        errors.append("containment_audit: expected zero escaped centers")
    if not isinstance(audit.get("total_particle_centers_checked"), int) or (
        audit.get("total_particle_centers_checked") <= 0
    ):
        errors.append("containment_audit: expected checked particle centers")
    if not isinstance(audit.get("min_particle_center_margin_px"), (int, float)) or (
        audit.get("min_particle_center_margin_px") < 0
    ):
        errors.append("containment_audit: expected nonnegative margin")
    frame_records = audit.get("frame_audit_records")
    if not isinstance(frame_records, list) or len(frame_records) != audit.get(
        "frame_count"
    ):
        errors.append("containment_audit: expected frame records")
    else:
        for index, record in enumerate(frame_records):
            if record.get("step_index") != index:
                errors.append(f"containment_audit.frame[{index}]: expected step index")
            if record.get("particle_center_count") != 64:
                errors.append(f"containment_audit.frame[{index}]: expected 64 centers")
            if record.get("escaped_particle_center_count") != 0:
                errors.append(f"containment_audit.frame[{index}]: expected contained")
    if "not a collision solver" not in str(audit.get("runtime_use")):
        errors.append("containment_audit: expected runtime boundary")
    return errors


def validate_endolymph_lumen_local_shape_containment_audit(
    audit: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    if audit.get("status") != ENDOLYMPH_LUMEN_LOCAL_SHAPE_CONTAINMENT_AUDIT_STATUS:
        errors.append("local_shape_containment_audit.status: unexpected")
    if audit.get("audited_compartment_key") != "endolymphatic_canal_lumen":
        errors.append("local_shape_containment_audit: expected endolymph lumen")
    if audit.get("containment_scope") != (
        "shape_scaled_particle_center_inside_source_local_endolymph_lumen_ellipse"
    ):
        errors.append("local_shape_containment_audit: expected ellipse scope")
    if not str(audit.get("cloud_frames_key", "")).endswith(
        "_endolymph_lumen_particle_cloud_frames_v1"
    ):
        errors.append("local_shape_containment_audit: expected cloud frames key")
    if not str(audit.get("local_surface_frame_hint_profile_key", "")).endswith(
        "_endolymph_lumen_local_surface_frame_hint_profile_v1"
    ):
        errors.append("local_shape_containment_audit: expected local hints key")
    if audit.get("escaped_shape_scaled_particle_center_count") != 0:
        errors.append("local_shape_containment_audit: expected zero escaped centers")
    if audit.get("all_shape_scaled_particle_centers_within_local_lumen_shape") is not True:
        errors.append("local_shape_containment_audit: expected contained centers")
    if not isinstance(
        audit.get("total_shape_scaled_particle_centers_checked"),
        int,
    ) or audit.get("total_shape_scaled_particle_centers_checked") <= 0:
        errors.append("local_shape_containment_audit: expected checked centers")
    if not isinstance(
        audit.get("max_local_lumen_shape_normalized_distance_fraction"),
        (int, float),
    ) or audit.get("max_local_lumen_shape_normalized_distance_fraction") >= 1:
        errors.append("local_shape_containment_audit: expected bounded distance")
    if not isinstance(
        audit.get("min_local_lumen_shape_margin_fraction"),
        (int, float),
    ) or audit.get("min_local_lumen_shape_margin_fraction") <= 0:
        errors.append("local_shape_containment_audit: expected positive margin")
    frame_records = audit.get("frame_shape_audit_records")
    if not isinstance(frame_records, list) or len(frame_records) != audit.get(
        "frame_count"
    ):
        errors.append("local_shape_containment_audit: expected frame records")
    else:
        for index, record in enumerate(frame_records):
            if record.get("step_index") != index:
                errors.append(
                    f"local_shape_containment_audit.frame[{index}]: expected step"
                )
            if record.get("escaped_shape_scaled_particle_center_count") != 0:
                errors.append(
                    f"local_shape_containment_audit.frame[{index}]: expected contained"
                )
            if not isinstance(record.get("local_surface_hint_counts"), dict):
                errors.append(
                    f"local_shape_containment_audit.frame[{index}]: expected hints"
                )
    if "not a measured radius" not in str(audit.get("shape_value_boundary")):
        errors.append("local_shape_containment_audit: expected source boundary")
    if "not a solver collision test" not in str(audit.get("runtime_use")):
        errors.append("local_shape_containment_audit: expected runtime boundary")
    return errors


def validate_endolymph_lumen_particle_cloud_profile(
    profile: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    if profile.get("status") != ENDOLYMPH_LUMEN_PARTICLE_CLOUD_PROFILE_STATUS:
        errors.append("particle_cloud_profile.status: unexpected")
    if profile.get("active_compartment_key") != "endolymphatic_canal_lumen":
        errors.append("particle_cloud_profile: expected endolymph lumen")
    if profile.get("active_lumen_boundary_key") != ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY:
        errors.append("particle_cloud_profile: expected active lumen boundary")
    if not str(profile.get("active_lumen_edge_ribbon_key", "")).endswith(
        "_endolymphatic_lumen_edge_edge_ribbon_v1"
    ):
        errors.append("particle_cloud_profile: expected active lumen edge ribbon")
    if profile.get("particle_corridor_basis") != (
        ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS
    ):
        errors.append("particle_cloud_profile: expected active edge corridor basis")
    if profile.get("boundary_binding_status") != (
        ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_BINDING_STATUS
    ):
        errors.append("particle_cloud_profile: expected active edge binding")
    if profile.get("perilymphatic_particle_motion_allowed") is not False:
        errors.append("particle_cloud_profile: expected no perilymph motion")
    sequence = profile.get("signed_offset_fraction_sequence")
    if not isinstance(sequence, list) or len(sequence) != len(
        LUMEN_SIGNED_OFFSET_FRACTION_SEQUENCE
    ):
        errors.append("particle_cloud_profile: expected offset sequence")
    else:
        if min(sequence) >= 0 or max(sequence) <= 0:
            errors.append("particle_cloud_profile: expected signed offsets")
        if max(abs(float(value)) for value in sequence) >= 1:
            errors.append("particle_cloud_profile: expected contained offsets")
    if profile.get("offset_basis") != "local_endolymph_lumen_half_width_px":
        errors.append("particle_cloud_profile: expected lumen half-width basis")
    if profile.get("frame_basis") != "source_guided_3d_centerline_cross_section_frame":
        errors.append("particle_cloud_profile: expected 3d frame basis")
    if not isinstance(profile.get("max_radial_offset_fraction"), (int, float)) or (
        profile.get("max_radial_offset_fraction") <= 0
        or profile.get("max_radial_offset_fraction") >= 1
    ):
        errors.append("particle_cloud_profile: expected radial bound")
    if "not a collision solver" not in str(profile.get("runtime_use")):
        errors.append("particle_cloud_profile: expected runtime boundary")
    return errors


def validate_endolymph_lumen_local_surface_frame_hint_profile(
    profile: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    if (
        profile.get("status")
        != ENDOLYMPH_LUMEN_LOCAL_SURFACE_FRAME_HINT_PROFILE_STATUS
    ):
        errors.append("local_surface_frame_hint_profile.status: unexpected")
    if profile.get("active_particle_compartment_key") != "endolymphatic_canal_lumen":
        errors.append("local_surface_frame_hint_profile: expected endolymph lumen")
    if profile.get("local_surface_zone_count") != 2:
        errors.append("local_surface_frame_hint_profile: expected two zones")
    if profile.get("source_surface_evidence_binding_count") != 2:
        errors.append("local_surface_frame_hint_profile: expected evidence bindings")
    if not isinstance(
        profile.get("source_polygon_backed_surface_evidence_count"),
        int,
    ):
        errors.append(
            "local_surface_frame_hint_profile: expected polygon evidence count"
        )
    if not str(profile.get("profile_key", "")).endswith(
        "_endolymph_lumen_local_surface_frame_hint_profile_v1"
    ):
        errors.append("local_surface_frame_hint_profile: expected key")
    records = profile.get("local_surface_hint_records")
    if not isinstance(records, list) or len(records) != 2:
        errors.append("local_surface_frame_hint_profile: expected records")
    else:
        for index, record in enumerate(records):
            s_range = record.get("s_norm_range")
            if (
                not isinstance(s_range, list)
                or len(s_range) != 2
                or not 0 <= float(s_range[0]) < float(s_range[1]) <= 1
            ):
                errors.append(
                    f"local_surface_frame_hint_profile[{index}]: expected s range"
                )
            if not isinstance(record.get("source_evidence_keys"), list) or (
                len(record["source_evidence_keys"]) < 2
            ):
                errors.append(
                    f"local_surface_frame_hint_profile[{index}]: expected sources"
                )
            if record.get("particle_motion_compartment_key") != (
                "endolymphatic_canal_lumen"
            ):
                errors.append(
                    f"local_surface_frame_hint_profile[{index}]: expected lumen motion"
                )
            evidence_binding = record.get("source_surface_evidence_binding")
            if not isinstance(evidence_binding, dict):
                errors.append(
                    f"local_surface_frame_hint_profile[{index}]: expected evidence binding"
                )
            else:
                if not str(evidence_binding.get("binding_key", "")).endswith(
                    "_source_surface_evidence_binding_v1"
                ):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected binding key"
                    )
                if evidence_binding.get("bound_particle_compartment_key") != (
                    "endolymphatic_canal_lumen"
                ):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected lumen binding"
                    )
                if evidence_binding.get("active_lumen_boundary_key") != (
                    ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY
                ):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected active edge"
                    )
                if evidence_binding.get("excluded_particle_space_key") != (
                    "perilymphatic_space_sleeve"
                ):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected perilymph exclusion"
                    )
                if "not" not in str(evidence_binding.get("source_value_boundary")):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected evidence boundary"
                    )
            source_axis_hint = record.get("source_surface_axis_hint")
            if source_axis_hint is not None:
                if not isinstance(source_axis_hint, dict):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected axis hint"
                    )
                elif not isinstance(source_axis_hint.get("axis_hint_key"), str):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected axis hint key"
                    )
                elif source_axis_hint.get("axis_hint_kind") not in (
                    "direct_sign_invariant_vector_agreement",
                    "target_contact_angle_projection",
                ):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected known axis hint kind"
                    )
                elif (
                    "source_surface_normal_candidate_key" in source_axis_hint
                ):
                    normal_unit = source_axis_hint.get(
                        "source_surface_normal_candidate_unit_ras"
                    ) or source_axis_hint.get(
                        "source_surface_normal_candidate_unit_reid_viewer"
                    )
                    normal_boundary = source_axis_hint.get(
                        "source_surface_normal_boundary",
                        "",
                    )
                    if not isinstance(
                        source_axis_hint.get(
                            "source_surface_normal_candidate_key"
                        ),
                        str,
                    ):
                        errors.append(
                            f"local_surface_frame_hint_profile[{index}]: expected source normal key"
                        )
                    if not isinstance(normal_unit, list) or len(normal_unit) != 3:
                        errors.append(
                            f"local_surface_frame_hint_profile[{index}]: expected source normal vector"
                        )
                    normal_angle = source_axis_hint.get(
                        "source_surface_normal_to_contact_axis_angle_deg"
                    )
                    if normal_angle is not None and not isinstance(
                        normal_angle,
                        (int, float),
                    ):
                        errors.append(
                            f"local_surface_frame_hint_profile[{index}]: expected source normal angle"
                        )
                    if "not a collision normal" not in str(normal_boundary):
                        errors.append(
                            f"local_surface_frame_hint_profile[{index}]: expected source normal boundary"
                        )
            shape_hint = record.get("local_lumen_shape_hint")
            if not isinstance(shape_hint, dict):
                errors.append(
                    f"local_surface_frame_hint_profile[{index}]: expected shape hint"
                )
            else:
                axis_radius = shape_hint.get("axis_radius_px")
                if not isinstance(axis_radius, list) or len(axis_radius) != 2:
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected shape axes"
                    )
                elif min(float(value) for value in axis_radius) <= 0:
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected positive axes"
                    )
                if not 0 < float(shape_hint.get("minor_to_major_ratio", 0)) <= 1:
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected ratio"
                    )
                if "not a measured radius" not in str(
                    shape_hint.get("source_value_status")
                ):
                    errors.append(
                        f"local_surface_frame_hint_profile[{index}]: expected source boundary"
                    )
            excluded = record.get("excluded_particle_compartment_keys")
            if not isinstance(excluded, list) or "perilymphatic_space_sleeve" not in (
                excluded
            ):
                errors.append(
                    f"local_surface_frame_hint_profile[{index}]: expected exclusion"
                )
            runtime_use = str(profile.get("runtime_use"))
            if "collision surface" not in runtime_use:
                errors.append(
                    "local_surface_frame_hint_profile: expected runtime boundary"
                )
    return errors


def validate_endolymph_lumen_cross_section_frame_profile(
    profile: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    if profile.get("status") != ENDOLYMPH_LUMEN_CROSS_SECTION_FRAME_PROFILE_STATUS:
        errors.append("cross_section_frame_profile.status: unexpected")
    if profile.get("source_centerline_point_count") != 25:
        errors.append("cross_section_frame_profile: expected 25 source points")
    if not str(profile.get("source_orientation_anchor_key", "")).startswith(
        "della_santina_2005_"
    ):
        errors.append("cross_section_frame_profile: expected Della orientation anchor")
    orientation_normal = profile.get("source_orientation_anchor_unit_normal_reid_xyz")
    if not isinstance(orientation_normal, list) or len(orientation_normal) != 3:
        errors.append("cross_section_frame_profile: expected orientation normal")
    if not str(profile.get("local_surface_frame_hint_profile_key", "")).endswith(
        "_endolymph_lumen_local_surface_frame_hint_profile_v1"
    ):
        errors.append("cross_section_frame_profile: expected local surface hints")
    if profile.get("active_lumen_boundary_key") != ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY:
        errors.append("cross_section_frame_profile: expected active lumen boundary")
    if not str(profile.get("active_lumen_edge_ribbon_key", "")).endswith(
        "_endolymphatic_lumen_edge_edge_ribbon_v1"
    ):
        errors.append("cross_section_frame_profile: expected active lumen edge ribbon")
    if profile.get("endolymph_lumen_half_width_basis") != (
        ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS
    ):
        errors.append("cross_section_frame_profile: expected active edge half-width")
    if profile.get("local_surface_zone_hint_count") != 2:
        errors.append("cross_section_frame_profile: expected two surface zones")
    if not isinstance(profile.get("source_surface_axis_hint_count"), int):
        errors.append("cross_section_frame_profile: expected axis hint count")
    if profile.get("source_surface_evidence_binding_count") != 2:
        errors.append("cross_section_frame_profile: expected evidence bindings")
    if not isinstance(
        profile.get("source_polygon_backed_surface_evidence_count"),
        int,
    ):
        errors.append("cross_section_frame_profile: expected polygon evidence count")
    if not isinstance(
        profile.get("source_centerline_curvature_frame_candidate_count"),
        int,
    ):
        errors.append("cross_section_frame_profile: expected curvature candidates")
    if not isinstance(
        profile.get("source_centerline_curvature_frame_used_count"),
        int,
    ):
        errors.append("cross_section_frame_profile: expected curvature usage")
    records = profile.get("frame_records")
    if not isinstance(records, list) or len(records) != 25:
        errors.append("cross_section_frame_profile: expected frame records")
    else:
        previous_s = -1.0
        for index, record in enumerate(records):
            s_norm = record.get("s_norm")
            if not isinstance(s_norm, (int, float)) or not 0 <= s_norm <= 1:
                errors.append(f"cross_section_frame_profile[{index}]: expected s")
            elif s_norm < previous_s:
                errors.append("cross_section_frame_profile: expected ordered s")
            previous_s = float(s_norm or 0)
            for key in ("center_norm", "tangent_norm", "radial_normal_norm", "radial_binormal_norm"):
                values = record.get(key)
                if not isinstance(values, list) or len(values) != 3:
                    errors.append(f"cross_section_frame_profile[{index}].{key}: expected vector")
            curvature_frame = record.get("source_centerline_curvature_frame")
            if not isinstance(curvature_frame, dict):
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected curvature frame"
                )
            else:
                if not isinstance(curvature_frame.get("candidate_status"), str):
                    errors.append(
                        f"cross_section_frame_profile[{index}]: expected curvature status"
                    )
                if "not a collision normal" not in str(
                    curvature_frame.get("source_value_boundary", "")
                ):
                    errors.append(
                        f"cross_section_frame_profile[{index}]: expected curvature boundary"
                    )
            if record.get("frame_basis_kind") not in (
                "source_centerline_curvature_local_frame",
                "orientation_anchor_surface_hint_frame",
            ):
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected frame basis"
                )
            if not isinstance(record.get("local_surface_hint_keys"), list):
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected hint keys"
                )
            if not isinstance(
                record.get("local_surface_evidence_binding_keys"),
                list,
            ):
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected evidence keys"
                )
            if not isinstance(
                record.get("source_polygon_surface_evidence_bound"),
                bool,
            ):
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected polygon evidence flag"
                )
            if record.get("surface_context_status") not in (
                "source_local_surface_zone_active",
                "central_duct_no_local_surface_zone",
            ):
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected surface status"
                )
            if (
                record.get("surface_context_status")
                == "source_local_surface_zone_active"
                and record.get("local_lumen_shape_applied") is not True
            ):
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected shape cue"
                )
            axis_status = record.get("local_surface_axis_alignment_status")
            if not isinstance(axis_status, str):
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected axis status"
                )
            axis_hint = record.get("local_surface_axis_hint")
            axis_alignment = record.get("local_surface_axis_alignment")
            if axis_hint is not None:
                if not isinstance(axis_hint, dict):
                    errors.append(
                        f"cross_section_frame_profile[{index}]: expected axis hint"
                    )
                if not isinstance(axis_alignment, dict):
                    errors.append(
                        f"cross_section_frame_profile[{index}]: expected axis alignment"
                    )
                elif not isinstance(
                    axis_alignment.get("alignment_status"),
                    str,
                ):
                    errors.append(
                        f"cross_section_frame_profile[{index}]: expected axis alignment status"
                    )
                elif "source_surface_normal_candidate_key" in axis_alignment:
                    if not isinstance(
                        axis_alignment.get("surface_normal_bridge_status"),
                        str,
                    ):
                        errors.append(
                            f"cross_section_frame_profile[{index}]: expected source normal bridge status"
                        )
                    normal_angle = axis_alignment.get(
                        "source_surface_normal_to_contact_axis_angle_deg"
                    )
                    tangent_angle = axis_alignment.get(
                        "source_surface_normal_to_tangent_sign_invariant_angle_deg"
                    )
                    if not (
                        isinstance(normal_angle, (int, float))
                        or isinstance(tangent_angle, (int, float))
                    ):
                        errors.append(
                            f"cross_section_frame_profile[{index}]: expected source normal angle"
                        )
                    if "not a collision normal" not in str(
                        axis_alignment.get("source_surface_normal_boundary", "")
                    ):
                        errors.append(
                            f"cross_section_frame_profile[{index}]: expected source normal boundary"
                        )
            if record.get("endolymph_lumen_half_width_px", 0) <= 0:
                errors.append(
                    f"cross_section_frame_profile[{index}]: expected positive lumen half-width"
                )
    if "not a decoded membrane surface normal" not in str(
        profile.get("frame_basis_policy")
    ):
        errors.append("cross_section_frame_profile: expected frame boundary")
    return errors


def validate_endolymph_lumen_particle_cloud_frames(
    cloud_frames_payload: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    if cloud_frames_payload.get("status") != ENDOLYMPH_LUMEN_PARTICLE_CLOUD_FRAMES_STATUS:
        errors.append("particle_cloud_frames.status: unexpected")
    if cloud_frames_payload.get("active_lumen_boundary_key") != (
        ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY
    ):
        errors.append("particle_cloud_frames: expected active lumen boundary")
    if not str(cloud_frames_payload.get("active_lumen_edge_ribbon_key", "")).endswith(
        "_endolymphatic_lumen_edge_edge_ribbon_v1"
    ):
        errors.append("particle_cloud_frames: expected active lumen edge ribbon")
    if cloud_frames_payload.get("particle_corridor_basis") != (
        ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS
    ):
        errors.append("particle_cloud_frames: expected active edge corridor basis")
    if cloud_frames_payload.get("particle_corridor_boundary_key") != (
        ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY
    ):
        errors.append("particle_cloud_frames: expected active corridor boundary")
    if cloud_frames_payload.get("perilymphatic_particle_motion_allowed") is not False:
        errors.append("particle_cloud_frames: expected no perilymph motion")
    if cloud_frames_payload.get("frame_count") != 16:
        errors.append("particle_cloud_frames: expected 16 frames")
    if cloud_frames_payload.get("particle_count_per_frame") != 64:
        errors.append("particle_cloud_frames: expected 64 particles per frame")
    if not isinstance(cloud_frames_payload.get("min_lumen_margin_fraction"), (int, float)) or (
        cloud_frames_payload.get("min_lumen_margin_fraction") <= 0
    ):
        errors.append("particle_cloud_frames: expected positive margin")
    if not str(cloud_frames_payload.get("local_surface_frame_hint_profile_key", "")).endswith(
        "_endolymph_lumen_local_surface_frame_hint_profile_v1"
    ):
        errors.append("particle_cloud_frames: expected local surface hint profile")
    if not isinstance(
        cloud_frames_payload.get("local_lumen_shape_scaled_particle_count_total"),
        int,
    ) or cloud_frames_payload.get("local_lumen_shape_scaled_particle_count_total") <= 0:
        errors.append("particle_cloud_frames: expected shape-scaled particles")
    if not isinstance(
        cloud_frames_payload.get("source_surface_axis_hint_particle_count_total"),
        int,
    ):
        errors.append("particle_cloud_frames: expected axis-hint particle count")
    if not isinstance(
        cloud_frames_payload.get("source_surface_evidence_bound_particle_count_total"),
        int,
    ):
        errors.append("particle_cloud_frames: expected evidence-bound count")
    if not isinstance(
        cloud_frames_payload.get(
            "source_polygon_surface_evidence_bound_particle_count_total"
        ),
        int,
    ):
        errors.append("particle_cloud_frames: expected polygon evidence count")
    if "does not promote" not in str(
        cloud_frames_payload.get("local_lumen_shape_scaling_policy")
    ):
        errors.append("particle_cloud_frames: expected shape scaling boundary")
    if "not a membrane collision normal" not in str(
        cloud_frames_payload.get("source_surface_axis_track_policy")
    ):
        errors.append("particle_cloud_frames: expected axis track boundary")
    frames = cloud_frames_payload.get("frames")
    if not isinstance(frames, list) or len(frames) != 16:
        errors.append("particle_cloud_frames.frames: expected 16")
    else:
        for frame_index, frame in enumerate(frames):
            if frame.get("step_index") != frame_index:
                errors.append(f"particle_cloud_frames[{frame_index}]: expected step")
            tracks = frame.get("particle_cloud_tracks")
            if not isinstance(tracks, list) or len(tracks) != 64:
                errors.append(f"particle_cloud_frames[{frame_index}]: expected tracks")
                continue
            if not isinstance(frame.get("local_surface_hint_counts"), dict):
                errors.append(
                    f"particle_cloud_frames[{frame_index}]: expected hint counts"
                )
            for track in tracks[:4]:
                if not isinstance(track.get("center_norm"), list) or len(
                    track.get("center_norm", [])
                ) != 3:
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected 3d center"
                    )
                if track.get("radial_distance_fraction", 1) >= 1:
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected contained radial distance"
                    )
                if track.get("particle_corridor_boundary_key") != (
                    ACTIVE_ENDOLYMPH_LUMEN_BOUNDARY_KEY
                ):
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected active boundary"
                    )
                if track.get("local_endolymph_lumen_half_width_basis") != (
                    ACTIVE_ENDOLYMPH_LUMEN_PARTICLE_CORRIDOR_BASIS
                ):
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected active edge half-width"
                    )
                if not str(track.get("active_lumen_edge_ribbon_key", "")).endswith(
                    "_endolymphatic_lumen_edge_edge_ribbon_v1"
                ):
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected edge ribbon key"
                    )
                if not isinstance(track.get("local_surface_zone_keys"), list):
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected zone keys"
                    )
                if not isinstance(
                    track.get("local_surface_evidence_binding_keys"),
                    list,
                ):
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected evidence keys"
                    )
                if not isinstance(
                    track.get("source_polygon_surface_evidence_bound"),
                    bool,
                ):
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected polygon evidence flag"
                    )
                if not isinstance(
                    track.get("local_surface_axis_alignment_status"),
                    str,
                ):
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected axis status"
                    )
                if track.get("local_surface_axis_hint_key") is not None and not isinstance(
                    track.get("local_surface_axis_alignment"),
                    dict,
                ):
                    errors.append(
                        f"particle_cloud_frames[{frame_index}]: expected axis alignment"
                    )
                if track.get("local_lumen_shape_applied") is True:
                    axis_scale = track.get("local_lumen_shape_axis_scale_fraction")
                    if not isinstance(axis_scale, list) or len(axis_scale) != 2:
                        errors.append(
                            f"particle_cloud_frames[{frame_index}]: expected shape axes"
                        )
                    if not isinstance(
                        track.get("local_lumen_shape_context_key"),
                        str,
                    ):
                        errors.append(
                            f"particle_cloud_frames[{frame_index}]: expected shape key"
                        )
    if "projected by the viewers" not in str(
        cloud_frames_payload.get("coordinate_policy")
    ):
        errors.append("particle_cloud_frames: expected coordinate policy")
    return errors
