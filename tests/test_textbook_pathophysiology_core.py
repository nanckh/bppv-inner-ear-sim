from __future__ import annotations

from bppv_sim_lab.physics_sandbox.textbook_pathophysiology_core import (
    BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_KEY,
    BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_STATUS,
    build_bppv_textbook_pathophysiology_core_payload,
    validate_bppv_textbook_pathophysiology_core_payload,
)


def test_textbook_pathophysiology_core_payload_captures_project_assumptions() -> None:
    payload = build_bppv_textbook_pathophysiology_core_payload()

    assert payload["core_key"] == BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_KEY
    assert payload["status"] == BPPV_TEXTBOOK_PATHOPHYSIOLOGY_CORE_STATUS
    assert payload["source_chunk_ids"] == [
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

    space = payload["space_model"]
    assert space["bppv_particle_space"] == "endolymphatic_canal_lumen"
    assert space["non_particle_space"] == "perilymphatic_space"
    assert space["endolymph_perilymph_separated"] is True
    assert space["otoconia_move_inside_endolymphatic_canal"] is True
    assert space["perilymphatic_canal_particle_motion_allowed"] is False
    assert "CT/MRI fluid signal may combine" in space["imaging_fluid_signal_warning"]

    dimensions = payload["endolymphatic_canal_dimension_estimates"]
    assert dimensions["narrowest_diameter_mm"] == 0.3
    assert dimensions["narrowest_diameter_um"] == 300
    assert dimensions["estimate_status"] == (
        "textbook_estimate_not_patient_specific_measurement"
    )

    particles = payload["otoconia_particle_population_model"]
    assert particles["otoconium_single_particle_size_um_range"] == [1, 30]
    assert particles["largest_otoconium_to_narrowest_duct_diameter_ratio"] == 0.1
    assert (
        particles["smallest_otoconium_to_narrowest_duct_diameter_ratio"]
        == 0.003333
    )
    assert particles["single_otoconium_insufficient_for_symptomatic_bppv"] is True
    assert "clump ensemble surrogate" in particles["runtime_particle_semantics"]
    assert "do not reduce BPPV to one large smooth stone" in particles[
        "modeling_requirement"
    ]

    thresholds = payload["symptomatic_threshold_estimates"]
    assert thresholds["canalolithiasis_free_floating_otoconia_count_range"] == [
        60,
        70,
    ]
    assert thresholds["cupulolithiasis_cupula_attached_otoconia_count_range"] == [
        500,
        600,
    ]
    assert "not_diagnostic_cutoffs" in thresholds["threshold_status"]

    assert payload["scenario_semantics"]["canalolithiasis"][
        "particle_binding_state"
    ] == "free_floating_in_endolymph"
    assert payload["scenario_semantics"]["cupulolithiasis"][
        "particle_binding_state"
    ] == "attached_to_cupula"
    assert payload["must_keep_visible_in_models"] == [
        "multiple_particle_or_clump_population",
        "endolymphatic_lumen_motion_space",
        "perilymphatic_space_exclusion",
        "narrowest_endolymphatic_diameter_estimate_0_3mm",
        "otoconium_size_range_1_30um",
        "single_otoconium_insufficient",
        "canalolithiasis_threshold_60_70_plus",
        "cupulolithiasis_threshold_500_600_attached",
    ]
    assert "not a patient-specific measurement" in payload["runtime_use"]
    assert validate_bppv_textbook_pathophysiology_core_payload(payload) == []
