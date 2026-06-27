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

## 3. Normative reference statistics — cited numbers only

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

Run `python data/fetch_sources.py --help` for details. The derived,
web-embedded geometry shipped here was produced from these sources via the
modification pipeline noted above.
