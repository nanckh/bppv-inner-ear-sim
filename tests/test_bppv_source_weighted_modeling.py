from __future__ import annotations

from bppv_sim_lab.physics_sandbox.source_weighted_modeling import (
    CORE_MODEL_COMPONENTS,
    WEIGHTED_BPPV_SOURCES,
    build_source_component_modeling_matrix_v02,
    build_source_weighted_modeling_report,
)


def test_source_weighted_modeling_report_prioritizes_citation_and_model_similarity() -> None:
    report = build_source_weighted_modeling_report()

    assert report["status"] == "source_weighted_bppv_modeling_map_ready"
    assert report["citation_snapshot_date"] == "2026-06-07"
    assert report["source_count"] == len(WEIGHTED_BPPV_SOURCES)
    assert report["weighting_policy"] == {
        "citation_signal_weight": 0.40,
        "model_similarity_weight": 0.35,
        "recency_signal_weight": 0.15,
        "evidence_class_weight": 0.10,
        "recent_paper_policy": (
            "recent simulator-like papers receive model-similarity and recency credit "
            "so low citation age does not suppress them"
        ),
        "clinical_boundary_policy": (
            "high-citation guideline and diagnostic sources constrain vocabulary and "
            "safety boundaries but do not become particle-fluid parameters"
        ),
    }

    top_global = [source["source_key"] for source in report["weighted_sources"][:10]]
    assert top_global[:5] == [
        "squires_2004_top_shelf",
        "bhandari_2021_bppv_simulation",
        "della_santina_2005_orientation",
        "aran_tapia_2021_anterior_3d_simulations",
        "rajguru_2004_3d_biomechanical_model",
    ]
    assert "aran_tapia_2024_epley_simulations" in top_global
    assert "bhattacharyya_2017_guideline" not in top_global[:10]


def test_high_citation_clinical_sources_are_boundary_sources_not_runtime_parameters() -> None:
    report = build_source_weighted_modeling_report()
    sources = {source["source_key"]: source for source in report["weighted_sources"]}

    bhattacharyya = sources["bhattacharyya_2017_guideline"]
    von_brevern = sources["von_brevern_2015_diagnostic_criteria"]

    assert bhattacharyya["citation_count"] == 798
    assert von_brevern["citation_count"] == 767
    assert bhattacharyya["evidence_class"] == "clinical_guideline_or_criteria"
    assert von_brevern["evidence_class"] == "clinical_guideline_or_criteria"
    assert "clinical_boundary" in bhattacharyya["model_components"]
    assert "diagnostic_taxonomy" in von_brevern["model_components"]
    assert "fluid_particle_coupling" not in bhattacharyya["model_components"]
    assert "otoconium_particle_ensemble" not in von_brevern["model_components"]

    boundary_top = report["component_weights"]["clinical_boundary"]["top_source_keys"]
    assert boundary_top[:2] == [
        "bhattacharyya_2017_guideline",
        "von_brevern_2015_diagnostic_criteria",
    ]


def test_recent_simulator_like_sources_are_not_suppressed_by_low_citation_age() -> None:
    report = build_source_weighted_modeling_report()
    runtime_keys = [source["source_key"] for source in report["runtime_core_sources"][:12]]
    sources = {source["source_key"]: source for source in report["weighted_sources"]}

    assert sources["aran_tapia_2024_epley_simulations"]["citation_count"] == 10
    assert sources["aran_tapia_2024_epley_simulations"]["model_similarity"] == 1.0
    assert sources["aran_tapia_2024_epley_simulations"]["recency_signal"] == 1.0
    assert "aran_tapia_2024_epley_simulations" in runtime_keys

    assert sources["bhandari_2021_bppv_simulation"]["citation_count"] == 28
    assert sources["bhandari_2021_bppv_simulation"]["model_similarity"] == 1.0
    assert runtime_keys[1] == "bhandari_2021_bppv_simulation"


def test_all_core_runtime_components_have_multiple_sources() -> None:
    report = build_source_weighted_modeling_report()
    assert report["core_model_components"] == list(CORE_MODEL_COMPONENTS)

    for component in CORE_MODEL_COMPONENTS:
        component_report = report["component_weights"][component]
        assert component_report["source_count"] >= 7
        assert component_report["total_weight"] > 5.0
        assert len(component_report["top_source_keys"]) == 5

    assert report["component_weights"]["otoconium_particle_ensemble"]["top_source_keys"][:3] == [
        "squires_2004_top_shelf",
        "bhandari_2021_bppv_simulation",
        "rajguru_2004_3d_biomechanical_model",
    ]
    assert report["component_weights"]["canal_geometry"]["top_source_keys"][:3] == [
        "bhandari_2021_bppv_simulation",
        "della_santina_2005_orientation",
        "aran_tapia_2021_anterior_3d_simulations",
    ]
    assert report["component_weights"]["fluid_particle_coupling"]["top_source_keys"][:3] == [
        "squires_2004_top_shelf",
        "bhandari_2021_bppv_simulation",
        "house_honrubia_2003_theoretical_models",
    ]
    assert report["component_weights"]["visualization_frames"]["top_source_keys"][:3] == [
        "bhandari_2021_bppv_simulation",
        "aran_tapia_2021_anterior_3d_simulations",
        "rajguru_2004_3d_biomechanical_model",
    ]


