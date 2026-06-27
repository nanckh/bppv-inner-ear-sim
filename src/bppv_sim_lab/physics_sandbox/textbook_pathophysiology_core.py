"""BPPV Conquer textbook pathophysiology core assumptions.

This module holds project-wide, source-traceable concept anchors that should be
shared by canalolithiasis, cupulolithiasis, and longitudinal-course models.
"""

from __future__ import annotations

from typing import Any


BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_KEY = (
    "bppv_conquer_2024_textbook_pathophysiology_core_v1"
)
BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_STATUS = (
    "textbook_pathophysiology_core_assumptions_ready_for_runtime_reference"
)
BPPV_TEXTBOOK_PATHOPHYSIOLOGY_SOURCE_CHUNKS = [
    "content-06783",
    "content-06784",
    "content-06785",
    "content-06786",
    "content-06787",
    "content-06788",
    "content-06789",
    "content-06797",
    "content-06798",
    "content-06807",
]


def build_bppv_textbook_pathophysiology_core_payload() -> dict[str, Any]:
    """Build the reusable textbook pathophysiology concept payload."""

    narrowest_endolymphatic_diameter_mm = 0.3
    narrowest_endolymphatic_diameter_um = 300
    otoconium_size_um = [1, 30]
    canalolithiasis_threshold = [60, 70]
    cupulolithiasis_threshold = [500, 600]
    return {
        "core_key": BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_KEY,
        "status": BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_STATUS,
        "source_textbook_key": "bppv_conquer_2024_first_edition",
        "source_textbook_scope": (
            "chapter_1_pathophysiology_and_chapter_2_1_principles"
        ),
        "source_chunk_ids": list(BPPV_TEXTBOOK_PATHOPHYSIOLOGY_SOURCE_CHUNKS),
        "space_model": {
            "bppv_particle_space": "endolymphatic_canal_lumen",
            "non_particle_space": "perilymphatic_space",
            "endolymph_perilymph_separated": True,
            "otoconia_move_inside_endolymphatic_canal": True,
            "perilymphatic_canal_particle_motion_allowed": False,
            "imaging_fluid_signal_warning": (
                "CT/MRI fluid signal may combine endolymphatic and perilymphatic "
                "spaces; BPPV particle motion belongs to the endolymphatic duct"
            ),
        },
        "endolymphatic_canal_dimension_estimates": {
            "narrowest_diameter_mm": narrowest_endolymphatic_diameter_mm,
            "narrowest_diameter_um": narrowest_endolymphatic_diameter_um,
            "estimate_status": "textbook_estimate_not_patient_specific_measurement",
            "source_chunk_ids": ["content-06797"],
        },
        "otoconia_particle_population_model": {
            "otoconium_single_particle_size_um_range": otoconium_size_um,
            "largest_otoconium_to_narrowest_duct_diameter_ratio": round(
                otoconium_size_um[1] / narrowest_endolymphatic_diameter_um,
                6,
            ),
            "smallest_otoconium_to_narrowest_duct_diameter_ratio": round(
                otoconium_size_um[0] / narrowest_endolymphatic_diameter_um,
                6,
            ),
            "single_otoconium_insufficient_for_symptomatic_bppv": True,
            "runtime_particle_semantics": (
                "runtime particles represent a debris/clump ensemble surrogate, "
                "not one visual dot per biological otoconium"
            ),
            "modeling_requirement": (
                "canal models must keep particle population semantics visible; "
                "do not reduce BPPV to one large smooth stone moving in a pipe"
            ),
            "source_chunk_ids": ["content-06784", "content-06797"],
        },
        "symptomatic_threshold_estimates": {
            "canalolithiasis_free_floating_otoconia_count_range": (
                canalolithiasis_threshold
            ),
            "cupulolithiasis_cupula_attached_otoconia_count_range": (
                cupulolithiasis_threshold
            ),
            "threshold_status": (
                "theoretical_textbook_estimates_for_model_scale_context_not_"
                "diagnostic_cutoffs"
            ),
            "source_chunk_ids": ["content-06797"],
        },
        "scenario_semantics": {
            "canalolithiasis": {
                "particle_binding_state": "free_floating_in_endolymph",
                "minimum_population_order": "tens_to_low_hundreds",
                "project_threshold_reference_range": canalolithiasis_threshold,
            },
            "cupulolithiasis": {
                "particle_binding_state": "attached_to_cupula",
                "minimum_population_order": "hundreds",
                "project_threshold_reference_range": cupulolithiasis_threshold,
            },
        },
        "must_keep_visible_in_models": [
            "multiple_particle_or_clump_population",
            "endolymphatic_lumen_motion_space",
            "perilymphatic_space_exclusion",
            "narrowest_endolymphatic_diameter_estimate_0_3mm",
            "otoconium_size_range_1_30um",
            "single_otoconium_insufficient",
            "canalolithiasis_threshold_60_70_plus",
            "cupulolithiasis_threshold_500_600_attached",
        ],
        "runtime_use": (
            "project-wide textbook pathophysiology core for nonclinical BPPV "
            "model interpretation; not a patient-specific measurement, not a "
            "diagnostic threshold, and not a clinical recommendation"
        ),
    }


