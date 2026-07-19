# Data provenance & source-terms resolution

This document records where the geometry in this repository comes from, how it
was modified, and the licensing basis for redistributing it. It is the
authoritative provenance record referenced by `NOTICE` and `LICENSE-DATA`.

**Not legal advice.** This records the project's good-faith due diligence and
the conservative choices made. Confirm against your institution's policy before
any commercial redistribution.

---

## 1. Canonical full-labyrinth geometry — David et al. 2016

**What we ship:** a decimated, normalized, single-side (mirrored to canonical)
re-rendering of the membranous-labyrinth surfaces of the David specimen,
embedded in `full_labyrinth.html` and `simulator_anatomy.html`.

**Licensing basis (RESOLVED — option ii):**
During development we decoded the geometry from the **EarBank "TestData"
archive** (the Ariadne toolbox test data, earbank.org). That archive shipped
in our copy **without an explicit license file**, which left a residual terms
question.

**Resolution adopted for this release:** we **anchor our provenance to the
Scientific Reports article's Supplementary Data 1-3**, which are published with
the article under **CC BY 4.0**. The EarBank TestData and the article's
Supplementary Data are the **same specimen's published membranous-labyrinth
surfaces**; we therefore redistribute our derivative under the clearly-stated
CC BY 4.0 terms of the article supplement, **with attribution and indication of
changes** (see `NOTICE`, `LICENSE-DATA`). This is the conservative path and
does not depend on the unlabeled TestData archive's terms.

  > David RG, Demarcy T, et al. *A modelling framework for inner-ear
  > morphology.* Scientific Reports 6:32772 (2016).
  > https://doi.org/10.1038/srep32772 — article + Supplementary Data 1-3,
  > CC BY 4.0.

**Optional further step (not required for release):** a courtesy note to the
David / Curthoys group confirming reuse would fully close the loop, but is not
a blocker given the CC BY 4.0 article supplement.

**Modifications made (CC BY 4.0 requires noting these):**
- surface decimation (triangle reduction for web delivery);
- coordinate normalization to a canonical frame;
- left/right mirroring to a single canonical side;
- re-rendering of ducts as solid centerline tubes;
- embedding as self-contained viewer data (no external mesh files).

## 2. Overlay (partial-labyrinth) geometry — IE-Map 2021

**What we ship:** affine-registered, normalized IE-Map semicircular-canal
geometry, embedded in `overlay.html` and summarized in
`overlay_assessment.json`. The overlay is **labelled APPROXIMATE** — it is
a registration *assessment*, not a validated fusion.

**Licensing basis (CONFIRMED clean):** Zenodo record **10625570** (IE-Map,
Ahmadi et al.) is **CC BY 4.0**. Redistributable with attribution.

  > Ahmadi S-A, et al. *IE-Map: A novel in-vivo atlas and template of the
  > human inner ear.* Zenodo 10625570. CC BY 4.0.

**Modifications:** affine registration to the canonical frame, normalization,
overlay re-rendering.

## 3. Optional temporal-bone context — OpenEar

**What we ship:** a decimated temporal-bone surface embedded as `BONE_LOD` in
`realtime_head_rotation.html`, instantiated by the viewer as `openearBoneLod`,
and selectable only through the `temporalBoneContext` context mode. It is an
optional context layer, not the default human-head model.

