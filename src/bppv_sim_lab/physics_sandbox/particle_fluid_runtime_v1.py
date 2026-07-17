"""Nonclinical particle-fluid educational runtime v1.

This module is the first executable runtime whose contract requires the core
BPPV simulator structures: otoconia as particles, canal geometry, maneuver
timeline, gravity projection, fluid-particle coupling, cupula response,
nystagmus proxy, and visualization frames.

The implementation is intentionally scaled and synthetic. It does not import
source-derived numeric parameters, patient data, clinical calibration, or a CFD
engine. It is a deterministic educational runtime spine that can later be
calibrated behind separate source-specific review.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Final

from bppv_sim_lab.physics_sandbox.representative_bppv_scenario_design_catalog import (
    RUNTIME_REPORT_SURFACE_FIELD as REPRESENTATIVE_SCENARIO_CATALOG_FIELD,
    build_representative_bppv_scenario_design_catalog_surface,
)
from bppv_sim_lab.physics_sandbox.source_weighted_modeling import (
    build_source_weighted_modeling_report,
)
from bppv_sim_lab.physics_sandbox.textbook_source_map import (
    BASE_TEXTBOOK_KEYS,
    TEXTBOOK_FAIL_CLOSED_BOUNDARY,
    build_textbook_foundation_source_map,
    validate_textbook_foundation_source_map,
)


RuntimeConfigValue = float | int | str | bool | None


PAPER_8_RUNTIME_REPORT_SURFACE_FIELD: Final[str] = (
    "paper_8_cupulolithiasis_nonruntime_design_surface"
)
# Precomputed static snapshot of the paper-8 cupulolithiasis non-runtime design
# surface (provenance metadata only; not used by the physics). Inlined so the
# runtime's import closure stays free of the ~25-module source-card/claim-boundary
# audit chain for a clean open-source release. Regenerate from
# bppv_paper_8_cupulolithiasis_nonruntime_design_registry if its content changes.
_PAPER_8_RUNTIME_REPORT_SURFACE: Final[dict[str, object]] = {   'clinical_output_authorized': False,
    'cupulolithiasis_runtime_component_created': False,
    'design_artifact_names': (   'paper8_source_authority',
                                 'cupulolithiasis_review_axis',
                                 'qualitative_otoconia_mechanism_frame',
                                 'mechanism_label_set',
                                 'debris_cupula_relation_labels',
                                 'source_object_context_fields',
                                 'posterior_cupulolithiasis_limitation_annotation',
                                 'horizontal_canal_context_partition',
                                 'horizontal_arm_movement_context_note'),
    'diagnostic_or_laterality_output_created': False,
    'horizontal_context_notes': ('horizontal_arm_movement_context_note',),
    'horizontal_context_partitions': ('horizontal_canal_context_partition',),
    'laterality_inference_authorized': False,
    'limitation_annotations': ('posterior_cupulolithiasis_limitation_annotation',),
    'maneuver_logic_generated': False,
    'mechanism_labels': ('canalithiasis', 'cupulolithiasis'),
    'nonruntime_design_registry_packet_path': 'docs/research/bppv_paper_8_cupulolithiasis_nonruntime_design_registry_runtime_surface_2026-06-11.md',
    'nonruntime_model_design_translation_packet_path': 'docs/research/bppv_paper_8_cupulolithiasis_nonruntime_model_design_translation_2026-06-11.md',
    'nystagmus_sign_output_authorized': False,
    'observation_mapping_authorized': False,
    'packet_scope': 'paper8_nonruntime_design_registry_program_visible_no_source_text_no_values_no_runtime_behavior',
    'patient_data_included': False,
    'patient_scoped_output_authorized': False,
    'program_visible_design_surface_registry_created': True,
    'recommendation_output_created': False,
    'registry_status': 'bppv_paper_8_nonruntime_design_registry_ready_nonclinical',
    'runtime_behavior_created': False,
    'runtime_component_created': False,
    'runtime_geometry_authorized': False,
    'runtime_report_surface_field': 'paper_8_cupulolithiasis_nonruntime_design_surface',
    'runtime_schema_created': False,
    'runtime_values_imported': False,
    'source_content_copied': False,
    'source_object_context_fields': (   'debris_location_context',
                                        'cupula_attachment_context',
                                        'source_object_limitation_note'),
    'source_object_state_labels': (   'free_moving_debris',
                                      'cupula_attached_material',
                                      'cupula_state_context'),
    'source_values_extracted': False,
    'source_values_imported': False,
    'status': 'paper8_nonruntime_design_registry_visible_in_runtime_report',
    'summary': {   'bhandari_2021_registry_entry_count': 2,
                   'clinical_output_count': 0,
                   'cross_source_bridge_count': 0,
                   'design_artifact_count': 9,
                   'design_surface_count': 9,
                   'design_translation_count': 9,
                   'equation_transcription_count': 0,
                   'figure_interpretation_count': 0,
                   'horizontal_context_note_count': 1,
                   'horizontal_context_partition_count': 1,
                   'kim_2026_registry_entry_count': 7,
                   'limitation_annotation_count': 1,
                   'mechanism_label_count': 2,
                   'next_safe_goal': 'paper_8_review_design_registry_runtime_surface_for_scenario_metadata_no_source_values_no_runtime_behavior',
                   'registry_entry_count': 9,
                   'runtime_behavior_count': 0,
                   'runtime_component_count': 0,
                   'runtime_report_surface_count': 1,
                   'runtime_schema_count': 0,
                   'source_content_copy_count': 0,
                   'source_object_context_field_count': 3,
                   'source_object_state_label_count': 3,
                   'source_value_extraction_count': 0}}


def build_bppv_paper_8_runtime_report_surface() -> dict[str, object]:
    """Return the precomputed paper-8 non-runtime design surface (decoupled)."""

    return dict(_PAPER_8_RUNTIME_REPORT_SURFACE)


ROUNDING_PLACES: Final[int] = 6
DEFAULT_PARTICLE_COUNT: Final[int] = 64
MIN_PARTICLE_COUNT: Final[int] = 16
MAX_PARTICLE_COUNT: Final[int] = 256
SUPPORTED_CANAL_IDS: Final[tuple[str, ...]] = ("posterior", "horizontal", "anterior")
COMMON_SINGLE_CANAL_BPPV_IDS: Final[tuple[str, ...]] = ("posterior", "horizontal")

PARTICLE_FLUID_RUNTIME_V1_STATUS: Final[str] = (
    "particle_fluid_runtime_v1_ready_nonclinical_educational"
)
SINGLE_CANAL_PARTICLE_FLUID_RUNTIME_V1_STATUS: Final[str] = (
    "single_canal_particle_fluid_runtime_v1_ready_nonclinical_educational"
)
MULTIPLE_CANAL_BPPV_TYPE_INVENTORY_V1_STATUS: Final[str] = (
    "multiple_canal_bppv_type_inventory_v1_ready_nonclinical_educational"
)
MULTIPLE_CANAL_EPISODE_PARTICLE_FLUID_RUNTIME_V1_STATUS: Final[str] = (
    "multiple_canal_episode_particle_fluid_runtime_v1_ready_nonclinical_educational"
)
SYNTHETIC_SCALED_LITERAL_PROVENANCE: Final[str] = (
    "synthetic_scaled_non_source_nonclinical"
)
SYNTHETIC_GRAVITY_PROJECTION_POLICY: Final[str] = "synthetic_canal_frame_projection"
HEAD_COUPLED_RUNTIME_PROJECTION_POLICY: Final[str] = (
    "head_coupled_forward_projection_opt_in_runtime"
)
HEAD_COUPLED_RUNTIME_PROJECTION_STATUS: Final[str] = "experimental_unvalidated"
GRAVITY_PROJECTION_POLICIES: Final[tuple[str, ...]] = (
    SYNTHETIC_GRAVITY_PROJECTION_POLICY,
    HEAD_COUPLED_RUNTIME_PROJECTION_POLICY,
)

MANDATORY_COMPONENTS: Final[tuple[str, ...]] = (
    "otoconium_particle_ensemble",
    "canal_geometry",
    "head_maneuver_timeline",
    "fluid_particle_coupling",
    "cupula_response",
    "nystagmus_proxy",
    "visualization_frames",
)

PARTICLE_FLUID_RUNTIME_V1_GUARDS: Final[tuple[str, ...]] = (
    "stdlib_only_imports",
    "synthetic_scaled_literals_only",
    "otoconium_particle_ensemble_required",
    "synthetic_canal_geometry_required",
    "head_maneuver_timeline_required",
    "gravity_projection_required",
    "fluid_particle_coupling_required",
    "cupula_response_required",
    "nystagmus_proxy_required",
    "visualization_frames_required",
    "no_patient_data_or_media_access",
    "no_phi_or_local_dataset_paths",
    "no_source_derived_numeric_parameters",
    "no_source_backed_numeric_fixtures",
    "no_source_derived_geometry",
    "no_physics_engine_or_cfd_dependency",
    "in_memory_report_only",
    "no_diagnostic_laterality_or_recommendation_output",
    "nonclinical_educational_simulation_only",
)

SOURCE_MODEL_ROLES: Final[tuple[str, ...]] = (
    "Bhandari_2021_simulator_concept_reference",
    "Aran_Tapia_2024_particle_fluid_maneuver_comparator",
    "Squires_2004_hydrodynamic_component_blueprint",
    "Hain_2005_clinical_implications_model_context",
    "Rajguru_Ifediba_Rabbitt_3d_biomechanics_context",
    "Bradshaw_2010_geometry_model_context",
    "Rabbitt_2019_biomechanics_context",
)

BLOCKED_PATIENT_OR_CLINICAL_TERMS: Final[tuple[str, ...]] = (
    "mrn",
    "dob",
    "phi",
    "chart",
    "subject",
    "participant",
    "record_path",
    "dataset_path",
    "vng_file",
    "vog_file",
    "real_patient",
    "patient_specific",
    "clinical_recommendation",
    "treatment_plan",
    "diagnosis_output",
    "laterality_inference",
)

PARTICLE_SIZE_CLASSES: Final[tuple[str, ...]] = ("small", "medium", "large")
CANAL_REGION_LABELS_BY_CANAL: Final[dict[str, tuple[str, ...]]] = {
    "posterior": (
        "ampulla",
        "posterior_duct",
        "common_crus",
        "utricle",
    ),
    "horizontal": (
        "ampulla",
        "horizontal_duct",
        "utricular_arm",
        "utricle",
    ),
    "anterior": (
        "ampulla",
        "anterior_duct",
        "common_crus",
        "utricle",
    ),
}
CANAL_REGIONS: Final[tuple[str, ...]] = CANAL_REGION_LABELS_BY_CANAL["posterior"]
KNOWN_CANAL_REGIONS: Final[tuple[str, ...]] = tuple(
    dict.fromkeys(
        region
        for region_labels in CANAL_REGION_LABELS_BY_CANAL.values()
        for region in region_labels
    )
)
CANAL_AXIS_TOKENS: Final[dict[str, str]] = {
    "posterior": "posterior_canal_axis",
    "horizontal": "horizontal_canal_axis",
    "anterior": "anterior_canal_axis",
}
MULTI_CANAL_PARTICLE_FLUID_RUNTIME_V1_STATUS: Final[str] = (
    "multi_canal_particle_fluid_runtime_v1_ready_nonclinical_educational"
)
MULTI_CANAL_RUNTIME_V1_GUARDS: Final[tuple[str, ...]] = (
    "synthetic_canal_selection_only",
    "posterior_horizontal_anterior_scenarios_only",
    "no_left_right_laterality",
    "no_diagnostic_canal_inference",
    "no_treatment_recommendation",
    *PARTICLE_FLUID_RUNTIME_V1_GUARDS,
)
MULTI_CANAL_FAIL_CLOSED_FLAGS: Final[dict[str, bool]] = {
    "source_values_imported": False,
    "source_backed_numeric_fixture_created": False,
    "source_derived_geometry_created": False,
    "physics_engine_dependency_added": False,
    "cfd_solver_dependency_added": False,
    "patient_data_included": False,
    "clinical_output_authorized": False,
    "diagnostic_or_laterality_output_created": False,
    "recommendation_output_created": False,
    "training_code_created": False,
    "metric_reporting_authorized": False,
}
SINGLE_CANAL_RUNTIME_V1_GUARDS: Final[tuple[str, ...]] = (
    "single_canal_isolation_required",
    "posterior_or_horizontal_standalone_only",
    "other_canal_states_absent",
    "no_mixed_canal_episode",
    "no_left_right_laterality",
    "no_diagnostic_canal_inference",
    "no_treatment_recommendation",
    *PARTICLE_FLUID_RUNTIME_V1_GUARDS,
)
SINGLE_CANAL_TEXTBOOK_CONSTRAINT_STATUS: Final[str] = (
    "single_canal_textbook_constraints_ready_nonclinical_educational"
)
SINGLE_CANAL_TEXTBOOK_CONSTRAINT_GUARDS: Final[tuple[str, ...]] = (
    "papers_plus_textbooks_base_layer_required",
    "textbook_anchor_ids_required",
    "posterior_horizontal_only",
    "otoconia_particle_concept_required",
    "endolymph_fluid_coupling_concept_required",
    "canal_geometry_concept_required",
    "cupula_response_concept_required",
    "canal_local_nystagmus_proxy_only",
    "canalolithiasis_particle_transport_proxy_active",
    "cupulolithiasis_split_recorded_without_separate_solver_v1",
    "no_source_derived_numeric_parameters",
    "no_source_derived_geometry",
    "no_diagnostic_laterality_output",
    "no_treatment_recommendation_output",
    "clinician_experience_layer_deferred",
)
SINGLE_CANAL_TEXTBOOK_REQUIRED_COMPONENTS: Final[dict[str, tuple[str, ...]]] = {
    "posterior": (
        *MANDATORY_COMPONENTS,
        "posterior_single_canal_foundation",
        "central_mimic_boundary",
        "source_calibration_guard",
    ),
    "horizontal": (
        *MANDATORY_COMPONENTS,
        "horizontal_single_canal_foundation",
        "central_mimic_boundary",
        "source_calibration_guard",
    ),
}
SINGLE_CANAL_TEXTBOOK_REQUIRED_ANCHORS: Final[dict[str, tuple[str, ...]]] = {
    "posterior": (
        "korean_definition_mechanical_bppv",
        "korean_canal_segment_anatomy",
        "korean_pscc_pathophysiology_foundation",
        "korean_pscc_dix_hallpike_mechanics",
        "korean_pscc_dix_hallpike_flow_to_cupula",
        "korean_pscc_upbeat_torsional_proxy",
        "oxford_biophysics_canal_mechanical_analogue",
        "oxford_positional_nystagmus_vog_context",
    ),
    "horizontal": (
        "korean_definition_mechanical_bppv",
        "korean_canal_segment_anatomy",
        "korean_lscc_roll_test_foundation",
        "korean_lscc_roll_test_timeline",
        "korean_lscc_roll_test_nystagmus_proxy",
        "korean_lscc_roll_test_visualization_context",
        "korean_lscc_head_shaking_jam_context",
        "oxford_biophysics_canal_mechanical_analogue",
    ),
}
SINGLE_CANAL_TEXTBOOK_CANAL_PROFILE_HINTS: Final[dict[str, dict[str, tuple[str, ...] | str]]] = {
    "posterior": {
        "phenotype_id": "textbook_posterior_single_canal_bppv_foundation",
        "required_phase_labels": (
            "posterior_canal_loading",
            "roll_toward_exit",
            "exit_gate_hold",
        ),
        "required_region_labels": (
            "ampulla",
            "posterior_duct",
            "common_crus",
            "utricle",
        ),
        "canal_foundation_component": "posterior_single_canal_foundation",
    },
    "horizontal": {
        "phenotype_id": "textbook_horizontal_single_canal_bppv_foundation",
        "required_phase_labels": (
            "horizontal_canal_loading",
            "horizontal_roll_sequence",
            "horizontal_exit_hold",
        ),
        "required_region_labels": (
            "ampulla",
            "horizontal_duct",
            "utricular_arm",
            "utricle",
        ),
        "canal_foundation_component": "horizontal_single_canal_foundation",
    },
}
SINGLE_CANAL_TEXTBOOK_MECHANISM_CONSTRAINTS: Final[dict[str, tuple[dict[str, object], ...]]] = {
    "posterior": (
        {
            "mechanism_token": "canalolithiasis",
            "runtime_role": "active_particle_transport_proxy",
            "anchor_ids": (
                "korean_pscc_pathophysiology_foundation",
                "korean_pscc_dix_hallpike_flow_to_cupula",
                "vertigo_ch19_bppv_mechanism_summary",
            ),
            "parameter_status": "synthetic_scaled_no_source_values",
        },
        {
            "mechanism_token": "cupulolithiasis",
            "runtime_role": "textbook_split_recorded_boundary_context_only_v1",
            "anchor_ids": (
                "korean_pscc_pathophysiology_foundation",
                "vertigo_ch19_bppv_mechanism_summary",
            ),
            "parameter_status": "separate_solver_not_promoted",
        },
    ),
    "horizontal": (
        {
            "mechanism_token": "canalolithiasis",
            "runtime_role": "active_particle_transport_proxy",
            "anchor_ids": (
                "korean_lscc_roll_test_foundation",
                "korean_lscc_head_shaking_jam_context",
                "vertigo_ch19_bppv_mechanism_summary",
            ),
            "parameter_status": "synthetic_scaled_no_source_values",
        },
        {
            "mechanism_token": "cupulolithiasis",
            "runtime_role": "textbook_split_recorded_boundary_context_only_v1",
            "anchor_ids": (
                "korean_lscc_roll_test_foundation",
                "korean_lscc_head_shaking_jam_context",
                "vertigo_ch19_bppv_mechanism_summary",
            ),
            "parameter_status": "separate_solver_not_promoted",
        },
    ),
}
MULTIPLE_CANAL_TYPE_INVENTORY_V1_GUARDS: Final[tuple[str, ...]] = (
    "source_anchored_type_inventory_only",
    "neutral_labyrinth_site_tokens_only",
    "no_left_right_laterality",
    "no_diagnostic_canal_inference",
    "no_treatment_recommendation",
    "no_patient_specific_scenario_selection",
    "multiple_canal_episode_runtime_not_created_by_inventory",
    *PARTICLE_FLUID_RUNTIME_V1_GUARDS,
)
MULTIPLE_CANAL_EPISODE_RUNTIME_V1_GUARDS: Final[tuple[str, ...]] = (
    "p0_starter_episode_keys_only",
    "independent_canal_site_states_required",
    "shared_neutral_episode_clock_required",
    "neutral_labyrinth_site_tokens_only",
    "axis_separated_proxy_composition_only",
    "no_left_right_laterality",
    "no_diagnostic_canal_inference",
    "no_treatment_recommendation",
    "no_patient_specific_scenario_selection",
    "no_single_canal_particle_count_expansion",
    *PARTICLE_FLUID_RUNTIME_V1_GUARDS,
)
BLOCKED_CANAL_ID_TOKENS: Final[tuple[str, ...]] = (
    "left",
    "right",
    "affected",
    "patient",
    "diagnostic",
    "clinical",
)
MULTIPLE_CANAL_TOPOLOGY_TYPES: Final[tuple[str, ...]] = (
    "same_labyrinth_two_canal",
    "same_labyrinth_three_canal",
    "dual_labyrinth_same_canal",
    "dual_labyrinth_crossed_two_canal",
    "dual_labyrinth_mixed_multi_canal",
)
MULTIPLE_CANAL_MECHANISM_SLOTS: Final[tuple[str, ...]] = (
    "canalithiasis",
    "cupulolithiasis",
)
SUPPORTED_MULTIPLE_CANAL_EPISODE_KEYS: Final[tuple[str, ...]] = (
    "same_labyrinth_posterior_horizontal",
    "dual_labyrinth_bilateral_posterior",
)
MULTIPLE_CANAL_SOURCE_ANCHORS: Final[tuple[dict[str, str], ...]] = (
    {
        "source_key": "von_brevern_2015_barany_mc_bppv_criteria",
        "role": "diagnostic_criteria_bucket_not_runtime_calibration",
        "finding": (
            "Defines lithiasis of multiple canals as positional nystagmus "
            "compatible with canalolithiasis of more than one canal during "
            "positional testing."
        ),
        "url": "https://doi.org/10.3233/VES-150553",
    },
    {
        "source_key": "tomaz_2009_concomitant_different_canals",
        "role": "canal_combination_frequency_context",
        "finding": (
            "Reports posterior-lateral/horizontal involvement as much more "
            "common than anterior-including two-canal combinations."
        ),
        "url": "https://doi.org/10.1177/000348940911800206",
    },
    {
        "source_key": "zhu_2021_objective_findings_mc_bppv",
        "role": "recent_mc_bppv_distribution_context",
        "finding": (
            "Reports ipsilateral posterior-horizontal and bilateral posterior "
            "patterns as common among MC-BPPV patients, with cupulolithiasis "
            "more frequent in MC-BPPV than in single-canal BPPV."
        ),
        "url": "https://doi.org/10.1177/01455613211066679",
    },
    {
        "source_key": "alfarghal_2023_mc_bppv_systematic_review",
        "role": "taxonomy_umbrella_context",
        "finding": (
            "Treats same-labyrinth multi-canal involvement, same canal in two "
            "labyrinths, and different canals across two labyrinths as MC-BPPV "
            "umbrella cases."
        ),
        "url": "https://doi.org/10.3389/fneur.2023.1288150",
    },
)
MULTIPLE_CANAL_SCENARIO_TYPES: Final[tuple[dict[str, object], ...]] = (
    {
        "scenario_key": "same_labyrinth_posterior_horizontal",
        "topology": "same_labyrinth_two_canal",
        "canal_sites": ("labyrinth_1.posterior", "labyrinth_1.horizontal"),
        "canal_ids": ("posterior", "horizontal"),
        "mechanism_slots": (
            "posterior.canalithiasis_or_cupulolithiasis",
            "horizontal.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p0",
        "evidence_summary": (
            "High-priority mixed-canal family; repeatedly reported as the most "
            "common two-canal combination."
        ),
        "runtime_implication": (
            "Build two independent canal-site particle/fluid/cupula states "
            "under one neutral educational episode."
        ),
        "source_anchor_keys": (
            "tomaz_2009_concomitant_different_canals",
            "zhu_2021_objective_findings_mc_bppv",
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
    {
        "scenario_key": "dual_labyrinth_bilateral_posterior",
        "topology": "dual_labyrinth_same_canal",
        "canal_sites": ("labyrinth_1.posterior", "labyrinth_2.posterior"),
        "canal_ids": ("posterior", "posterior"),
        "mechanism_slots": (
            "posterior_site_1.canalithiasis_or_cupulolithiasis",
            "posterior_site_2.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p0",
        "evidence_summary": (
            "High-priority bilateral family; reported as one of the common "
            "MC-BPPV patterns and must not be collapsed into one canal."
        ),
        "runtime_implication": (
            "Build two separate posterior canal-site states with neutral "
            "labyrinth tokens and no left/right inference."
        ),
        "source_anchor_keys": (
            "zhu_2021_objective_findings_mc_bppv",
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
    {
        "scenario_key": "same_labyrinth_posterior_anterior",
        "topology": "same_labyrinth_two_canal",
        "canal_sites": ("labyrinth_1.posterior", "labyrinth_1.anterior"),
        "canal_ids": ("posterior", "anterior"),
        "mechanism_slots": (
            "posterior.canalithiasis_or_cupulolithiasis",
            "anterior.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p1",
        "evidence_summary": (
            "Anterior-including two-canal family; less common than posterior-"
            "horizontal but present in clinical series."
        ),
        "runtime_implication": (
            "Requires anterior canal-site support while keeping output "
            "educational and non-diagnostic."
        ),
        "source_anchor_keys": (
            "tomaz_2009_concomitant_different_canals",
            "zhu_2021_objective_findings_mc_bppv",
        ),
    },
    {
        "scenario_key": "same_labyrinth_horizontal_anterior",
        "topology": "same_labyrinth_two_canal",
        "canal_sites": ("labyrinth_1.horizontal", "labyrinth_1.anterior"),
        "canal_ids": ("horizontal", "anterior"),
        "mechanism_slots": (
            "horizontal.canalithiasis_or_cupulolithiasis",
            "anterior.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p1",
        "evidence_summary": (
            "Anterior-horizontal family; uncommon overall but reported in "
            "multi-canal cohorts."
        ),
        "runtime_implication": (
            "Requires horizontal and anterior canal-site states plus explicit "
            "mechanism slots."
        ),
        "source_anchor_keys": (
            "tomaz_2009_concomitant_different_canals",
            "zhu_2021_objective_findings_mc_bppv",
        ),
    },
    {
        "scenario_key": "same_labyrinth_posterior_horizontal_anterior",
        "topology": "same_labyrinth_three_canal",
        "canal_sites": (
            "labyrinth_1.posterior",
            "labyrinth_1.horizontal",
            "labyrinth_1.anterior",
        ),
        "canal_ids": ("posterior", "horizontal", "anterior"),
        "mechanism_slots": (
            "posterior.canalithiasis_or_cupulolithiasis",
            "horizontal.canalithiasis_or_cupulolithiasis",
            "anterior.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p2",
        "evidence_summary": (
            "Triple-canal same-labyrinth family; structurally possible but "
            "lower priority than two-canal starters."
        ),
        "runtime_implication": (
            "Requires three canal-site states and later nonclinical vector "
            "composition policy."
        ),
        "source_anchor_keys": (
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
    {
        "scenario_key": "dual_labyrinth_bilateral_horizontal",
        "topology": "dual_labyrinth_same_canal",
        "canal_sites": ("labyrinth_1.horizontal", "labyrinth_2.horizontal"),
        "canal_ids": ("horizontal", "horizontal"),
        "mechanism_slots": (
            "horizontal_site_1.canalithiasis_or_cupulolithiasis",
            "horizontal_site_2.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p2",
        "evidence_summary": (
            "Bilateral horizontal family; important for topology coverage but "
            "lower priority than posterior-horizontal and bilateral posterior."
        ),
        "runtime_implication": (
            "Requires two horizontal canal-site states with no patient-side "
            "assignment."
        ),
        "source_anchor_keys": (
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
    {
        "scenario_key": "dual_labyrinth_bilateral_anterior",
        "topology": "dual_labyrinth_same_canal",
        "canal_sites": ("labyrinth_1.anterior", "labyrinth_2.anterior"),
        "canal_ids": ("anterior", "anterior"),
        "mechanism_slots": (
            "anterior_site_1.canalithiasis_or_cupulolithiasis",
            "anterior_site_2.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p3",
        "evidence_summary": (
            "Bilateral anterior family; retained for completeness but low "
            "priority due anterior-canal rarity."
        ),
        "runtime_implication": (
            "Do not prioritize until anterior single-canal behavior is better "
            "validated as an educational proxy."
        ),
        "source_anchor_keys": (
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
    {
        "scenario_key": "dual_labyrinth_crossed_posterior_horizontal",
        "topology": "dual_labyrinth_crossed_two_canal",
        "canal_sites": ("labyrinth_1.posterior", "labyrinth_2.horizontal"),
        "canal_ids": ("posterior", "horizontal"),
        "mechanism_slots": (
            "posterior.canalithiasis_or_cupulolithiasis",
            "horizontal.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p1",
        "evidence_summary": (
            "Cross-labyrinth posterior-horizontal family; reported in "
            "multi-canal literature and must be distinct from same-labyrinth "
            "posterior-horizontal."
        ),
        "runtime_implication": (
            "Requires neutral dual-labyrinth site tokens plus independent "
            "canal-site states."
        ),
        "source_anchor_keys": (
            "tomaz_2009_concomitant_different_canals",
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
    {
        "scenario_key": "dual_labyrinth_crossed_posterior_anterior",
        "topology": "dual_labyrinth_crossed_two_canal",
        "canal_sites": ("labyrinth_1.posterior", "labyrinth_2.anterior"),
        "canal_ids": ("posterior", "anterior"),
        "mechanism_slots": (
            "posterior.canalithiasis_or_cupulolithiasis",
            "anterior.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p2",
        "evidence_summary": (
            "Cross-labyrinth posterior-anterior family; anterior involvement "
            "keeps it below the p0 starters."
        ),
        "runtime_implication": (
            "Requires anterior canal-site behavior and no affected-side "
            "selection."
        ),
        "source_anchor_keys": (
            "tomaz_2009_concomitant_different_canals",
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
    {
        "scenario_key": "dual_labyrinth_crossed_horizontal_anterior",
        "topology": "dual_labyrinth_crossed_two_canal",
        "canal_sites": ("labyrinth_1.horizontal", "labyrinth_2.anterior"),
        "canal_ids": ("horizontal", "anterior"),
        "mechanism_slots": (
            "horizontal.canalithiasis_or_cupulolithiasis",
            "anterior.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p2",
        "evidence_summary": (
            "Cross-labyrinth horizontal-anterior family; retained as a "
            "reported but uncommon two-canal branch."
        ),
        "runtime_implication": (
            "Requires horizontal/anterior canal-site states and mechanism "
            "tracking before composition."
        ),
        "source_anchor_keys": (
            "tomaz_2009_concomitant_different_canals",
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
    {
        "scenario_key": "dual_labyrinth_mixed_multi_canal",
        "topology": "dual_labyrinth_mixed_multi_canal",
        "canal_sites": (
            "labyrinth_1.posterior",
            "labyrinth_1.horizontal",
            "labyrinth_2.posterior",
        ),
        "canal_ids": ("posterior", "horizontal", "posterior"),
        "mechanism_slots": (
            "posterior_site_1.canalithiasis_or_cupulolithiasis",
            "horizontal.canalithiasis_or_cupulolithiasis",
            "posterior_site_2.canalithiasis_or_cupulolithiasis",
        ),
        "implementation_priority": "p3",
        "evidence_summary": (
            "Complex mixed bilateral family; useful as a stress-test class "
            "after p0/p1 scenarios work."
        ),
        "runtime_implication": (
            "Requires N canal-site state composition, conflict-free frame "
            "visualization, and strict nonclinical proxy labeling."
        ),
        "source_anchor_keys": (
            "alfarghal_2023_mc_bppv_systematic_review",
        ),
    },
)


@dataclass(frozen=True)
class OtoconiumParticle:
    """One scaled otoconium particle in normalized canal coordinates."""

    particle_id: int
    size_class: str
    position_norm: float
    velocity_norm_per_step: float = 0.0
    region: str = "ampulla"
    particle_radius_m: float | None = None

    def validate(self) -> "OtoconiumParticle":
        if self.particle_id < 0:
            raise ValueError("particle_id must be nonnegative")
        if self.size_class not in PARTICLE_SIZE_CLASSES:
            raise ValueError("size_class must be one of the synthetic size classes")
        _validate_norm("position_norm", self.position_norm)
        _validate_bounded("velocity_norm_per_step", self.velocity_norm_per_step, -1.0, 1.0)
        if self.region not in KNOWN_CANAL_REGIONS:
            raise ValueError("particle region must be a known canal region")
        if self.particle_radius_m is not None and self.particle_radius_m <= 0.0:
            raise ValueError("particle_radius_m must be > 0 when provided")
        return self

    def as_dict(self) -> dict[str, float | int | str]:
        payload: dict[str, float | int | str] = {
            "particle_id": self.particle_id,
            "size_class": self.size_class,
            "position_norm": self.position_norm,
            "velocity_norm_per_step": self.velocity_norm_per_step,
            "region": self.region,
        }
        if self.particle_radius_m is not None:
            payload["particle_radius_m"] = self.particle_radius_m
        return payload


@dataclass(frozen=True)
class CanalPoint:
    """Synthetic normalized point along a canal centerline."""

    s_norm: float
    x_norm: float
    y_norm: float
    z_norm: float

    def validate(self) -> "CanalPoint":
        _validate_norm("s_norm", self.s_norm)
        for name in ("x_norm", "y_norm", "z_norm"):
            _validate_bounded(name, getattr(self, name), -1.0, 1.0)
        return self

    def as_dict(self) -> dict[str, float]:
        return {
            "s_norm": self.s_norm,
            "x_norm": self.x_norm,
            "y_norm": self.y_norm,
            "z_norm": self.z_norm,
        }


@dataclass(frozen=True)
class CanalRegion:
    """Named normalized canal region boundary."""

    label: str
    start_norm: float
    end_norm: float

    def validate(self) -> "CanalRegion":
        if self.label not in KNOWN_CANAL_REGIONS:
            raise ValueError("canal region label must be known")
        _validate_norm("start_norm", self.start_norm)
        _validate_norm("end_norm", self.end_norm)
        if self.start_norm >= self.end_norm:
            raise ValueError("canal region bounds must be ordered")
        return self

    def contains(self, position_norm: float) -> bool:
        if self.label == "utricle":
            return self.start_norm <= position_norm <= self.end_norm
        return self.start_norm <= position_norm < self.end_norm

    def as_dict(self) -> dict[str, float | str]:
        return {
            "label": self.label,
            "start_norm": self.start_norm,
            "end_norm": self.end_norm,
        }


@dataclass(frozen=True)
class CanalGeometry:
    """Synthetic normalized canal geometry used by the educational runtime."""

    canal_id: str
    centerline: tuple[CanalPoint, ...]
    regions: tuple[CanalRegion, ...]
    cupula_position_norm: float
    utricle_entry_norm: float

    def validate(self) -> "CanalGeometry":
        validate_synthetic_canal_id(self.canal_id)
        if len(self.centerline) < 4:
            raise ValueError("centerline must contain at least four points")
        if tuple(region.label for region in self.regions) != canal_region_labels(self.canal_id):
            raise ValueError("regions must cover the required canal region order")
        previous_s = -1.0
        for point in self.centerline:
            point.validate()
            if point.s_norm <= previous_s:
                raise ValueError("centerline s_norm values must increase")
            previous_s = point.s_norm
        previous_end = 0.0
        for index, region in enumerate(self.regions):
            region.validate()
            if index == 0 and region.start_norm != 0.0:
                raise ValueError("first canal region must start at zero")
            if index > 0 and region.start_norm != previous_end:
                raise ValueError("canal regions must be contiguous")
            previous_end = region.end_norm
        if previous_end != 1.0:
            raise ValueError("last canal region must end at one")
        _validate_norm("cupula_position_norm", self.cupula_position_norm)
        _validate_norm("utricle_entry_norm", self.utricle_entry_norm)
        if not self.cupula_position_norm < self.utricle_entry_norm:
            raise ValueError("cupula must be before the utricle entry in normalized coordinates")
        return self

    def region_for_position(self, position_norm: float) -> str:
        _validate_norm("position_norm", position_norm)
        for region in self.regions:
            if region.contains(position_norm):
                return region.label
        return self.regions[-1].label

    def as_dict(self) -> dict[str, object]:
        return {
            "canal_id": self.canal_id,
            "centerline": [point.as_dict() for point in self.centerline],
            "regions": [region.as_dict() for region in self.regions],
            "cupula_position_norm": self.cupula_position_norm,
            "utricle_entry_norm": self.utricle_entry_norm,
        }


@dataclass(frozen=True)
class HeadPoseStep:
    """One synthetic maneuver timeline step with canal-frame gravity vector."""

    step_index: int
    phase_label: str
    gravity_vector_canal_frame: tuple[float, float, float]

    def validate(self) -> "HeadPoseStep":
        if self.step_index < 0:
            raise ValueError("step_index must be nonnegative")
        if not self.phase_label:
            raise ValueError("phase_label must be present")
        if len(self.gravity_vector_canal_frame) != 3:
            raise ValueError("gravity vector must have three components")
        for component in self.gravity_vector_canal_frame:
            _validate_bounded("gravity_vector_canal_frame component", component, -1.0, 1.0)
        return self

    def as_dict(self) -> dict[str, object]:
        return {
            "step_index": self.step_index,
            "phase_label": self.phase_label,
            "gravity_vector_canal_frame": self.gravity_vector_canal_frame,
        }


@dataclass(frozen=True)
class GravityProjection:
    """Synthetic gravity projection onto the active canal coordinate."""

    along_canal_component: float
    exit_gate_component: float
    projection_policy: str = SYNTHETIC_GRAVITY_PROJECTION_POLICY

    def validate(self) -> "GravityProjection":
        _validate_bounded("along_canal_component", self.along_canal_component, -1.0, 1.0)
        _validate_bounded("exit_gate_component", self.exit_gate_component, -1.0, 1.0)
        if self.projection_policy not in GRAVITY_PROJECTION_POLICIES:
            raise ValueError("gravity projection policy is unsupported")
        return self

    def as_dict(self) -> dict[str, float | str]:
        return {
            "along_canal_component": self.along_canal_component,
            "exit_gate_component": self.exit_gate_component,
            "projection_policy": self.projection_policy,
        }


GravityProjector = Callable[[HeadPoseStep, str], GravityProjection]

# A canal is a curved tube, so the along-canal component of gravity is a
# function of where in the tube the debris sits, not one number per pose. With
# a single axis per canal the drive never changes sign along the lumen and the
# debris can only ever run to an end and pin against it -- there is no lowest
# point for it to settle at. A position-aware projector is handed the
# particle's normalized position so it can project gravity onto the local
# tangent instead.
#
# Optional and off by default: when it is None every caller keeps the
# single-axis behaviour byte for byte.
PositionAwareGravityProjector = Callable[
    [HeadPoseStep, str, float],
    GravityProjection,
]


@dataclass(frozen=True)
class FluidCouplingState:
    """Scaled endolymph coupling state driven by particle motion."""

    bulk_flow_proxy: float = 0.0
    transcupular_pressure_proxy: float = 0.0

    def validate(self) -> "FluidCouplingState":
        _validate_bounded("bulk_flow_proxy", self.bulk_flow_proxy, -1.0, 1.0)
        _validate_bounded(
            "transcupular_pressure_proxy",
            self.transcupular_pressure_proxy,
            -1.0,
            1.0,
        )
        return self

    def as_dict(self) -> dict[str, float]:
        return {
            "bulk_flow_proxy": self.bulk_flow_proxy,
            "transcupular_pressure_proxy": self.transcupular_pressure_proxy,
        }


@dataclass(frozen=True)
class CupulaResponse:
    """Scaled cupula volume-displacement response."""

    volume_displacement_proxy: float = 0.0
    elastic_recoil_proxy: float = 0.0

    def validate(self) -> "CupulaResponse":
        _validate_bounded("volume_displacement_proxy", self.volume_displacement_proxy, -1.0, 1.0)
        _validate_bounded("elastic_recoil_proxy", self.elastic_recoil_proxy, -1.0, 1.0)
        return self

    def as_dict(self) -> dict[str, float]:
        return {
            "volume_displacement_proxy": self.volume_displacement_proxy,
            "elastic_recoil_proxy": self.elastic_recoil_proxy,
        }


@dataclass(frozen=True)
class NystagmusProxy:
    """Nonclinical nystagmus proxy derived from cupula response."""

    slow_phase_velocity_proxy: float = 0.0
    axis_token: str = "posterior_canal_axis"
    direction_token: str = "none"
    proxy_policy: str = "educational_proxy_not_clinical_sign"

    def validate(self) -> "NystagmusProxy":
        _validate_bounded("slow_phase_velocity_proxy", self.slow_phase_velocity_proxy, -1.0, 1.0)
        if self.axis_token not in CANAL_AXIS_TOKENS.values():
            raise ValueError("axis token must stay canal-local")
        if self.direction_token not in (
            "none",
            "canal_aligned_positive",
            "canal_aligned_negative",
        ):
            raise ValueError("direction token must stay canal-local")
        if self.proxy_policy != "educational_proxy_not_clinical_sign":
            raise ValueError("nystagmus proxy policy must remain nonclinical")
        return self

    def as_dict(self) -> dict[str, float | str]:
        return {
            "slow_phase_velocity_proxy": self.slow_phase_velocity_proxy,
            "axis_token": self.axis_token,
            "direction_token": self.direction_token,
            "proxy_policy": self.proxy_policy,
        }


@dataclass(frozen=True)
class ParticleEnsembleSummary:
    """Compact summary for particle ensemble state."""

    particle_count: int
    size_class_counts: dict[str, int]
    region_counts: dict[str, int]
    mean_position_norm: float
    min_position_norm: float
    max_position_norm: float
    mean_velocity_norm_per_step: float

    def as_dict(self) -> dict[str, object]:
        return {
            "particle_count": self.particle_count,
            "size_class_counts": dict(self.size_class_counts),
            "region_counts": dict(self.region_counts),
            "mean_position_norm": self.mean_position_norm,
            "min_position_norm": self.min_position_norm,
            "max_position_norm": self.max_position_norm,
            "mean_velocity_norm_per_step": self.mean_velocity_norm_per_step,
        }


@dataclass(frozen=True)
class VisualizationFrame:
    """Frame-ready in-memory visualization data for the future UI."""

    step_index: int
    phase_label: str
    particle_tracks: tuple[dict[str, float | int | str], ...]
    particle_track_sample: tuple[dict[str, float | int | str], ...]
    region_counts: dict[str, int]
    mean_position_norm: float
    cupula_displacement_proxy: float
    nystagmus_slow_phase_proxy: float

    def as_dict(self) -> dict[str, object]:
        return {
            "step_index": self.step_index,
            "phase_label": self.phase_label,
            "particle_tracks": [dict(item) for item in self.particle_tracks],
            "particle_track_sample": [dict(item) for item in self.particle_track_sample],
            "region_counts": dict(self.region_counts),
            "mean_position_norm": self.mean_position_norm,
            "cupula_displacement_proxy": self.cupula_displacement_proxy,
            "nystagmus_slow_phase_proxy": self.nystagmus_slow_phase_proxy,
        }


@dataclass(frozen=True)
class ParticleFluidState:
    """Full runtime state for particles, fluid, cupula, and proxy observation."""

    particles: tuple[OtoconiumParticle, ...]
    fluid: FluidCouplingState = FluidCouplingState()
    cupula: CupulaResponse = CupulaResponse()
    nystagmus: NystagmusProxy = NystagmusProxy()
    velocity_storage_proxy: float = 0.0

    def validate(self, config: "ParticleFluidRuntimeV1Config") -> "ParticleFluidState":
        if len(self.particles) != config.particle_count:
            raise ValueError("particle count must match runtime config")
        seen_ids: set[int] = set()
        for particle in self.particles:
            particle.validate()
            if particle.particle_id in seen_ids:
                raise ValueError("particle ids must be unique")
            seen_ids.add(particle.particle_id)
        self.fluid.validate()
        self.cupula.validate()
        self.nystagmus.validate()
        _validate_bounded("velocity_storage_proxy", self.velocity_storage_proxy, -1.0, 1.0)
        return self


@dataclass(frozen=True)
class ParticleFluidStepRecord:
    """One executable particle-fluid update record."""

    step_index: int
    head_pose: HeadPoseStep
    gravity_projection: GravityProjection
    before_particle_summary: ParticleEnsembleSummary
    after_particle_summary: ParticleEnsembleSummary
    fluid_coupling: FluidCouplingState
    cupula_response: CupulaResponse
    nystagmus_proxy: NystagmusProxy
    visualization_frame: VisualizationFrame
    literal_provenance: str
    source_value_policy: str
    clinical_output_policy: str

    def as_dict(self) -> dict[str, object]:
        return {
            "step_index": self.step_index,
            "head_pose": self.head_pose.as_dict(),
            "gravity_projection": self.gravity_projection.as_dict(),
            "before_particle_summary": self.before_particle_summary.as_dict(),
            "after_particle_summary": self.after_particle_summary.as_dict(),
            "fluid_coupling": self.fluid_coupling.as_dict(),
            "cupula_response": self.cupula_response.as_dict(),
            "nystagmus_proxy": self.nystagmus_proxy.as_dict(),
            "visualization_frame": self.visualization_frame.as_dict(),
            "literal_provenance": self.literal_provenance,
            "source_value_policy": self.source_value_policy,
            "clinical_output_policy": self.clinical_output_policy,
        }


@dataclass(frozen=True)
class ParticleFluidRuntimeV1Config:
    """Configuration for the scaled nonclinical particle-fluid runtime.

    Physics-grounded size-scaling (opt-in, OFF by default) lets the
    dimensionless ``size_scale`` multiplier be derived from a real
    low-Reynolds settling RATIO ``(a / a_ref) ** 2`` instead of the synthetic
    size-class lookup. When ``physics_grounded_size_scale`` is False (the
    default) behavior is byte-identical to the legacy runtime. The
    ``physics_*`` fields below are SCENARIO / REFERENCE inputs, NOT
    source-calibrated values: ``physics_reference_radius_m`` is a
    reference-not-source-calibrated normalizer and ``physics_confinement_b_m``
    is an optional labelled scenario canal-lumen radius. Note that in the
    unbounded Stokes ratio the dynamic viscosity µ CANCELS, so no viscosity
    value is ever selected for this mode.
    """

    contract_id: str = "particle_fluid_runtime_v1_contract"
    canal_id: str = "posterior"
    literal_provenance: str = SYNTHETIC_SCALED_LITERAL_PROVENANCE
    particle_count: int = DEFAULT_PARTICLE_COUNT
    particle_gravity_gain: float = 0.045
    particle_velocity_memory: float = 0.62
    wall_drag_gain: float = 0.42
    endolymph_feedback_gain: float = 0.11
    fluid_particle_gain: float = 0.85
    fluid_memory: float = 0.58
    pressure_gain: float = 0.72
    cupula_gain: float = 0.68
    cupula_memory: float = 0.66
    velocity_storage_gain: float = 0.74
    velocity_storage_memory: float = 0.52
    source_value_policy: str = "no_source_numeric_values_imported"
    source_geometry_policy: str = "synthetic_normalized_geometry_only"
    materialization_mode: str = "in_memory_only"
    dependency_profile: str = "stdlib_only"
    patient_data_policy: str = "no_patient_data_access"
    clinical_output_policy: str = "nonclinical_proxy_only"
    physics_grounded_size_scale: bool = False
    physics_reference_radius_m: float = 7.5e-6
    physics_confinement_b_m: float | None = None
    physics_particle_radius_m: float | None = None
    # None keeps the legacy ensemble exactly, including its serialization: this
    # field is omitted from as_redacted_dict when unset, so an unchanged caller's
    # config payload stays byte-identical.
    initial_particle_placement: "InitialParticlePlacementV1 | None" = None

    def validate(self) -> "ParticleFluidRuntimeV1Config":
        validate_particle_fluid_runtime_v1_config(self)
        if self.initial_particle_placement is not None:
            self.initial_particle_placement.validate()
        return self

    @property
    def physics_size_scale_applied(self) -> bool:
        return (
            self.physics_grounded_size_scale
            and self.physics_particle_radius_m is not None
        )

    @property
    def effective_size_scale_mode(self) -> str:
        if not self.physics_grounded_size_scale:
            return "synthetic_size_class_default"
        if self.physics_particle_radius_m is None:
            return "synthetic_size_class_fallback_missing_physics_particle_radius_m"
        return "physics_grounded_size_scale_scenario_not_source_calibrated"

    def as_redacted_dict(self) -> dict[str, RuntimeConfigValue]:
        payload: dict[str, RuntimeConfigValue] = {
            "contract_id": self.contract_id,
            "canal_id": self.canal_id,
            "literal_provenance": self.literal_provenance,
            "particle_count": self.particle_count,
            "particle_gravity_gain": self.particle_gravity_gain,
            "particle_velocity_memory": self.particle_velocity_memory,
            "wall_drag_gain": self.wall_drag_gain,
            "endolymph_feedback_gain": self.endolymph_feedback_gain,
            "fluid_particle_gain": self.fluid_particle_gain,
            "fluid_memory": self.fluid_memory,
            "pressure_gain": self.pressure_gain,
            "cupula_gain": self.cupula_gain,
            "cupula_memory": self.cupula_memory,
            "velocity_storage_gain": self.velocity_storage_gain,
            "velocity_storage_memory": self.velocity_storage_memory,
            "source_value_policy": self.source_value_policy,
            "source_geometry_policy": self.source_geometry_policy,
            "materialization_mode": self.materialization_mode,
            "dependency_profile": self.dependency_profile,
            "patient_data_policy": self.patient_data_policy,
            "clinical_output_policy": self.clinical_output_policy,
            # Opt-in physics-grounded size-scaling provenance (OFF by default).
            # These are SCENARIO / REFERENCE inputs, not source-calibrated values.
            "physics_grounded_size_scale": self.physics_grounded_size_scale,
            "physics_reference_radius_m": self.physics_reference_radius_m,
            "physics_confinement_b_m": self.physics_confinement_b_m,
            "physics_particle_radius_m": self.physics_particle_radius_m,
            "physics_size_scale_applied": self.physics_size_scale_applied,
            "effective_size_scale_mode": self.effective_size_scale_mode,
        }
        # Omitted entirely when unset, so the default path's serialized config is
        # byte-identical to before this field existed.
        if self.initial_particle_placement is not None:
            payload["initial_particle_position_norm_range"] = list(
                self.initial_particle_placement.position_norm_range
            )
            payload["initial_particle_placement_centerline_id"] = (
                self.initial_particle_placement.centerline_id
            )
        return payload


@dataclass(frozen=True)
class InitialParticlePlacementV1:
    """Where debris starts, bound to the centerline the band was calibrated on.

    ``position_norm_range`` is normalized arc length -- but s is a coordinate ON A
    CURVE, and this runtime can be driven along two different ones: the synthetic
    centerline carried by ``CanalGeometry``, or a rendered/measured centerline
    supplied by a caller's ``head_coupled_position_projector``. The SAME s means a
    different anatomical place on each.

    That is not hypothetical. A band measured on the D1F rendered horizontal
    centerline was briefly promoted to a global default; on the synthetic
    horizontal canal, whose equilibria sit elsewhere, it drained 21 of 64
    particles into the utricle where the textbook contract expects 4, and cut the
    non-ampullary arm from 60/64 to 43/64. The numbers were right. The curve they
    belonged to was not.

    So a band never travels alone: it names the centerline it was calibrated on,
    and the runtime refuses to apply it unless that centerline is the one actually
    driving the debris.
    """

    position_norm_range: tuple[float, float]
    centerline_id: str

    def validate(self) -> "InitialParticlePlacementV1":
        start, end = self.position_norm_range
        if not 0.0 <= start < end <= 1.0:
            raise ValueError(
                "initial particle placement position_norm_range must satisfy "
                f"0.0 <= start < end <= 1.0; got ({start}, {end})"
            )
        if not self.centerline_id:
            raise ValueError(
                "initial particle placement must name the centerline its band was "
                "calibrated on"
            )
        return self


# The centerline CanalGeometry carries. A placement naming this is applied on the
# default drive; a placement naming anything else requires the caller to supply
# the projector that reads its centerline.
SYNTHETIC_NORMALIZED_CENTERLINE_ID: Final[str] = (
    "synthetic_normalized_canal_centerline_v1"
)
# The ampullary-duct band, unchanged since this runtime was written. It is the
# valid default FOR THE SYNTHETIC CENTERLINE, not a universal constant: it is what
# the 60/64 non-ampullary-arm textbook contract is measured against.
DEFAULT_INITIAL_POSITION_NORM_RANGE: Final[tuple[float, float]] = (0.035, 0.145)


@dataclass(frozen=True)
class ParticleFluidRuntimeV1Report:
    """Fail-closed in-memory report for particle-fluid educational runtime v1."""

    status: str
    config: dict[str, RuntimeConfigValue]
    mandatory_component_status: dict[str, bool]
    source_weighted_modeling_summary: dict[str, object]
    paper_8_cupulolithiasis_nonruntime_design_surface: dict[str, object]
    representative_bppv_scenario_design_catalog: dict[str, object]
    source_model_roles: tuple[str, ...]
    canal_geometry: dict[str, object]
    maneuver_timeline: tuple[dict[str, object], ...]
    initial_particle_summary: dict[str, object]
    final_particle_summary: dict[str, object]
    final_fluid_coupling: dict[str, float]
    final_cupula_response: dict[str, float]
    final_nystagmus_proxy: dict[str, float | str]
    step_records: tuple[ParticleFluidStepRecord, ...]
    step_count: int
    particle_count: int
    visualization_frame_count: int
    guard_results: tuple[str, ...]
    particle_fluid_runtime_v1_created: bool
    otoconium_particle_ensemble_created: bool
    canal_geometry_created: bool
    head_maneuver_timeline_created: bool
    gravity_projection_created: bool
    fluid_particle_coupling_created: bool
    cupula_response_created: bool
    nystagmus_proxy_created: bool
    visualization_frames_created: bool
    synthetic_scaled_literals_used: bool
    source_values_imported: bool
    source_backed_numeric_fixture_created: bool
    source_derived_geometry_created: bool
    physics_engine_dependency_added: bool
    cfd_solver_dependency_added: bool
    patient_data_included: bool
    data_files_written: bool
    clinical_output_authorized: bool
    diagnostic_or_laterality_output_created: bool
    recommendation_output_created: bool
    training_code_created: bool
    metric_reporting_authorized: bool

    def as_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "config": dict(self.config),
            "mandatory_component_status": dict(self.mandatory_component_status),
            "source_weighted_modeling_summary": dict(self.source_weighted_modeling_summary),
            PAPER_8_RUNTIME_REPORT_SURFACE_FIELD: dict(
                self.paper_8_cupulolithiasis_nonruntime_design_surface
            ),
            REPRESENTATIVE_SCENARIO_CATALOG_FIELD: dict(
                self.representative_bppv_scenario_design_catalog
            ),
            "source_model_roles": list(self.source_model_roles),
            "canal_geometry": dict(self.canal_geometry),
            "maneuver_timeline": [dict(step) for step in self.maneuver_timeline],
            "initial_particle_summary": dict(self.initial_particle_summary),
            "final_particle_summary": dict(self.final_particle_summary),
            "final_fluid_coupling": dict(self.final_fluid_coupling),
            "final_cupula_response": dict(self.final_cupula_response),
            "final_nystagmus_proxy": dict(self.final_nystagmus_proxy),
            "step_records": [record.as_dict() for record in self.step_records],
            "step_count": self.step_count,
            "particle_count": self.particle_count,
            "visualization_frame_count": self.visualization_frame_count,
            "guard_results": list(self.guard_results),
            "particle_fluid_runtime_v1_created": self.particle_fluid_runtime_v1_created,
            "otoconium_particle_ensemble_created": self.otoconium_particle_ensemble_created,
            "canal_geometry_created": self.canal_geometry_created,
            "head_maneuver_timeline_created": self.head_maneuver_timeline_created,
            "gravity_projection_created": self.gravity_projection_created,
            "fluid_particle_coupling_created": self.fluid_particle_coupling_created,
            "cupula_response_created": self.cupula_response_created,
            "nystagmus_proxy_created": self.nystagmus_proxy_created,
            "visualization_frames_created": self.visualization_frames_created,
            "synthetic_scaled_literals_used": self.synthetic_scaled_literals_used,
            "source_values_imported": self.source_values_imported,
            "source_backed_numeric_fixture_created": self.source_backed_numeric_fixture_created,
            "source_derived_geometry_created": self.source_derived_geometry_created,
            "physics_engine_dependency_added": self.physics_engine_dependency_added,
            "cfd_solver_dependency_added": self.cfd_solver_dependency_added,
            "patient_data_included": self.patient_data_included,
            "data_files_written": self.data_files_written,
            "clinical_output_authorized": self.clinical_output_authorized,
            "diagnostic_or_laterality_output_created": (
                self.diagnostic_or_laterality_output_created
            ),
            "recommendation_output_created": self.recommendation_output_created,
            "training_code_created": self.training_code_created,
            "metric_reporting_authorized": self.metric_reporting_authorized,
        }


def build_particle_fluid_runtime_v1_report(
    config: ParticleFluidRuntimeV1Config | None = None,
    geometry: CanalGeometry | None = None,
    timeline: tuple[HeadPoseStep, ...] | None = None,
    initial_state: ParticleFluidState | None = None,
    head_coupled_projection_projector: GravityProjector | None = None,
    head_coupled_position_projector: PositionAwareGravityProjector | None = None,
) -> ParticleFluidRuntimeV1Report:
    """Run the deterministic particle-fluid runtime and return an in-memory report."""

    active_config = (config or ParticleFluidRuntimeV1Config()).validate()
    active_geometry = (geometry or build_synthetic_canal_geometry(active_config.canal_id)).validate()
    if active_geometry.canal_id != active_config.canal_id:
        raise ValueError("runtime config canal_id must match canal geometry")
    # A placement's band is only meaningful on the centerline it was measured on.
    # Without a position projector the debris is driven along the geometry's own
    # synthetic centerline, so a band calibrated elsewhere would silently address
    # different anatomy -- the exact way a D1F-calibrated band, promoted to the
    # generic path, drained the utricle. Refuse rather than reinterpret.
    placement = active_config.initial_particle_placement
    if (
        placement is not None
        and placement.centerline_id != SYNTHETIC_NORMALIZED_CENTERLINE_ID
        and head_coupled_position_projector is None
    ):
        raise ValueError(
            "initial particle placement was calibrated for a different centerline "
            f"({placement.centerline_id!r}); it requires the "
            "head_coupled_position_projector that reads that centerline, but the "
            "run would use the synthetic geometry centerline "
            f"({SYNTHETIC_NORMALIZED_CENTERLINE_ID!r})"
        )
    active_timeline = tuple(timeline or build_default_head_maneuver_timeline(active_config.canal_id))
    validate_head_maneuver_timeline(active_timeline)
    active_state = (
        initial_state
        or ParticleFluidState(build_initial_particle_ensemble(active_config, active_geometry))
    ).validate(active_config)
    initial_summary = summarize_particles(active_state.particles, active_geometry)
    source_weighted_summary = _build_source_weighted_modeling_summary()
    paper_8_design_surface = build_bppv_paper_8_runtime_report_surface()
    representative_scenario_catalog = (
        build_representative_bppv_scenario_design_catalog_surface()
    )
    step_records, final_state = _build_step_records(
        active_config,
        active_geometry,
        active_timeline,
        active_state,
        head_coupled_projection_projector=head_coupled_projection_projector,
        head_coupled_position_projector=head_coupled_position_projector,
    )
    validation_errors = validate_particle_fluid_runtime_v1_report(step_records)
    if validation_errors:
        raise ValueError("; ".join(validation_errors))
    final_summary = summarize_particles(final_state.particles, active_geometry)
    runtime_config = active_config.as_redacted_dict()
    if head_coupled_projection_projector is not None:
        runtime_config = dict(runtime_config)
        runtime_config["head_coupled_projection_enabled"] = True
        runtime_config["gravity_projection_policy"] = (
            HEAD_COUPLED_RUNTIME_PROJECTION_POLICY
        )
        runtime_config["head_coupled_projection_status"] = (
            HEAD_COUPLED_RUNTIME_PROJECTION_STATUS
        )
        runtime_config["default_gravity_projection_replaced"] = True
    return ParticleFluidRuntimeV1Report(
        status=PARTICLE_FLUID_RUNTIME_V1_STATUS,
        config=runtime_config,
        mandatory_component_status={component: True for component in MANDATORY_COMPONENTS},
        source_weighted_modeling_summary=source_weighted_summary,
        paper_8_cupulolithiasis_nonruntime_design_surface=paper_8_design_surface,
        representative_bppv_scenario_design_catalog=representative_scenario_catalog,
        source_model_roles=SOURCE_MODEL_ROLES,
        canal_geometry=active_geometry.as_dict(),
        maneuver_timeline=tuple(step.as_dict() for step in active_timeline),
        initial_particle_summary=initial_summary.as_dict(),
        final_particle_summary=final_summary.as_dict(),
        final_fluid_coupling=final_state.fluid.as_dict(),
        final_cupula_response=final_state.cupula.as_dict(),
        final_nystagmus_proxy=final_state.nystagmus.as_dict(),
        step_records=step_records,
        step_count=len(step_records),
        particle_count=active_config.particle_count,
        visualization_frame_count=len(step_records),
        guard_results=PARTICLE_FLUID_RUNTIME_V1_GUARDS,
        particle_fluid_runtime_v1_created=True,
        otoconium_particle_ensemble_created=True,
        canal_geometry_created=True,
        head_maneuver_timeline_created=True,
        gravity_projection_created=True,
        fluid_particle_coupling_created=True,
        cupula_response_created=True,
        nystagmus_proxy_created=True,
        visualization_frames_created=True,
        synthetic_scaled_literals_used=True,
        source_values_imported=False,
        source_backed_numeric_fixture_created=False,
        source_derived_geometry_created=False,
        physics_engine_dependency_added=False,
        cfd_solver_dependency_added=False,
        patient_data_included=False,
        data_files_written=False,
        clinical_output_authorized=False,
        diagnostic_or_laterality_output_created=False,
        recommendation_output_created=False,
        training_code_created=False,
        metric_reporting_authorized=False,
    )


def build_single_canal_textbook_constraint_profile(canal_id: str) -> dict[str, object]:
    """Return the textbook-backed foundation constraints for one common canal.

    The profile is a source-traceability layer. It records which textbook
    anchors justify each runtime structure, but it does not import source
    values, create source-derived geometry, or emit clinical interpretation.
    """

    active_canal_id = validate_common_single_canal_bppv_id(canal_id)
    source_map = build_textbook_foundation_source_map()
    validation_errors = validate_textbook_foundation_source_map(source_map)
    if validation_errors:
        raise ValueError("; ".join(validation_errors))

    anchor_rows = tuple(_validated_textbook_anchor_rows(source_map))
    anchor_ids = {str(row["anchor_id"]) for row in anchor_rows}
    required_anchor_ids = SINGLE_CANAL_TEXTBOOK_REQUIRED_ANCHORS[active_canal_id]
    missing_required_anchor_ids = tuple(
        anchor_id for anchor_id in required_anchor_ids if anchor_id not in anchor_ids
    )
    if missing_required_anchor_ids:
        raise ValueError(
            "single-canal textbook profile missing anchors: "
            f"{missing_required_anchor_ids}"
        )

    required_components = SINGLE_CANAL_TEXTBOOK_REQUIRED_COMPONENTS[active_canal_id]
    component_anchor_ids = {
        component: _textbook_anchor_ids_for_component(
            anchor_rows,
            component=component,
            canal_id=active_canal_id,
        )
        for component in required_components
    }
    missing_components = tuple(
        component for component, ids in component_anchor_ids.items() if not ids
    )
    if missing_components:
        raise ValueError(
            "single-canal textbook profile missing component anchors: "
            f"{missing_components}"
        )

    mechanism_constraints = _textbook_mechanism_constraints_for_canal(
        active_canal_id,
        anchor_ids,
    )
    profile_hints = SINGLE_CANAL_TEXTBOOK_CANAL_PROFILE_HINTS[active_canal_id]
    canal_specific_anchor_ids = tuple(
        str(row["anchor_id"])
        for row in anchor_rows
        if row.get("canal_scope") == active_canal_id
    )
    source_keys = tuple(
        sorted(
            {
                str(row["source_key"])
                for row in anchor_rows
                if str(row["anchor_id"]) in set(required_anchor_ids)
                or row.get("canal_scope") in {active_canal_id, "all_canals"}
            }
        )
    )
    textbook_summary = {
        "status": source_map["status"],
        "source_map_date": source_map["source_map_date"],
        "base_textbook_keys": list(BASE_TEXTBOOK_KEYS),
        "canonical_ingestion_surfaces": list(source_map["canonical_ingestion_surfaces"]),
        "anchor_count": source_map["anchor_count"],
        "korean_typed_markdown_count": source_map["korean_typed_markdown_count"],
        "vertigo_imbalance_content_chunk_count": source_map[
            "vertigo_imbalance_content_chunk_count"
        ],
    }
    return {
        "status": SINGLE_CANAL_TEXTBOOK_CONSTRAINT_STATUS,
        "canal_id": active_canal_id,
        "phenotype_id": profile_hints["phenotype_id"],
        "foundation_layer": "papers_plus_textbooks",
        "advanced_layer": "clinician_experience_deferred",
        "common_single_canal_bppv_ids": list(COMMON_SINGLE_CANAL_BPPV_IDS),
        "required_runtime_components": list(required_components),
        "component_anchor_ids": {
            component: list(ids) for component, ids in component_anchor_ids.items()
        },
        "required_anchor_ids": list(required_anchor_ids),
        "canal_specific_anchor_ids": list(canal_specific_anchor_ids),
        "textbook_source_keys": list(source_keys),
        "required_phase_labels": list(profile_hints["required_phase_labels"]),
        "required_region_labels": list(profile_hints["required_region_labels"]),
        "canal_foundation_component": profile_hints["canal_foundation_component"],
        "mechanism_constraints": mechanism_constraints,
        "active_runtime_mechanism": "canalolithiasis_particle_transport_proxy",
        "cupulolithiasis_runtime_status": (
            "textbook_split_recorded_boundary_context_only_no_separate_solver_v1"
        ),
        "textbook_foundation_summary": textbook_summary,
        "guard_results": list(SINGLE_CANAL_TEXTBOOK_CONSTRAINT_GUARDS),
        "runtime_constraint_flags": {
            "textbook_constraint_profile_created": True,
            "canalolithiasis_particle_transport_proxy_created": True,
            "cupulolithiasis_separate_solver_created": False,
        },
        "fail_closed_boundary": {
            **TEXTBOOK_FAIL_CLOSED_BOUNDARY,
            "cupulolithiasis_separate_solver_created": False,
            "clinical_output_authorized": False,
            "diagnostic_or_laterality_output_created": False,
            "recommendation_output_created": False,
            "patient_data_included": False,
        },
        "source_derived_numeric_parameters_promoted": False,
        "source_derived_geometry_promoted": False,
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "recommendation_output_created": False,
        "patient_data_included": False,
    }


def build_single_canal_particle_fluid_runtime_v1_report(
    canal_id: str = "posterior",
    particle_count: int = DEFAULT_PARTICLE_COUNT,
) -> dict[str, object]:
    """Build a full isolated posterior or horizontal educational BPPV scenario."""

    active_canal_id = validate_common_single_canal_bppv_id(canal_id)
    config = ParticleFluidRuntimeV1Config(
        canal_id=active_canal_id,
        particle_count=particle_count,
    ).validate()
    runtime_report = build_particle_fluid_runtime_v1_report(config=config).as_dict()
    textbook_constraint_profile = build_single_canal_textbook_constraint_profile(
        active_canal_id
    )
    excluded_canal_ids = [
        candidate for candidate in SUPPORTED_CANAL_IDS if candidate != active_canal_id
    ]
    return {
        "status": SINGLE_CANAL_PARTICLE_FLUID_RUNTIME_V1_STATUS,
        "scenario_mode": "isolated_common_single_canal_bppv_educational",
        "canal_id": active_canal_id,
        "canal_ids_included": [active_canal_id],
        "excluded_canal_ids": excluded_canal_ids,
        "common_single_canal_bppv_ids": list(COMMON_SINGLE_CANAL_BPPV_IDS),
        "isolated_canal_assumption": True,
        "other_canal_states_created": False,
        "mixed_canal_episode_created": False,
        "multi_canal_output_created": False,
        "posterior_or_horizontal_standalone_only": True,
        "textbook_constraint_profile": textbook_constraint_profile,
        "textbook_constraint_status": textbook_constraint_profile["status"],
        "textbook_backed_single_canal_constraint_created": True,
        "active_runtime_mechanism": textbook_constraint_profile["active_runtime_mechanism"],
        "cupulolithiasis_runtime_status": textbook_constraint_profile[
            "cupulolithiasis_runtime_status"
        ],
        "runtime_report": runtime_report,
        "final_particle_summary": dict(runtime_report["final_particle_summary"]),
        "final_fluid_coupling": dict(runtime_report["final_fluid_coupling"]),
        "final_cupula_response": dict(runtime_report["final_cupula_response"]),
        "final_nystagmus_proxy": dict(runtime_report["final_nystagmus_proxy"]),
        "final_visualization_frame": dict(runtime_report["step_records"][-1]["visualization_frame"]),
        "source_weighted_modeling_summary": dict(
            runtime_report["source_weighted_modeling_summary"]
        ),
        PAPER_8_RUNTIME_REPORT_SURFACE_FIELD: dict(
            runtime_report[PAPER_8_RUNTIME_REPORT_SURFACE_FIELD]
        ),
        REPRESENTATIVE_SCENARIO_CATALOG_FIELD: dict(
            runtime_report[REPRESENTATIVE_SCENARIO_CATALOG_FIELD]
        ),
        "guard_results": list(SINGLE_CANAL_RUNTIME_V1_GUARDS),
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "recommendation_output_created": False,
        "patient_data_included": False,
        "source_derived_numeric_parameters_promoted": False,
        "source_derived_geometry_promoted": False,
    }


def build_multi_canal_particle_fluid_runtime_v1_report(
    particle_count: int = DEFAULT_PARTICLE_COUNT,
) -> dict[str, object]:
    """Build a compact educational scenario catalog for all supported canals."""

    scenario_summaries: dict[str, dict[str, object]] = {}
    source_weighted_summary: dict[str, object] | None = None
    paper_8_design_surface: dict[str, object] | None = None
    representative_scenario_catalog: dict[str, object] | None = None
    for canal_id in SUPPORTED_CANAL_IDS:
        config = ParticleFluidRuntimeV1Config(
            canal_id=canal_id,
            particle_count=particle_count,
        ).validate()
        report = build_particle_fluid_runtime_v1_report(config=config).as_dict()
        if source_weighted_summary is None:
            source_weighted_summary = dict(report["source_weighted_modeling_summary"])
        if paper_8_design_surface is None:
            paper_8_design_surface = dict(report[PAPER_8_RUNTIME_REPORT_SURFACE_FIELD])
        if representative_scenario_catalog is None:
            representative_scenario_catalog = dict(
                report[REPRESENTATIVE_SCENARIO_CATALOG_FIELD]
            )
        scenario_summaries[canal_id] = {
            "status": report["status"],
            "config": dict(report["config"]),
            "canal_geometry": dict(report["canal_geometry"]),
            "maneuver_timeline": [dict(step) for step in report["maneuver_timeline"]],
            "initial_particle_summary": dict(report["initial_particle_summary"]),
            "final_particle_summary": dict(report["final_particle_summary"]),
            "final_fluid_coupling": dict(report["final_fluid_coupling"]),
            "final_cupula_response": dict(report["final_cupula_response"]),
            "final_nystagmus_proxy": dict(report["final_nystagmus_proxy"]),
            "final_visualization_frame": dict(
                report["step_records"][-1]["visualization_frame"]
            ),
            "step_count": report["step_count"],
            "particle_count": report["particle_count"],
            "visualization_frame_count": report["visualization_frame_count"],
            "mandatory_component_status": dict(report["mandatory_component_status"]),
        }
    return {
        "status": MULTI_CANAL_PARTICLE_FLUID_RUNTIME_V1_STATUS,
        "scenario_count": len(SUPPORTED_CANAL_IDS),
        "canal_ids": list(SUPPORTED_CANAL_IDS),
        "scenario_summaries": scenario_summaries,
        "mandatory_component_status": {component: True for component in MANDATORY_COMPONENTS},
        "source_weighted_modeling_summary": source_weighted_summary or {},
        PAPER_8_RUNTIME_REPORT_SURFACE_FIELD: paper_8_design_surface or {},
        REPRESENTATIVE_SCENARIO_CATALOG_FIELD: representative_scenario_catalog or {},
        "guard_results": list(MULTI_CANAL_RUNTIME_V1_GUARDS),
        "fail_closed_flags": dict(MULTI_CANAL_FAIL_CLOSED_FLAGS),
        "all_scenarios_share_particle_fluid_spine": True,
        "synthetic_canal_selection_only": True,
        "no_left_right_laterality": True,
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "recommendation_output_created": False,
        "patient_data_included": False,
        "source_derived_numeric_parameters_promoted": False,
        "source_derived_geometry_promoted": False,
    }


def build_multiple_canal_bppv_type_inventory_v1_report() -> dict[str, object]:
    """Return source-anchored multiple-canal BPPV type candidates for runtime work."""

    scenario_types = [
        _multiple_canal_scenario_type_as_dict(scenario_type)
        for scenario_type in MULTIPLE_CANAL_SCENARIO_TYPES
    ]
    return {
        "status": MULTIPLE_CANAL_BPPV_TYPE_INVENTORY_V1_STATUS,
        "taxonomy_axes": {
            "topology": list(MULTIPLE_CANAL_TOPOLOGY_TYPES),
            "canal_site": [
                "posterior",
                "horizontal",
                "anterior",
                "neutral_labyrinth_1",
                "neutral_labyrinth_2",
            ],
            "mechanism": list(MULTIPLE_CANAL_MECHANISM_SLOTS),
            "implementation_priority": ["p0", "p1", "p2", "p3"],
        },
        "scenario_type_count": len(scenario_types),
        "scenario_types": scenario_types,
        "next_runtime_starter_scenario_keys": [
            "same_labyrinth_posterior_horizontal",
            "dual_labyrinth_bilateral_posterior",
        ],
        "source_anchors": [dict(anchor) for anchor in MULTIPLE_CANAL_SOURCE_ANCHORS],
        "guard_results": list(MULTIPLE_CANAL_TYPE_INVENTORY_V1_GUARDS),
        "runtime_design_requirement": (
            "multiple_canal_episode_must_build_independent_canal_site_states_under_one_"
            "neutral_nonclinical_episode"
        ),
        "neutral_labyrinth_site_tokens_only": True,
        "multiple_canal_episode_runtime_created": False,
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "recommendation_output_created": False,
        "patient_data_included": False,
        "source_derived_numeric_parameters_promoted": False,
        "source_derived_geometry_promoted": False,
    }


def build_multiple_canal_particle_fluid_episode_v1_report(
    scenario_key: str = "same_labyrinth_posterior_horizontal",
    particle_count: int = DEFAULT_PARTICLE_COUNT,
) -> dict[str, object]:
    """Build a first same-labyrinth multiple-canal educational episode."""

    scenario_type = _get_supported_multiple_canal_episode_type(scenario_key)
    canal_sites = tuple(str(site) for site in scenario_type["canal_sites"])
    canal_ids = tuple(str(canal_id) for canal_id in scenario_type["canal_ids"])
    mechanism_slots = tuple(str(slot) for slot in scenario_type["mechanism_slots"])

    site_summaries: dict[str, dict[str, object]] = {}
    source_weighted_summary: dict[str, object] | None = None
    paper_8_design_surface: dict[str, object] | None = None
    representative_scenario_catalog: dict[str, object] | None = None
    shared_step_count: int | None = None
    for canal_site, canal_id, mechanism_slot in zip(canal_sites, canal_ids, mechanism_slots):
        report = build_particle_fluid_runtime_v1_report(
            config=ParticleFluidRuntimeV1Config(
                canal_id=canal_id,
                particle_count=particle_count,
            ).validate()
        ).as_dict()
        if paper_8_design_surface is None:
            paper_8_design_surface = dict(report[PAPER_8_RUNTIME_REPORT_SURFACE_FIELD])
        if representative_scenario_catalog is None:
            representative_scenario_catalog = dict(
                report[REPRESENTATIVE_SCENARIO_CATALOG_FIELD]
            )
        if shared_step_count is None:
            shared_step_count = int(report["step_count"])
        elif shared_step_count != int(report["step_count"]):
            raise ValueError("multiple-canal episode sites must share one step count")
        if source_weighted_summary is None:
            source_weighted_summary = dict(report["source_weighted_modeling_summary"])
        site_summaries[canal_site] = _build_canal_site_episode_summary(
            canal_site=canal_site,
            mechanism_slot=mechanism_slot,
            runtime_report=report,
        )

    if shared_step_count is None:
        raise ValueError("multiple-canal episode must include at least one canal site")

    episode_frames = _build_multiple_canal_episode_frames(
        site_summaries=site_summaries,
        step_count=shared_step_count,
    )
    final_frame = episode_frames[-1]
    topology = str(scenario_type["topology"])
    same_labyrinth_episode_created = topology.startswith("same_labyrinth")
    dual_labyrinth_episode_created = topology.startswith("dual_labyrinth")
    return {
        "status": MULTIPLE_CANAL_EPISODE_PARTICLE_FLUID_RUNTIME_V1_STATUS,
        "scenario_key": scenario_type["scenario_key"],
        "scenario_type": _multiple_canal_scenario_type_as_dict(scenario_type),
        "scenario_mode": f"{topology}_particle_fluid_episode_educational",
        "topology": topology,
        "canal_sites": list(canal_sites),
        "canal_ids": list(canal_ids),
        "neutral_labyrinth_tokens": sorted({site.split(".")[0] for site in canal_sites}),
        "mechanism_slots": list(mechanism_slots),
        "site_summaries": site_summaries,
        "canal_site_state_count": len(site_summaries),
        "shared_episode_clock_step_count": shared_step_count,
        "episode_frame_count": len(episode_frames),
        "episode_frames": episode_frames,
        "final_episode_frame": final_frame,
        "final_axis_separated_nystagmus_proxy": final_frame[
            "axis_separated_nystagmus_proxy"
        ],
        "particle_count_per_canal_site": particle_count,
        "total_particle_count": particle_count * len(site_summaries),
        "mandatory_component_status": {component: True for component in MANDATORY_COMPONENTS},
        "source_weighted_modeling_summary": source_weighted_summary or {},
        PAPER_8_RUNTIME_REPORT_SURFACE_FIELD: paper_8_design_surface or {},
        REPRESENTATIVE_SCENARIO_CATALOG_FIELD: representative_scenario_catalog or {},
        "guard_results": list(MULTIPLE_CANAL_EPISODE_RUNTIME_V1_GUARDS),
        "independent_canal_site_states_created": True,
        "same_labyrinth_episode_created": same_labyrinth_episode_created,
        "dual_labyrinth_episode_created": dual_labyrinth_episode_created,
        "multiple_canal_episode_runtime_created": True,
        "shared_neutral_episode_clock_created": True,
        "axis_separated_proxy_composition_created": True,
        "single_canal_particle_count_expansion_used": False,
        "neutral_labyrinth_site_tokens_only": True,
        "no_left_right_laterality": True,
        "clinical_output_authorized": False,
        "diagnostic_or_laterality_output_created": False,
        "recommendation_output_created": False,
        "patient_data_included": False,
        "source_derived_numeric_parameters_promoted": False,
        "source_derived_geometry_promoted": False,
    }


def _multiple_canal_scenario_type_as_dict(
    scenario_type: dict[str, object],
) -> dict[str, object]:
    _validate_multiple_canal_scenario_type(scenario_type)
    return {
        "scenario_key": scenario_type["scenario_key"],
        "topology": scenario_type["topology"],
        "canal_sites": list(scenario_type["canal_sites"]),
        "canal_ids": list(scenario_type["canal_ids"]),
        "mechanism_slots": list(scenario_type["mechanism_slots"]),
        "implementation_priority": scenario_type["implementation_priority"],
        "evidence_summary": scenario_type["evidence_summary"],
        "runtime_implication": scenario_type["runtime_implication"],
        "source_anchor_keys": list(scenario_type["source_anchor_keys"]),
    }


def _validate_multiple_canal_scenario_type(scenario_type: dict[str, object]) -> None:
    required_fields = (
        "scenario_key",
        "topology",
        "canal_sites",
        "canal_ids",
        "mechanism_slots",
        "implementation_priority",
        "evidence_summary",
        "runtime_implication",
        "source_anchor_keys",
    )
    missing_fields = tuple(field for field in required_fields if field not in scenario_type)
    if missing_fields:
        raise ValueError(f"multiple canal scenario type missing fields: {missing_fields}")

    scenario_key = scenario_type["scenario_key"]
    topology = scenario_type["topology"]
    canal_sites = scenario_type["canal_sites"]
    canal_ids = scenario_type["canal_ids"]
    mechanism_slots = scenario_type["mechanism_slots"]
    priority = scenario_type["implementation_priority"]
    source_anchor_keys = scenario_type["source_anchor_keys"]

    if not isinstance(scenario_key, str) or not scenario_key:
        raise ValueError("multiple canal scenario key must be a nonempty string")
    if _contains_blocked_site_token(scenario_key):
        raise ValueError("multiple canal scenario key must not include laterality tokens")
    if topology not in MULTIPLE_CANAL_TOPOLOGY_TYPES:
        raise ValueError("multiple canal topology must be a known topology token")
    if not isinstance(canal_sites, tuple) or len(canal_sites) < 2:
        raise ValueError("multiple canal scenario must include at least two canal sites")
    if not isinstance(canal_ids, tuple) or len(canal_ids) != len(canal_sites):
        raise ValueError("canal_ids must align with canal_sites")
    if not isinstance(mechanism_slots, tuple) or len(mechanism_slots) != len(canal_sites):
        raise ValueError("mechanism_slots must align with canal_sites")
    if priority not in ("p0", "p1", "p2", "p3"):
        raise ValueError("implementation priority must be p0, p1, p2, or p3")
    if not isinstance(source_anchor_keys, tuple) or not source_anchor_keys:
        raise ValueError("source_anchor_keys must not be empty")

    known_source_keys = {anchor["source_key"] for anchor in MULTIPLE_CANAL_SOURCE_ANCHORS}
    for source_anchor_key in source_anchor_keys:
        if source_anchor_key not in known_source_keys:
            raise ValueError("source anchor key must exist in source anchors")

    for canal_site, canal_id, mechanism_slot in zip(canal_sites, canal_ids, mechanism_slots):
        if not isinstance(canal_site, str) or not canal_site:
            raise ValueError("canal site token must be a nonempty string")
        if _contains_blocked_site_token(canal_site):
            raise ValueError("canal site token must stay neutral")
        site_parts = canal_site.split(".")
        if len(site_parts) != 2 or site_parts[0] not in ("labyrinth_1", "labyrinth_2"):
            raise ValueError("canal site must use neutral labyrinth_1/labyrinth_2 tokens")
        validate_synthetic_canal_id(site_parts[1])
        validate_synthetic_canal_id(str(canal_id))
        if site_parts[1] != canal_id:
            raise ValueError("canal site canal id must match canal_ids")
        if not isinstance(mechanism_slot, str) or "canalithiasis_or_cupulolithiasis" not in (
            mechanism_slot
        ):
            raise ValueError("mechanism slot must keep canalithiasis/cupulolithiasis split")


def _contains_blocked_site_token(value: str) -> bool:
    normalized = value.lower()
    return any(token in normalized for token in ("left", "right", "affected", "patient"))


def _get_supported_multiple_canal_episode_type(scenario_key: str) -> dict[str, object]:
    if not isinstance(scenario_key, str) or not scenario_key:
        raise ValueError("multiple-canal episode scenario key must be a nonempty string")
    normalized = scenario_key.strip().lower()
    if _contains_blocked_site_token(normalized):
        raise ValueError("multiple-canal episode key must not include laterality tokens")
    if normalized not in SUPPORTED_MULTIPLE_CANAL_EPISODE_KEYS:
        raise ValueError("multiple-canal episode v1 supports p0 starter episode keys only")
    for scenario_type in MULTIPLE_CANAL_SCENARIO_TYPES:
        if scenario_type["scenario_key"] == normalized:
            _validate_multiple_canal_scenario_type(scenario_type)
            return scenario_type
    raise ValueError("supported multiple-canal episode key is missing from inventory")


def _build_canal_site_episode_summary(
    canal_site: str,
    mechanism_slot: str,
    runtime_report: dict[str, object],
) -> dict[str, object]:
    canal_id = str(runtime_report["config"]["canal_id"])  # type: ignore[index]
    neutral_labyrinth_token, site_canal_id = canal_site.split(".")
    if site_canal_id != canal_id:
        raise ValueError("canal site and runtime report canal id must match")
    return {
        "canal_site": canal_site,
        "neutral_labyrinth_token": neutral_labyrinth_token,
        "canal_id": canal_id,
        "mechanism_slot": mechanism_slot,
        "runtime_status": runtime_report["status"],
        "config": dict(runtime_report["config"]),  # type: ignore[arg-type]
        "canal_geometry": dict(runtime_report["canal_geometry"]),  # type: ignore[arg-type]
        "maneuver_timeline": [dict(step) for step in runtime_report["maneuver_timeline"]],  # type: ignore[index]
        "initial_particle_summary": dict(runtime_report["initial_particle_summary"]),  # type: ignore[arg-type]
        "final_particle_summary": dict(runtime_report["final_particle_summary"]),  # type: ignore[arg-type]
        "final_fluid_coupling": dict(runtime_report["final_fluid_coupling"]),  # type: ignore[arg-type]
        "final_cupula_response": dict(runtime_report["final_cupula_response"]),  # type: ignore[arg-type]
        "final_nystagmus_proxy": dict(runtime_report["final_nystagmus_proxy"]),  # type: ignore[arg-type]
        "step_records": [dict(record) for record in runtime_report["step_records"]],  # type: ignore[index]
        "step_count": runtime_report["step_count"],
        "particle_count": runtime_report["particle_count"],
        "visualization_frame_count": runtime_report["visualization_frame_count"],
        "mandatory_component_status": dict(runtime_report["mandatory_component_status"]),  # type: ignore[arg-type]
        "independent_particle_ensemble_created": True,
        "independent_fluid_coupling_created": True,
        "independent_cupula_response_created": True,
        "independent_nystagmus_proxy_created": True,
    }


def _build_multiple_canal_episode_frames(
    site_summaries: dict[str, dict[str, object]],
    step_count: int,
) -> list[dict[str, object]]:
    if step_count <= 0:
        raise ValueError("multiple-canal episode step count must be positive")
    episode_frames: list[dict[str, object]] = []
    for step_index in range(step_count):
        site_frame_summaries: dict[str, dict[str, object]] = {}
        site_axis_components: dict[str, dict[str, object]] = {}
        for canal_site, site_summary in site_summaries.items():
            step_record = site_summary["step_records"][step_index]  # type: ignore[index]
            visualization_frame = step_record["visualization_frame"]  # type: ignore[index]
            nystagmus_proxy = step_record["nystagmus_proxy"]  # type: ignore[index]
            site_frame_summaries[canal_site] = {
                "canal_site": canal_site,
                "canal_id": site_summary["canal_id"],
                "phase_label": visualization_frame["phase_label"],  # type: ignore[index]
                "region_counts": dict(visualization_frame["region_counts"]),  # type: ignore[index,arg-type]
                "particle_track_sample": list(visualization_frame["particle_track_sample"]),  # type: ignore[index,arg-type]
                "nystagmus_proxy": dict(nystagmus_proxy),  # type: ignore[arg-type]
            }
            site_axis_components[canal_site] = {
                "axis_token": nystagmus_proxy["axis_token"],  # type: ignore[index]
                "slow_phase_velocity_proxy": nystagmus_proxy[  # type: ignore[index]
                    "slow_phase_velocity_proxy"
                ],
                "direction_token": nystagmus_proxy["direction_token"],  # type: ignore[index]
            }
        episode_frames.append(
            {
                "step_index": step_index,
                "site_frame_summaries": site_frame_summaries,
                "axis_separated_nystagmus_proxy": {
                    "proxy_policy": "educational_proxy_not_clinical_sign",
                    "composition_policy": (
                        "axis_separated_components_not_clinical_vector_sum"
                    ),
                    "site_axis_components": site_axis_components,
                    "axis_component_count": len(site_axis_components),
                    "clinical_vector_sum_created": False,
                    "diagnostic_laterality_inference_created": False,
                },
            }
        )
    return episode_frames


def _build_source_weighted_modeling_summary() -> dict[str, object]:
    source_report = build_source_weighted_modeling_report()
    matrix_report = source_report["source_component_matrix_v02"]
    return {
        "status": source_report["status"],
        "citation_snapshot_date": source_report["citation_snapshot_date"],
        "source_component_matrix_status": matrix_report["status"],
        "source_component_matrix_row_count": matrix_report["row_count"],
        "weighting_policy": dict(source_report["weighting_policy"]),
        "top_runtime_core_source_keys": [
            source["source_key"] for source in source_report["runtime_core_sources"][:10]
        ],
        "core_component_top_source_keys": {
            component: source_report["component_weights"][component]["top_source_keys"]
            for component in MANDATORY_COMPONENTS
        },
        "fail_closed_boundary": dict(source_report["fail_closed_boundary"]),
    }


def _validated_textbook_anchor_rows(source_map: dict[str, object]) -> tuple[dict[str, object], ...]:
    raw_rows = source_map.get("anchor_rows")
    if not isinstance(raw_rows, list):
        raise ValueError("textbook source map anchor_rows must be a list")
    rows: list[dict[str, object]] = []
    for row in raw_rows:
        if not isinstance(row, dict):
            raise ValueError("textbook anchor row must be a mapping")
        if not row.get("anchor_id"):
            raise ValueError("textbook anchor row must include anchor_id")
        if not row.get("component"):
            raise ValueError("textbook anchor row must include component")
        if row.get("promotion_status") != "no_runtime_parameter_promotion":
            raise ValueError("textbook anchor rows must not promote runtime parameters")
        if "body_text" in row or "excerpt" in row:
            raise ValueError("textbook anchor rows must not embed source body text")
        rows.append(row)
    return tuple(rows)


def _textbook_anchor_ids_for_component(
    anchor_rows: tuple[dict[str, object], ...],
    component: str,
    canal_id: str,
) -> tuple[str, ...]:
    active_canal_id = validate_common_single_canal_bppv_id(canal_id)
    accepted_scopes = {
        active_canal_id,
        "all_canals",
        "otolith_organs",
    }
    anchor_ids: list[str] = []
    for row in anchor_rows:
        if row.get("component") != component:
            continue
        if row.get("canal_scope") not in accepted_scopes:
            continue
        anchor_ids.append(str(row["anchor_id"]))
    return tuple(anchor_ids)


def _textbook_mechanism_constraints_for_canal(
    canal_id: str,
    available_anchor_ids: set[str],
) -> list[dict[str, object]]:
    active_canal_id = validate_common_single_canal_bppv_id(canal_id)
    constraints: list[dict[str, object]] = []
    for mechanism_constraint in SINGLE_CANAL_TEXTBOOK_MECHANISM_CONSTRAINTS[active_canal_id]:
        anchor_ids = tuple(str(anchor_id) for anchor_id in mechanism_constraint["anchor_ids"])
        missing_anchor_ids = tuple(
            anchor_id for anchor_id in anchor_ids if anchor_id not in available_anchor_ids
        )
        if missing_anchor_ids:
            raise ValueError(
                "single-canal textbook mechanism profile missing anchors: "
                f"{missing_anchor_ids}"
            )
        constraints.append(
            {
                "mechanism_token": mechanism_constraint["mechanism_token"],
                "runtime_role": mechanism_constraint["runtime_role"],
                "anchor_ids": list(anchor_ids),
                "parameter_status": mechanism_constraint["parameter_status"],
            }
        )
    return constraints


def build_default_posterior_canal_geometry() -> CanalGeometry:
    """Return synthetic normalized posterior-canal geometry with required regions."""

    return CanalGeometry(
        canal_id="posterior",
        centerline=(
            CanalPoint(0.0, 0.0, 0.0, 0.0),
            CanalPoint(0.14, 0.18, 0.24, 0.12),
            CanalPoint(0.34, 0.34, 0.62, 0.34),
            CanalPoint(0.58, 0.25, 0.88, 0.62),
            CanalPoint(0.78, 0.02, 0.72, 0.86),
            CanalPoint(0.91, -0.18, 0.38, 0.96),
            CanalPoint(1.0, -0.28, 0.12, 0.82),
        ),
        regions=(
            CanalRegion("ampulla", 0.0, 0.16),
            CanalRegion("posterior_duct", 0.16, 0.78),
            CanalRegion("common_crus", 0.78, 0.92),
            CanalRegion("utricle", 0.92, 1.0),
        ),
        cupula_position_norm=0.08,
        utricle_entry_norm=0.92,
    )


def build_default_horizontal_canal_geometry() -> CanalGeometry:
    """Return synthetic normalized horizontal-canal geometry with required regions."""

    return CanalGeometry(
        canal_id="horizontal",
        centerline=(
            CanalPoint(0.0, 0.0, 0.0, 0.0),
            CanalPoint(0.14, 0.26, 0.12, -0.04),
            CanalPoint(0.34, 0.48, 0.22, -0.02),
            CanalPoint(0.58, 0.58, 0.50, 0.04),
            CanalPoint(0.78, 0.38, 0.76, 0.10),
            CanalPoint(0.91, 0.12, 0.92, 0.14),
            CanalPoint(1.0, -0.08, 0.82, 0.08),
        ),
        regions=(
            CanalRegion("ampulla", 0.0, 0.16),
            CanalRegion("horizontal_duct", 0.16, 0.78),
            CanalRegion("utricular_arm", 0.78, 0.92),
            CanalRegion("utricle", 0.92, 1.0),
        ),
        cupula_position_norm=0.08,
        utricle_entry_norm=0.92,
    )


def build_default_anterior_canal_geometry() -> CanalGeometry:
    """Return synthetic normalized anterior-canal geometry with required regions."""

    return CanalGeometry(
        canal_id="anterior",
        centerline=(
            CanalPoint(0.0, 0.0, 0.0, 0.0),
            CanalPoint(0.14, -0.14, 0.22, 0.18),
            CanalPoint(0.34, -0.26, 0.54, 0.42),
            CanalPoint(0.58, -0.14, 0.86, 0.74),
            CanalPoint(0.78, 0.08, 0.72, 0.92),
            CanalPoint(0.91, 0.26, 0.38, 0.96),
            CanalPoint(1.0, 0.34, 0.14, 0.84),
        ),
        regions=(
            CanalRegion("ampulla", 0.0, 0.16),
            CanalRegion("anterior_duct", 0.16, 0.78),
            CanalRegion("common_crus", 0.78, 0.92),
            CanalRegion("utricle", 0.92, 1.0),
        ),
        cupula_position_norm=0.08,
        utricle_entry_norm=0.92,
    )


def build_synthetic_canal_geometry(canal_id: str = "posterior") -> CanalGeometry:
    """Return the synthetic educational geometry for a supported canal id."""

    active_canal_id = validate_synthetic_canal_id(canal_id)
    if active_canal_id == "posterior":
        return build_default_posterior_canal_geometry()
    if active_canal_id == "horizontal":
        return build_default_horizontal_canal_geometry()
    if active_canal_id == "anterior":
        return build_default_anterior_canal_geometry()
    raise ValueError("unsupported synthetic canal id")


def build_default_head_maneuver_timeline(canal_id: str = "posterior") -> tuple[HeadPoseStep, ...]:
    """Return a synthetic educational canal-local maneuver timeline."""

    active_canal_id = validate_synthetic_canal_id(canal_id)
    phase_specs = _timeline_phase_specs_for_canal(active_canal_id)
    steps: list[HeadPoseStep] = []
    for phase_label, gravity_vector, count in phase_specs:
        for _ in range(count):
            steps.append(
                HeadPoseStep(
                    step_index=len(steps),
                    phase_label=phase_label,
                    gravity_vector_canal_frame=gravity_vector,
                ).validate()
            )
    return tuple(steps)


def _timeline_phase_specs_for_canal(
    canal_id: str,
) -> tuple[tuple[str, tuple[float, float, float], int], ...]:
    if canal_id == "posterior":
        return (
            ("seated_reference", (0.0, 0.20, -0.56), 2),
            ("posterior_canal_loading", (0.0, 0.92, -0.16), 5),
            ("roll_toward_exit", (0.0, 0.64, 0.38), 4),
            ("exit_gate_hold", (0.0, 0.28, 0.88), 5),
        )
    if canal_id == "horizontal":
        return (
            ("seated_reference", (0.0, 0.16, -0.44), 2),
            ("horizontal_canal_loading", (0.0, 0.86, -0.08), 4),
            ("horizontal_roll_sequence", (0.0, 0.72, 0.42), 5),
            ("horizontal_exit_hold", (0.0, 0.34, 0.82), 5),
        )
    if canal_id == "anterior":
        return (
            ("seated_reference", (0.0, 0.18, -0.50), 2),
            ("anterior_canal_loading", (0.0, 0.82, -0.28), 5),
            ("deep_pitch_reorientation", (0.0, 0.58, 0.46), 4),
            ("anterior_exit_hold", (0.0, 0.24, 0.84), 5),
        )
    raise ValueError("unsupported synthetic canal id")


def resolve_initial_position_norm_range(
    config: ParticleFluidRuntimeV1Config,
) -> tuple[float, float]:
    """Resolve where the ensemble is laid down, in normalized arc length.

    ``None`` (the default) returns the legacy band, so every existing caller keeps
    its exact ensemble. A placement is only consulted when one is supplied.
    """

    placement = config.initial_particle_placement
    if placement is None:
        return DEFAULT_INITIAL_POSITION_NORM_RANGE
    return placement.position_norm_range


def build_initial_particle_ensemble(
    config: ParticleFluidRuntimeV1Config,
    geometry: CanalGeometry,
) -> tuple[OtoconiumParticle, ...]:
    """Create deterministic scaled otoconia along the configured placement band.

    Defaults to the legacy ampullary-duct band. See
    ``InitialParticlePlacementV1`` for why the band is a property of the
    centerline the debris will be DRIVEN along, not a global constant.
    """

    config.validate()
    geometry.validate()
    start_norm, max_norm = resolve_initial_position_norm_range(config)
    # When the opt-in physics-grounded mode is on AND a scenario particle radius is
    # supplied, tag every particle with that radius so ``_step_particle`` derives the
    # dimensionless size_scale from the real (a/a_ref)**2 settling ratio. When OFF
    # (default) or when no radius is supplied, radius stays None and the synthetic
    # size-class lookup is used — byte-identical to the legacy ensemble.
    physics_radius = (
        config.physics_particle_radius_m
        if config.physics_grounded_size_scale
        else None
    )
    particles: list[OtoconiumParticle] = []
    size_cycle = PARTICLE_SIZE_CLASSES
    for particle_id in range(config.particle_count):
        lane = particle_id % 8
        band = particle_id // 8
        position = start_norm + lane * 0.008 + band * 0.002
        position = min(position, max_norm)
        region = geometry.region_for_position(position)
        particles.append(
            OtoconiumParticle(
                particle_id=particle_id,
                size_class=size_cycle[particle_id % len(size_cycle)],
                position_norm=round(position, ROUNDING_PLACES),
                velocity_norm_per_step=0.0,
                region=region,
                particle_radius_m=physics_radius,
            ).validate()
        )
    return tuple(particles)


def step_particle_fluid_state(
    state: ParticleFluidState,
    head_pose: HeadPoseStep,
    geometry: CanalGeometry,
    config: ParticleFluidRuntimeV1Config | None = None,
    head_coupled_projection_projector: GravityProjector | None = None,
    head_coupled_position_projector: PositionAwareGravityProjector | None = None,
) -> tuple[ParticleFluidState, GravityProjection]:
    """Advance the particle, fluid, cupula, and nystagmus proxy state one step."""

    active_config = (config or ParticleFluidRuntimeV1Config()).validate()
    active_geometry = geometry.validate()
    active_pose = head_pose.validate()
    active_state = state.validate(active_config)
    if head_coupled_position_projector is not None:
        # Each particle is driven by gravity at its own position; the reported
        # projection is the one at the ensemble's current mean position, which
        # is the position position_s is reported at.
        gravity_projection = head_coupled_position_projector(
            active_pose,
            active_geometry.canal_id,
            _mean(particle.position_norm for particle in active_state.particles),
        ).validate()
    elif head_coupled_projection_projector is None:
        gravity_projection = project_gravity_to_canal(active_pose).validate()
    else:
        gravity_projection = head_coupled_projection_projector(
            active_pose,
            active_geometry.canal_id,
        ).validate()
    next_particles = tuple(
        _step_particle(
            particle,
            active_state.fluid,
            gravity_projection,
            active_geometry,
            active_config,
            head_pose=active_pose,
            position_projector=head_coupled_position_projector,
        )
        for particle in active_state.particles
    )
    mean_displacement = _mean(
        after.position_norm - before.position_norm
        for before, after in zip(active_state.particles, next_particles)
    )
    bulk_flow = _clamp(
        active_state.fluid.bulk_flow_proxy * active_config.fluid_memory
        + mean_displacement * active_config.fluid_particle_gain,
        -1.0,
        1.0,
    )
    pressure = _clamp(bulk_flow * active_config.pressure_gain, -1.0, 1.0)
    fluid = FluidCouplingState(
        bulk_flow_proxy=round(bulk_flow, ROUNDING_PLACES),
        transcupular_pressure_proxy=round(pressure, ROUNDING_PLACES),
    ).validate()
    cupula_displacement = _clamp(
        active_state.cupula.volume_displacement_proxy * active_config.cupula_memory
        + fluid.transcupular_pressure_proxy * active_config.cupula_gain,
        -1.0,
        1.0,
    )
    recoil = _clamp(-cupula_displacement * (1.0 - active_config.cupula_memory), -1.0, 1.0)
    cupula = CupulaResponse(
        volume_displacement_proxy=round(cupula_displacement, ROUNDING_PLACES),
        elastic_recoil_proxy=round(recoil, ROUNDING_PLACES),
    ).validate()
    velocity_storage = _clamp(
        active_state.velocity_storage_proxy * active_config.velocity_storage_memory
        + cupula.volume_displacement_proxy * active_config.velocity_storage_gain,
        -1.0,
        1.0,
    )
    nystagmus = NystagmusProxy(
        slow_phase_velocity_proxy=round(velocity_storage, ROUNDING_PLACES),
        axis_token=canal_axis_token(active_geometry.canal_id),
        direction_token=_direction_token(velocity_storage),
    ).validate()
    next_state = ParticleFluidState(
        particles=next_particles,
        fluid=fluid,
        cupula=cupula,
        nystagmus=nystagmus,
        velocity_storage_proxy=round(velocity_storage, ROUNDING_PLACES),
    ).validate(active_config)
    return next_state, gravity_projection


def project_gravity_to_canal(head_pose: HeadPoseStep) -> GravityProjection:
    """Project synthetic canal-frame gravity into along-canal and exit components."""

    pose = head_pose.validate()
    _, along_canal, exit_gate = pose.gravity_vector_canal_frame
    projected_along = _clamp(along_canal + exit_gate * 0.16, -1.0, 1.0)
    return GravityProjection(
        along_canal_component=round(projected_along, ROUNDING_PLACES),
        exit_gate_component=round(exit_gate, ROUNDING_PLACES),
    )


def summarize_particles(
    particles: tuple[OtoconiumParticle, ...],
    geometry: CanalGeometry,
) -> ParticleEnsembleSummary:
    """Summarize particle ensemble state for reports and visualization."""

    active_geometry = geometry.validate()
    if not particles:
        raise ValueError("particle ensemble must not be empty")
    size_counts = {size_class: 0 for size_class in PARTICLE_SIZE_CLASSES}
    region_counts = {region: 0 for region in canal_region_labels(active_geometry.canal_id)}
    positions: list[float] = []
    velocities: list[float] = []
    for particle in particles:
        particle.validate()
        size_counts[particle.size_class] += 1
        region_counts[active_geometry.region_for_position(particle.position_norm)] += 1
        positions.append(particle.position_norm)
        velocities.append(particle.velocity_norm_per_step)
    return ParticleEnsembleSummary(
        particle_count=len(particles),
        size_class_counts=size_counts,
        region_counts=region_counts,
        mean_position_norm=round(_mean(positions), ROUNDING_PLACES),
        min_position_norm=round(min(positions), ROUNDING_PLACES),
        max_position_norm=round(max(positions), ROUNDING_PLACES),
        mean_velocity_norm_per_step=round(_mean(velocities), ROUNDING_PLACES),
    )


def validate_head_maneuver_timeline(timeline: tuple[HeadPoseStep, ...]) -> None:
    if not timeline:
        raise ValueError("head maneuver timeline must not be empty")
    for expected_index, step in enumerate(timeline):
        step.validate()
        if step.step_index != expected_index:
            raise ValueError("head maneuver timeline step indexes must be contiguous")


def validate_synthetic_canal_id(canal_id: str) -> str:
    """Validate explicit educational canal selection without laterality semantics."""

    if not isinstance(canal_id, str) or not canal_id:
        raise ValueError("canal_id must be a nonempty synthetic canal token")
    normalized = canal_id.strip().lower()
    blocked_tokens = tuple(token for token in BLOCKED_CANAL_ID_TOKENS if token in normalized)
    if blocked_tokens:
        raise ValueError(f"canal_id must not include clinical or laterality tokens: {blocked_tokens}")
    if normalized not in SUPPORTED_CANAL_IDS:
        raise ValueError("canal_id must be one of the supported synthetic canal ids")
    return normalized


def validate_common_single_canal_bppv_id(canal_id: str) -> str:
    """Validate common isolated single-canal educational BPPV scenario ids."""

    normalized = validate_synthetic_canal_id(canal_id)
    if normalized not in COMMON_SINGLE_CANAL_BPPV_IDS:
        raise ValueError("common single-canal BPPV scenario supports posterior or horizontal only")
    return normalized


def canal_region_labels(canal_id: str) -> tuple[str, ...]:
    return CANAL_REGION_LABELS_BY_CANAL[validate_synthetic_canal_id(canal_id)]


def canal_axis_token(canal_id: str) -> str:
    return CANAL_AXIS_TOKENS[validate_synthetic_canal_id(canal_id)]


def validate_particle_fluid_runtime_v1_config(config: ParticleFluidRuntimeV1Config) -> None:
    """Reject values that would break the nonclinical runtime boundary."""

    validate_synthetic_canal_id(config.canal_id)
    if config.literal_provenance != SYNTHETIC_SCALED_LITERAL_PROVENANCE:
        raise ValueError("literal_provenance must stay synthetic_scaled_non_source_nonclinical")
    if not MIN_PARTICLE_COUNT <= config.particle_count <= MAX_PARTICLE_COUNT:
        raise ValueError("particle_count must stay in the bounded educational ensemble range")
    for name in (
        "particle_gravity_gain",
        "particle_velocity_memory",
        "wall_drag_gain",
        "endolymph_feedback_gain",
        "fluid_particle_gain",
        "fluid_memory",
        "pressure_gain",
        "cupula_gain",
        "cupula_memory",
        "velocity_storage_gain",
        "velocity_storage_memory",
    ):
        _validate_bounded(name, getattr(config, name), 0.0, 1.0)
    expected_values = {
        "source_value_policy": "no_source_numeric_values_imported",
        "source_geometry_policy": "synthetic_normalized_geometry_only",
        "materialization_mode": "in_memory_only",
        "dependency_profile": "stdlib_only",
        "patient_data_policy": "no_patient_data_access",
        "clinical_output_policy": "nonclinical_proxy_only",
    }
    for field_name, expected in expected_values.items():
        if getattr(config, field_name) != expected:
            raise ValueError(f"{field_name} must stay {expected}")
    # Opt-in physics-grounded size-scaling inputs (scenario/reference, not
    # source-calibrated). Reference radius is always a positive normalizer; the
    # optional particle radius and confinement b are positive when supplied.
    if config.physics_reference_radius_m <= 0.0:
        raise ValueError("physics_reference_radius_m must be > 0")
    if (
        config.physics_particle_radius_m is not None
        and config.physics_particle_radius_m <= 0.0
    ):
        raise ValueError("physics_particle_radius_m must be > 0 when provided")
    if (
        config.physics_confinement_b_m is not None
        and config.physics_confinement_b_m <= 0.0
    ):
        raise ValueError("physics_confinement_b_m must be > 0 when provided")
    joined_values = " ".join(str(value) for value in config.as_redacted_dict().values()).lower()
    blocked_terms = tuple(term for term in BLOCKED_PATIENT_OR_CLINICAL_TERMS if term in joined_values)
    if blocked_terms:
        raise ValueError(f"blocked patient or clinical terms are present: {blocked_terms}")


def validate_particle_fluid_runtime_v1_report(
    step_records: tuple[ParticleFluidStepRecord, ...],
) -> tuple[str, ...]:
    errors: list[str] = []
    if not step_records:
        errors.append("step_records must not be empty")
    for record in step_records:
        if record.literal_provenance != SYNTHETIC_SCALED_LITERAL_PROVENANCE:
            errors.append(f"step {record.step_index}: literal provenance must stay synthetic")
        if record.source_value_policy != "no_source_numeric_values_imported":
            errors.append(f"step {record.step_index}: source numeric values must stay blocked")
        if record.clinical_output_policy != "nonclinical_proxy_only":
            errors.append(f"step {record.step_index}: clinical output must stay blocked")
        record.gravity_projection.validate()
        record.fluid_coupling.validate()
        record.cupula_response.validate()
        record.nystagmus_proxy.validate()
    return tuple(errors)


def _build_step_records(
    config: ParticleFluidRuntimeV1Config,
    geometry: CanalGeometry,
    timeline: tuple[HeadPoseStep, ...],
    initial_state: ParticleFluidState,
    *,
    head_coupled_projection_projector: GravityProjector | None = None,
    head_coupled_position_projector: PositionAwareGravityProjector | None = None,
) -> tuple[tuple[ParticleFluidStepRecord, ...], ParticleFluidState]:
    records: list[ParticleFluidStepRecord] = []
    current_state = initial_state
    for head_pose in timeline:
        before_summary = summarize_particles(current_state.particles, geometry)
        next_state, gravity_projection = step_particle_fluid_state(
            current_state,
            head_pose,
            geometry,
            config,
            head_coupled_projection_projector=head_coupled_projection_projector,
            head_coupled_position_projector=head_coupled_position_projector,
        )
        after_summary = summarize_particles(next_state.particles, geometry)
        visualization_frame = build_visualization_frame(
            head_pose,
            next_state,
            geometry,
            after_summary,
        )
        records.append(
            ParticleFluidStepRecord(
                step_index=head_pose.step_index,
                head_pose=head_pose,
                gravity_projection=gravity_projection,
                before_particle_summary=before_summary,
                after_particle_summary=after_summary,
                fluid_coupling=next_state.fluid,
                cupula_response=next_state.cupula,
                nystagmus_proxy=next_state.nystagmus,
                visualization_frame=visualization_frame,
                literal_provenance=config.literal_provenance,
                source_value_policy=config.source_value_policy,
                clinical_output_policy=config.clinical_output_policy,
            )
        )
        current_state = next_state
    return tuple(records), current_state


def build_visualization_frame(
    head_pose: HeadPoseStep,
    state: ParticleFluidState,
    geometry: CanalGeometry,
    particle_summary: ParticleEnsembleSummary,
) -> VisualizationFrame:
    """Build compact frame data that a UI can render without rerunning physics."""

    sample_particles = state.particles[:8] + state.particles[-4:]
    return VisualizationFrame(
        step_index=head_pose.step_index,
        phase_label=head_pose.phase_label,
        particle_tracks=tuple(particle.as_dict() for particle in state.particles),
        particle_track_sample=tuple(particle.as_dict() for particle in sample_particles),
        region_counts=dict(particle_summary.region_counts),
        mean_position_norm=particle_summary.mean_position_norm,
        cupula_displacement_proxy=state.cupula.volume_displacement_proxy,
        nystagmus_slow_phase_proxy=state.nystagmus.slow_phase_velocity_proxy,
    )


def _step_particle(
    particle: OtoconiumParticle,
    fluid: FluidCouplingState,
    gravity_projection: GravityProjection,
    geometry: CanalGeometry,
    config: ParticleFluidRuntimeV1Config,
    *,
    head_pose: HeadPoseStep | None = None,
    position_projector: PositionAwareGravityProjector | None = None,
) -> OtoconiumParticle:
    if position_projector is not None and head_pose is not None:
        gravity_projection = position_projector(
            head_pose,
            geometry.canal_id,
            particle.position_norm,
        ).validate()
    if config.physics_grounded_size_scale and particle.particle_radius_m is not None:
        size_scale = _physics_grounded_size_scale(particle.particle_radius_m, config)
    else:
        size_scale = _size_scale(particle.size_class)
    wall_drag = _wall_drag_for_position(particle.position_norm) * config.wall_drag_gain
    exit_gate_bias = (
        max(gravity_projection.exit_gate_component, 0.0) * 0.22
        if particle.position_norm >= 0.72
        else 0.0
    )
    gravity_drive = (
        gravity_projection.along_canal_component + exit_gate_bias
    ) * config.particle_gravity_gain * size_scale
    fluid_feedback = -fluid.bulk_flow_proxy * config.endolymph_feedback_gain
    velocity = _clamp(
        particle.velocity_norm_per_step * config.particle_velocity_memory
        + gravity_drive
        + fluid_feedback
        - particle.velocity_norm_per_step * wall_drag,
        -1.0,
        1.0,
    )
    position = _clamp(particle.position_norm + velocity, 0.0, 1.0)
    region = geometry.region_for_position(position)
    return OtoconiumParticle(
        particle_id=particle.particle_id,
        size_class=particle.size_class,
        position_norm=round(position, ROUNDING_PLACES),
        velocity_norm_per_step=round(velocity, ROUNDING_PLACES),
        region=region,
        particle_radius_m=particle.particle_radius_m,
    ).validate()


def _size_scale(size_class: str) -> float:
    if size_class == "small":
        return 0.72
    if size_class == "medium":
        return 1.0
    if size_class == "large":
        return 1.28
    raise ValueError("unknown synthetic particle size class")


def _physics_grounded_size_scale(
    particle_radius_m: float,
    config: ParticleFluidRuntimeV1Config,
) -> float:
    """Derive the dimensionless ``size_scale`` from a low-Reynolds settling ratio.

    The unbounded Stokes settling speed scales as ``v(a) ~ a ** 2`` (with µ),
    so the RATIO relative to the reference radius is purely geometric:
    ``v(a) / v(a_ref) = (a / a_ref) ** 2`` and the dynamic viscosity µ CANCELS
    — no viscosity value is selected. When a labelled scenario canal-lumen
    radius ``b`` is supplied, an optional Faxén confinement correction folds in:
    the larger particle is slowed more relative to reference, reducing its
    relative drive.
    """

    a = particle_radius_m
    a_ref = config.physics_reference_radius_m
    unbounded = (a / a_ref) ** 2  # µ cancels in this ratio
    if config.physics_confinement_b_m is None:
        return unbounded
    b = config.physics_confinement_b_m
    lam = a / b
    lam_ref = a_ref / b
    if lam > 0.6 or lam_ref > 0.6:
        raise ValueError(
            "physics confinement lambda > 0.6 (closely-fitting jam regime); "
            "Faxen extrapolation refused — keep particle radius / scenario b in "
            "the validated band or omit confinement"
        )
    # Standard Faxen / Haberman-Sayre 1958 / Bohlin 1960 axial drag-enhancement
    # correction-law form (a textbook correction law, NOT a source-calibrated
    # otoconia equation). Inlined to keep this educational runtime genuinely
    # stdlib-only / self-contained (no physics_sandbox <-> episodes coupling).
    K = _faxen_axis_drag_enhancement_factor(lam)
    K_ref = _faxen_axis_drag_enhancement_factor(lam_ref)
    return unbounded / (K / K_ref)  # confinement slows the larger particle


def _faxen_axis_drag_enhancement_factor(lambda_ratio: float) -> float:
    """Standard axial drag-enhancement factor K(lambda) >= 1 (dimensionless).

    ``K(lambda) = 1 / (1 - 2.10444*lambda + 2.08877*lambda**3
                       - 0.94813*lambda**5 - 1.372*lambda**6)``

    The truncated Faxen / Haberman-Sayre series; valid on the small-lambda band
    ``0 <= lambda <= 0.6`` (callers must guard before invoking). This is a
    standard correction-law form, NOT a source-calibrated otoconia equation.
    """

    lam = lambda_ratio
    denom = (
        1.0
        - 2.10444 * lam
        + 2.08877 * lam ** 3
        - 0.94813 * lam ** 5
        - 1.372 * lam ** 6
    )
    return 1.0 / denom


def _wall_drag_for_position(position_norm: float) -> float:
    if position_norm < 0.16:
        return 0.76
    if position_norm < 0.78:
        return 0.42
    if position_norm < 0.92:
        return 0.56
    return 0.88


def _direction_token(value: float) -> str:
    if value > 0.0005:
        return "canal_aligned_positive"
    if value < -0.0005:
        return "canal_aligned_negative"
    return "none"


def _validate_norm(name: str, value: float) -> None:
    _validate_bounded(name, value, 0.0, 1.0)


def _validate_bounded(name: str, value: float, lower: float, upper: float) -> None:
    if not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    if not lower <= float(value) <= upper:
        raise ValueError(f"{name} must stay between {lower} and {upper}")


def _clamp(value: float, lower: float, upper: float) -> float:
    return min(max(value, lower), upper)


def _mean(values: object) -> float:
    realized = tuple(float(value) for value in values)
    if not realized:
        raise ValueError("mean requires at least one value")
    return sum(realized) / len(realized)