def validate_bppv_textbook_pathophysiology_core_payload(
    payload: dict[str, Any],
) -> list[str]:
    """Validate the project-wide textbook pathophysiology core payload."""

    errors: list[str] = []
    if payload.get("core_key") != BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_KEY:
        errors.append("core_key: unexpected value")
    if payload.get("status") != BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_STATUS:
        errors.append("status: unexpected value")
    if payload.get("source_chunk_ids") != BPPV_TEXTBOOK_PATHOPHYSIOLOGY_SOURCE_CHUNKS:
        errors.append("source_chunk_ids: unexpected values")
    space_model = payload.get("space_model", {})
    if space_model.get("bppv_particle_space") != "endolymphatic_canal_lumen":
        errors.append("space_model.bppv_particle_space: expected endolymph lumen")
    if space_model.get("non_particle_space") != "perilymphatic_space":
        errors.append("space_model.non_particle_space: expected perilymph")
    if space_model.get("endolymph_perilymph_separated") is not True:
        errors.append("space_model: expected separated endolymph/perilymph")
    if space_model.get("otoconia_move_inside_endolymphatic_canal") is not True:
        errors.append("space_model: expected endolymphatic otoconia motion")
    if space_model.get("perilymphatic_canal_particle_motion_allowed") is not False:
        errors.append("space_model: expected perilymph exclusion")
    dimensions = payload.get("endolymphatic_canal_dimension_estimates", {})
    if dimensions.get("narrowest_diameter_mm") != 0.3:
        errors.append("endolymphatic_canal_dimension_estimates: expected 0.3mm")
    if dimensions.get("narrowest_diameter_um") != 300:
        errors.append("endolymphatic_canal_dimension_estimates: expected 300um")
    if "estimate" not in str(dimensions.get("estimate_status")):
        errors.append("endolymphatic_canal_dimension_estimates: expected estimate status")
    particles = payload.get("otoconia_particle_population_model", {})
    if particles.get("otoconium_single_particle_size_um_range") != [1, 30]:
        errors.append("otoconia_particle_population_model: expected 1-30um")
    if particles.get("largest_otoconium_to_narrowest_duct_diameter_ratio") != 0.1:
        errors.append("otoconia_particle_population_model: expected largest ratio")
    if particles.get("smallest_otoconium_to_narrowest_duct_diameter_ratio") != 0.003333:
        errors.append("otoconia_particle_population_model: expected smallest ratio")
    if particles.get("single_otoconium_insufficient_for_symptomatic_bppv") is not True:
        errors.append("otoconia_particle_population_model: expected single-particle insufficiency")
    if "clump ensemble surrogate" not in str(particles.get("runtime_particle_semantics")):
        errors.append("otoconia_particle_population_model: expected clump semantics")
    thresholds = payload.get("symptomatic_threshold_estimates", {})
    if thresholds.get("canalolithiasis_free_floating_otoconia_count_range") != [
        60,
        70,
    ]:
        errors.append("symptomatic_threshold_estimates: expected 60-70 canalo range")
    if thresholds.get("cupulolithiasis_cupula_attached_otoconia_count_range") != [
        500,
        600,
    ]:
        errors.append("symptomatic_threshold_estimates: expected 500-600 cupulo range")
    semantics = payload.get("scenario_semantics", {})
    if semantics.get("canalolithiasis", {}).get("particle_binding_state") != (
        "free_floating_in_endolymph"
    ):
        errors.append("scenario_semantics.canalolithiasis: expected free-floating state")
    if semantics.get("cupulolithiasis", {}).get("particle_binding_state") != (
        "attached_to_cupula"
    ):
        errors.append("scenario_semantics.cupulolithiasis: expected attached state")
    required_visible = [
        "multiple_particle_or_clump_population",
        "endolymphatic_lumen_motion_space",
        "perilymphatic_space_exclusion",
        "narrowest_endolymphatic_diameter_estimate_0_3mm",
        "otoconium_size_range_1_30um",
        "single_otoconium_insufficient",
        "canalolithiasis_threshold_60_70_plus",
        "cupulolithiasis_threshold_500_600_attached",
    ]
    if payload.get("must_keep_visible_in_models") != required_visible:
        errors.append("must_keep_visible_in_models: unexpected values")
    if "not a patient-specific measurement" not in str(payload.get("runtime_use")):
        errors.append("runtime_use: expected non-patient-specific boundary")
    return errors
