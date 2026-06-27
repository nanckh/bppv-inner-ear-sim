# Representative BPPV Scenario Design Catalog

Date: 2026-06-11

Status:
`representative_bppv_scenario_design_catalog_ready_nonclinical`.

Packet id:
`representative_bppv_scenario_design_catalog`.

Scope:
`representative_bppv_scenario_catalog_no_source_values_no_clinical_selection`.

This packet names a starter set of representative BPPV scenario designs before
adding more variants. It is program-visible metadata exposed through the
particle-fluid runtime report field
`representative_bppv_scenario_design_catalog`. It does not create new runtime
behavior, source-derived values, source-derived geometry, diagnosis, laterality
inference, treatment logic, or patient-scoped scenario selection.

## Starter Scenarios

| Scenario key | Label | Family | Canal aliases | Mechanism slots | Runtime readiness |
|---|---|---|---|---|---|
| `posterior_canalolithiasis_single_canal` | Posterior canalolithiasis | `single_canal` | `PSCC` | `posterior.canalolithiasis` | `active_single_canal_particle_runtime_available` |
| `horizontal_canalolithiasis_single_canal` | Horizontal canalolithiasis | `single_canal` | `LSCC` | `horizontal.canalolithiasis` | `active_single_canal_particle_runtime_available` |
| `horizontal_cupulolithiasis_single_canal` | Horizontal cupulolithiasis | `single_canal` | `LSCC` | `horizontal.cupulolithiasis` | `design_named_runtime_behavior_not_created` |
| `same_labyrinth_pscc_lscc` | Same-labyrinth PSCC plus LSCC | `multiple_canal` | `PSCC`, `LSCC` | per-site `canalolithiasis_or_cupulolithiasis` | `p0_episode_runtime_available_with_generic_mechanism_slots` |
| `bilateral_lscc` | Bilateral LSCC | `multiple_canal` | `LSCC`, `LSCC` | per-site `canalolithiasis_or_cupulolithiasis` | `inventory_only_runtime_episode_not_created` |
| `bilateral_pscc` | Bilateral PSCC | `multiple_canal` | `PSCC`, `PSCC` | per-site `canalolithiasis_or_cupulolithiasis` | `p0_episode_runtime_available_with_generic_mechanism_slots` |

## Design Meaning

The catalog intentionally separates three things:

- already executable particle-transport scenarios:
  `posterior_canalolithiasis_single_canal` and
  `horizontal_canalolithiasis_single_canal`
- first named cupulolithiasis candidate:
  `horizontal_cupulolithiasis_single_canal`
- multiple-canal topology representatives:
  `same_labyrinth_pscc_lscc`, `bilateral_lscc`, and `bilateral_pscc`

The first cupulolithiasis candidate is named, but no cupulolithiasis-specific
runtime behavior is created by this catalog. Its next design need is to define
the cupula-attached material state before any solver behavior.

Multiple-canal rows use neutral site tokens:

- `labyrinth_1.posterior`
- `labyrinth_1.horizontal`
- `labyrinth_2.posterior`
- `labyrinth_2.horizontal`

They are not left/right labels and do not infer affected side.

## Summary

- Scenario count: `6`
- Single-canal scenario count: `3`
- Multiple-canal scenario count: `3`
- Posterior family scenario count: `3`
- Horizontal family scenario count: `4`
- Exact single-mechanism scenario count: `3`
- Deferred per-site mechanism scenario count: `3`
- Exact canalolithiasis scenario count: `2`
- Exact cupulolithiasis scenario count: `1`
- Active single-canal runtime scenario count: `2`
- P0 multiple-canal episode runtime starter count: `2`
- Inventory-only scenario count: `1`
- Design-named runtime behavior not created count: `1`
- New runtime behavior count: `0`
- Cupulolithiasis-specific runtime behavior count: `0`
- Source value count: `0`
- Clinical selection count: `0`

## True Catalog Flags

- `representative_scenario_catalog_created = true`
- `single_canal_representatives_named = true`
- `posterior_representative_named = true`
- `horizontal_canalolithiasis_representative_named = true`
- `horizontal_cupulolithiasis_representative_named = true`
- `multiple_canal_representatives_named = true`
- `same_labyrinth_pscc_lscc_representative_named = true`
- `bilateral_lscc_representative_named = true`
- `bilateral_pscc_representative_named = true`
- `neutral_labyrinth_tokens_used = true`
- `future_scenario_expansion_allowed = true`

## False Catalog Flags

- `new_runtime_behavior_created = false`
- `cupulolithiasis_specific_runtime_behavior_created = false`
- `source_values_imported = false`
- `source_derived_geometry_created = false`
- `diagnostic_canal_selection_created = false`
- `laterality_inference_created = false`
- `clinical_output_authorized = false`
- `treatment_recommendation_created = false`
- `patient_data_included = false`
- `patient_scoped_selection_created = false`

## Runtime Report Surface

The compact runtime surface is exposed at:

- `representative_bppv_scenario_design_catalog`

It carries:

- all six scenario keys
- three single-canal representatives
- three multiple-canal representatives
- `horizontal_cupulolithiasis_single_canal` as the first named cupulolithiasis candidate
- summary counts showing no new runtime behavior and no clinical selection

## Expansion Policy

Additional scenarios can be added later as new rows, without changing the
meaning of the starter set. Obvious future additions include anterior canal
variants, same-labyrinth three-canal variants, crossed dual-labyrinth variants,
and exact mechanism-resolved multiple-canal variants.

## Next Safe Goal

`select_first_named_cupulolithiasis_scenario_for_runtime_design_no_source_values`.
