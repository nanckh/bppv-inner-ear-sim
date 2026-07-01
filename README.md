# bppv-inner-ear-sim

Qualitative educational/research simulation of **Benign Paroxysmal Positional
Vertigo (BPPV)** otoconia dynamics on a **published single-specimen human
inner-ear geometry** (cross-validated to normative literature), with
self-contained interactive 3D viewers. The geometry is literature-derived; the
particle dynamics are synthetic and qualitative, not source-calibrated CFD.

**▶ Live demo:** https://nanckh.github.io/bppv-inner-ear-sim/

> ⚠️ **Non-clinical, educational/research use only.** This is a mechanistic
> *teaching and research* simulator. It is **not** a medical device and **not**
> for patient-specific diagnosis, treatment planning, or any clinical decision.

---

## What this is

A small, dependency-closed pipeline that:

1. renders a **canonical human membranous labyrinth** (full semicircular-canal /
   vestibule / cochlear geometry) derived from a published specimen, and
   **cross-validates** its dimensions against independent normative literature;
2. animates **BPPV otoconia behavior** (canalithiasis and cupulolithiasis, across
   posterior / horizontal / lateral canals and several representative episodes)
   *inside that real geometry*;
3. ships everything as **self-contained HTML viewers** (geometry + simulation
   frames baked in; only three.js from a CDN) that run with **zero Python**.

### Statement of need

Existing BPPV teaching tools are either schematic cartoons (anatomically
unfaithful) or full quantitative CFD studies (not reusable, not openly
released). This project fills the gap with an **openly-licensed, anatomically
grounded, reproducible** simulator whose geometry is **validated against the
literature**, suitable for **education and as a research scaffold**.

### Honest scope (read this before citing)

- The physics is **synthetic-scaled and qualitative-educational** — it
  reproduces the *direction, sequence, and qualitative dynamics* of otoconia
  motion and nystagmus, **not** a quantitative computational-fluid-dynamics
  solution. It is **distinct from** quantitative CFD work (e.g. Aran-Tapia
  2024) and does not claim their numerical fidelity.
- Geometry is from a **single specimen** (cross-validated against normative
  ranges, not a population model).
- Absolute radii are **method-limited** and not independently validated; angular
  relationships and lumen consistency are the validated quantities. See
  `docs/validation/`.

---

## Quick start

### Run the viewers (no Python needed)

Open any of these in a modern browser (they fetch three.js from a CDN):

- `full_labyrinth.html` — single-specimen anatomy (cross-validated to normative ranges)
- `simulator_anatomy.html` — BPPV otoconia animated in a published human labyrinth
  geometry (multiple canals / episodes)
- `overlay.html` — multi-source overlay (labelled **APPROXIMATE**)
- `index.html` — landing page linking the three viewers

To serve locally:

```bash
python -m http.server 8000   # from the repo root, then open http://localhost:8000
```

### Run / test the source

```bash
pip install -e ".[dev]"
pytest                 # runs the included module tests
ruff check .
```

The package is stdlib-only (no runtime dependencies). It retains its
development package name `bppv_sim_lab.physics_sandbox` for import stability.

Some tests are grounded on a private, non-redistributable source library
(textbook surfaces and single-specimen scan geometry) that is **not** shipped
with this repository. Those tests **skip automatically** when the library is
absent, so `pytest` is green on a bare checkout. If you have a local copy, it is
discovered as a sibling directory of the checkout (`../bppv-source-library`) by
default; set `BPPV_SOURCE_LIBRARY_ROOT` to point at it anywhere else:

```bash
export BPPV_SOURCE_LIBRARY_ROOT=/path/to/bppv-source-library
pytest                 # source-grounded tests now run instead of skipping
```

---

## Repository layout

```
bppv-inner-ear-sim/
  README.md  LICENSE  LICENSE-DATA  NOTICE
  pyproject.toml
  index.html  full_labyrinth.html  simulator_anatomy.html  overlay.html  # static viewers (served by Pages)
  robots.txt
  src/bppv_sim_lab/physics_sandbox/     # 23 dependency-closed modules
  tests/                                # tests for the included modules
  data/
    fetch_sources.py  PROVENANCE.md     # upstream source retrieval + provenance
  docs/
    validation/                         # dimensional cross-validation reports
    research/                           # scenario design catalog + supporting notes
    release_licensing_memo_2026-06-25.md
```

This is a **curated release subset** of a larger research repository: only the
dependency-closed anatomy, validation, and simulator modules are shipped here
(verified import closure). The BPPV scenario design surface is documented in
`docs/research/representative_bppv_scenario_design_catalog_2026-06-11.md`.

---

## Licensing — code and data are licensed separately

| Part | License | File |
|---|---|---|
| **Source code** (`src/`, `tests/`, scripts) | **MIT** | `LICENSE` |
| **Derived geometry assets** (geometry baked into the viewers) | **CC BY 4.0** | `LICENSE-DATA` |

The inner-ear geometry is **derived (with modifications) from third-party
CC BY 4.0 datasets** and must carry attribution. Required attribution strings,
upstream citations, and the list of modifications are in **`NOTICE`** and
**`data/PROVENANCE.md`**.

- **Full labyrinth:** derived from David et al. 2016, *Sci. Rep.* 6:32772
  (CC BY 4.0; Supplementary Data 1-3).
- **Overlay:** derived from Ahmadi et al., *IE-Map* (Zenodo 10625570, CC BY 4.0).
- **Normative validation:** Bradshaw et al. 2010 (JARO) and Spedaliere et al.
  2025 (*Anat Rec*) — **cited numeric values only**; no figures/text/meshes
  redistributed.

Modifications to the upstream geometry (decimation, normalization, mirroring,
centerline-tube re-rendering) are noted as required by CC BY 4.0 — see
`data/PROVENANCE.md`.

---

## Citation

A software DOI (Zenodo archive) and the accompanying tool/methods paper will be
linked here on release. Until then, please cite the repository and the upstream
geometry sources listed in `NOTICE`.

## Disclaimer

This software is provided "as is", for **education and research only**. It is
**not** a medical device, **not** validated for clinical use, and must **not**
be used for diagnosis or treatment. See `LICENSE` for the full warranty
disclaimer.