def test_source_component_modeling_matrix_v02_expands_sources_into_component_rows() -> None:
    matrix = build_source_component_modeling_matrix_v02()

    assert matrix["status"] == "source_component_modeling_matrix_v02_ready"
    assert matrix["citation_snapshot_date"] == "2026-06-07"
    assert matrix["row_count"] == 81
    assert matrix["core_component_count"] == 7
    assert matrix["support_component_count"] == 5
    assert matrix["runtime_core_top_rows"][:4] == [
        {
            "component": "otoconium_particle_ensemble",
            "source_key": "squires_2004_top_shelf",
            "source_title": "A mathematical model for top-shelf vertigo: the role of sedimenting otoconia in BPPV",
            "year": 2004,
            "citation_count": 126,
            "weighted_priority": 0.796925,
            "component_priority": 0.796925,
            "implementation_lane": "runtime_core",
            "contribution_role": "particle count, size-class, debris substrate, dispersion, and clumping context",
            "calibration_status": "candidate_for_future_reviewed_calibration",
            "runtime_use": "future_reviewed_calibration_only",
        },
        {
            "component": "fluid_particle_coupling",
            "source_key": "squires_2004_top_shelf",
            "source_title": "A mathematical model for top-shelf vertigo: the role of sedimenting otoconia in BPPV",
            "year": 2004,
            "citation_count": 126,
            "weighted_priority": 0.796925,
            "component_priority": 0.796925,
            "implementation_lane": "runtime_core",
            "contribution_role": "particle motion to endolymph flow and pressure coupling context",
            "calibration_status": "candidate_for_future_reviewed_calibration",
            "runtime_use": "future_reviewed_calibration_only",
        },
        {
            "component": "cupula_response",
            "source_key": "squires_2004_top_shelf",
            "source_title": "A mathematical model for top-shelf vertigo: the role of sedimenting otoconia in BPPV",
            "year": 2004,
            "citation_count": 126,
            "weighted_priority": 0.796925,
            "component_priority": 0.796925,
            "implementation_lane": "runtime_core",
            "contribution_role": "transcupular pressure to cupula displacement context",
            "calibration_status": "candidate_for_future_reviewed_calibration",
            "runtime_use": "future_reviewed_calibration_only",
        },
        {
            "component": "nystagmus_proxy",
            "source_key": "squires_2004_top_shelf",
            "source_title": "A mathematical model for top-shelf vertigo: the role of sedimenting otoconia in BPPV",
            "year": 2004,
            "citation_count": 126,
            "weighted_priority": 0.796925,
            "component_priority": 0.796925,
            "implementation_lane": "runtime_core",
            "contribution_role": "cupula or vestibular response to nonclinical observation proxy context",
            "calibration_status": "candidate_for_future_reviewed_calibration",
            "runtime_use": "future_reviewed_calibration_only",
        },
    ]

    component_matrix = matrix["component_matrix"]
    assert component_matrix["clinical_boundary"]["top_source_keys"][:2] == [
        "bhattacharyya_2017_guideline",
        "von_brevern_2015_diagnostic_criteria",
    ]
    assert component_matrix["visualization_frames"]["top_source_keys"][:2] == [
        "bhandari_2021_bppv_simulation",
        "aran_tapia_2021_anterior_3d_simulations",
    ]


def test_source_weighted_modeling_report_stays_fail_closed() -> None:
    report = build_source_weighted_modeling_report()

    assert report["fail_closed_boundary"] == {
        "source_derived_numeric_parameters_promoted": False,
        "source_derived_geometry_promoted": False,
        "clinical_diagnosis_or_laterality_output_authorized": False,
        "patient_specific_workflow_authorized": False,
        "citation_counts_are_refreshable_signals": True,
    }
    for source in report["weighted_sources"]:
        assert source["citation_snapshot_date"] == "2026-06-07"
        assert 0.0 <= source["citation_signal"] <= 1.0
        assert 0.0 <= source["recency_signal"] <= 1.0
        assert 0.0 <= source["evidence_signal"] <= 1.0
        assert 0.0 <= source["model_similarity"] <= 1.0
        assert source["weighted_priority"] > 0.0
    assert report["source_component_matrix_v02"]["fail_closed_boundary"] == {
        "matrix_promotes_source_numeric_values": False,
        "matrix_promotes_source_derived_geometry": False,
        "matrix_promotes_clinical_output": False,
        "matrix_promotes_patient_specific_workflow": False,
    }
