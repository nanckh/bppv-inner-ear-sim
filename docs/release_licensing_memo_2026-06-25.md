# Release licensing memo — data + code (deploy + open-source paper)

Date: 2026-06-25
Lane: Green — research/orientation note. **Not legal advice.** Confirm the one
open item below (and your institution's policy) before any public release.

Goal: confirm we may (a) publicly deploy the inner-ear viewers and (b) open-source
the pipeline for a tool/methods paper, and define the licensing model.

## Verdict at a glance

| Asset | License | How we use it | Redistribute? |
|---|---|---|---|
| David et al. 2016 (Sci. Rep. srep32772) 3D models | **CC BY 4.0** (article + its Supplementary Data 1–3) | canonical full-labyrinth geometry (decimated) | ✅ yes, with attribution — **one confirmation pending** |
| IE-Map 2021 (Zenodo 10625570) | **CC BY 4.0** (confirmed on Zenodo) | overlay viewer (registered IE-Map canals) | ✅ yes, with attribution |
| Spedaliere et al. 2025 (Anat Rec) | CC BY-**NC-ND** | only numeric normative values cited | ✅ facts are not copyrightable; do NOT redistribute their figures/text/mesh |
| Bradshaw et al. 2010 (JARO) ESM | journal/ESM | only numeric values cited | ✅ cite the values (facts) |
| This code (`bppv-sim-lab`) | none yet | the pipeline | ⛳ add an OSI license (see below) |

## Per-source detail

### David 2016 — canonical anatomy (the geometry we ship)
- The Scientific Reports article is **CC BY 4.0** (`creativecommons.org/licenses/by/4.0/`,
  © The Author(s) 2016). The article text states the 3D membranous-labyrinth
  surfaces are **Supplementary Data 1, 2 and 3** of the article. Supplementary
  Data published with a CC BY article are normally covered by the article's CC BY
  license. → our decimated derivative surfaces are redistributable **with
  attribution + indication of changes**.
- **One open item:** we actually decoded the **EarBank "TestData" archive** from
  `earbank.org` (the Ariadne toolbox test data), not the Sci. Rep. Supplementary
  Data files directly. The toolbox is described as "freely available," but the
  TestData archive carries no explicit license file in our copy. **Action:**
  either (i) confirm the earbank.org download/TestData terms, or (ii) anchor our
  provenance to the Sci. Rep. **Supplementary Data 1–3** (clearly CC BY 4.0) and
  state we use the same specimen's published surfaces. (ii) is the safe default.
  A short note to the authors (David/Curthoys group) can also close it.

### IE-Map 2021 — overlay viewer (CONFIRMED clean)
- Zenodo record 10625570 ("IE-Map: A novel in-vivo atlas and template of the human
  inner ear", Ahmadi et al.) is **CC BY 4.0**. → the transformed IE-Map canals in
  the overlay viewer are redistributable **with attribution**.

### Spedaliere 2025 — normative reference (numbers only)
- CC BY-**NC-ND** (NonCommercial, NoDerivatives). We embed only **numeric
  normative statistics** (means/SDs/ranges from Tables 1–2). Facts/data are not
  copyrightable, so citing the numbers is fine. **Do NOT** redistribute their
  figures, text, or any mesh, and avoid presenting our use as a "derivative" of
  their work. Cite normally.

### Bradshaw 2010 — normative reference (numbers only)
- We embed pooled means/SDs computed from the public ESM. Same as above: cite the
  values; we redistribute no copyrighted expression.

## Code license recommendation
- Add a top-level `LICENSE` with a permissive OSI license. **Recommended: MIT**
  (shortest, most common for research software, accepted by JOSS). Choose
  **Apache-2.0** instead only if an explicit patent grant matters to you.
- Keep **two licenses, clearly separated** (standard for data+code projects):
  - **Code** → MIT (or Apache-2.0): everything in `src/`, `tests/`, build scripts.
  - **Data-derived assets** (decimated David geometry, transformed IE-Map geometry,
    the committed viewer HTML/JSON that embed them) → **CC BY 4.0**, with an
    `ATTRIBUTION`/`NOTICE` file crediting the upstream sources.
- State the split in `README` and a `LICENSE-DATA` / `NOTICE` file.

## Required attribution strings (put in NOTICE + viewer footers + paper)
- David geometry: "Inner-ear membranous-labyrinth geometry derived (decimated/
  re-rendered) from David et al. 2016, Sci. Rep. 6:32772 (CC BY 4.0); specimen
  surfaces from the article's Supplementary Data / EarBank Ariadne dataset."
- IE-Map: "Partial-labyrinth geometry derived from Ahmadi et al., IE-Map
  (Zenodo 10625570, CC BY 4.0)."
- Normative refs: cite Bradshaw et al. 2010 (JARO) and Spedaliere et al. 2025
  (Anat Rec) for the validation statistics.

## Deployment / publication compliance checklist
- [ ] Close the one David/EarBank TestData-terms item (confirm or anchor to Sci. Rep. Supp Data).
- [ ] Add `LICENSE` (MIT) for code.
- [ ] Add `LICENSE-DATA` (CC BY 4.0) + `NOTICE`/`ATTRIBUTION` for derived assets.
- [ ] Put attribution in each deployed viewer (footer/credits panel) and in the paper.
- [ ] Indicate changes (decimation, mirroring, normalization) — CC BY requires noting modifications.
- [ ] Do not vendor Spedaliere/Bradshaw figures or text; numbers + citation only.
- [ ] Non-clinical disclaimer on the deployed site (educational, not diagnostic).

## Bottom line
Both geometries we redistribute (David canonical, IE-Map overlay) are **CC BY 4.0**,
so public deployment + open-source are viable **with attribution**. The only thing
to close is the David/EarBank TestData download-terms confirmation (or anchor
provenance to the CC BY 4.0 Sci. Rep. Supplementary Data). Add MIT for code +
CC BY 4.0 + NOTICE for the derived assets. See the companion release-curation
manifest for what to ship.