**Source and licensing basis (CONFIRMED clean):** OpenEar's `Bone.ply` from:

  > Daniel Manuel Sieber, Peter Erfurt, Samuel John, Gabriel Ribeiro dos
  > Santos, Daniel Schurzig, Mads Sølvsten Sørensen, Thomas Lenarz. *The OpenEar
  > library of 3D models of the human temporal bone based on computed tomography
  > and micro-slicing.* Zenodo. DOI
  > [10.5281/zenodo.1473724](https://doi.org/10.5281/zenodo.1473724). CC BY 4.0.

**Modifications and boundary:**

- surface/triangle decimation from `Bone.ply` to a browser-delivery LOD;
- serialization and embedding in the self-contained realtime HTML;
- approximate placement relative to the separately sourced David labyrinth;
- context-only presentation, with no same-specimen registration, validated
  anatomical placement, clinical claim, or patient-specific use.

The public-safe LOD metadata record is
`data/openear_bone_lod_v0_1_metadata.json`; it records the source hash, bounds,
decimation tool, face counts, modifications, attribution, and fail-closed
guardrails without embedding workstation paths or mesh arrays. The full OpenEar
`Bone.ply` and the lab-only generation record are not vendored into this public
repository.

## 4. Realtime viewer source-key bibliography resolution

`realtime_head_rotation.json` emits provenance keys for canal-frame normal and
along-canal axes. Every emitted key is resolved below. A derived, candidate, or
mirrored key is not an independent measurement and must retain its stated
boundary.

### Della Santina orientation family

Primary bibliography:

  > Della Santina CC, Potyagaylo V, Migliaccio AA, Minor LB, Carey JP.
  > *Orientation of human semicircular canals measured by three-dimensional
  > multiplanar CT reconstruction.* J Assoc Res Otolaryngol. 2005;6:191-206.
  > DOI [10.1007/s10162-005-0003-x](https://doi.org/10.1007/s10162-005-0003-x).

- `della_santina_2005_human_scc_orientation`: Della Santina Reid-frame canal
  orientation source.
- `della_santina_2005_pairwise_normal_cross_anterior_seed`: a pairwise-normal
  cross-product seed derived from the Della Santina orientation family; it is
  not an independently reported anterior centerline.
- `sagittal_mirror_of_right_native_della_santina_2005_pairwise_normal_cross_anterior_seed`:
  declared sagittal mirror of the preceding right-native derived seed; it is
  not an independent left anatomical oracle.

### Bradshaw / Johnson Chacko candidate families

Primary bibliographies:

  > Bradshaw AP, Curthoys IS, et al. *A mathematical model of human
  > semicircular canal geometry: a new basis for interpreting vestibular
  > physiology.* J Assoc Res Otolaryngol. 2010;11:145-159. DOI
  > [10.1007/s10162-009-0195-6](https://doi.org/10.1007/s10162-009-0195-6).

  > Johnson Chacko L, et al. *Analysis of Vestibular Labyrinthine Geometry and
  > Variation in the Human Temporal Bone.* Front Neurosci. 2018;12:107. DOI
  > [10.3389/fnins.2018.00107](https://doi.org/10.3389/fnins.2018.00107).

- `posterior_pscc_bradshaw_johnson_endpoint_blended_candidate`: candidate PSCC
  along-axis combining Bradshaw geometry with Johnson Chacko endpoint/length
  anchors; candidate status remains explicit.
- `sagittal_mirror_of_right_native_posterior_pscc_bradshaw_johnson_endpoint_blended_candidate`:
  declared sagittal mirror of that right-native candidate; not an independent
  left anatomical oracle.
- `horizontal_lscc_bradshaw_u3d_ampulla_utricle_registered_candidate`:
  right-native candidate LSCC along-axis derived from the Bradshaw geometry
  family and registered ampulla/utricle endpoint context.
- `sagittal_mirror_of_right_native_horizontal_lscc_bradshaw_u3d_ampulla_utricle_registered_candidate`:
  declared sagittal mirror of that right-native LSCC candidate; not an
  independent left anatomical oracle.

The canonical internal Johnson Chacko bibliography key is
`johnson_chacko_2018_vestibular_labyrinthine_geometry`; it resolves to the
Johnson Chacko citation above. The emitted composite keys preserve candidate
and transform lineage rather than pretending to be raw paper identifiers.

## 5. Normative reference statistics — cited numbers only

We embed **only numeric normative values** (means/SDs/ranges) for
cross-validation. We redistribute **no figures, text, or meshes** from these
works. Facts are not copyrightable; these are cited, not licensed.

- Bradshaw et al. 2010 (JARO) — semicircular-canal geometry model values.
- Spedaliere et al. 2025 (Anat Rec, CC BY-**NC-ND**) — normative membranous-
  labyrinth morphometry. NC-ND applies to their *expression* (figures/text),
  which we do not reuse; we cite their tabulated statistics only.

See `docs/validation/inner_ear_dimension_crossvalidation_v1_2026-06-22.md` and
`...v2...md` for exactly which numeric values are used and how.

---

## Reproducing the source geometry

The upstream meshes are **not vendored** in this repository (to keep the
release small and to route users to the authoritative, correctly-licensed
sources). `fetch_sources.py` documents and, where the source permits,
automates retrieval of:

- David 2016 Supplementary Data 1-3 (from the Sci. Rep. article page);
- IE-Map (from Zenodo 10625570).

The optional OpenEar temporal-bone context is traced separately to Zenodo
record 1473724 / DOI 10.5281/zenodo.1473724 and to the source LOD record named
in section 3. `fetch_sources.py` does not currently claim to fetch OpenEar.

Run `python data/fetch_sources.py --help` for details. The derived,
web-embedded geometry shipped here was produced from these sources via the
modification pipeline noted above.
