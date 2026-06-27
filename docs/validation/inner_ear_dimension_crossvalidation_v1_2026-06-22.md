# Inner-ear dimensional cross-validation

Specimen `david_2016_pmid_27604473` vs reference **Bradshaw AP et al. 2010, JARO 11(2):145-159, PMID 19949828**.

**Verdict.** Inter-canal angles measured from the lateral canal and the lateral lumen/radius ratio are consistent with the Bradshaw 2010 human population; absolute canal radii and the posterior-anterior angle are NOT yet validated because the planar circle fit to the thin membranous slender duct of a twisted canal is not comparable like-for-like with Bradshaw's full-canal measurements.

## Inter-canal angles (scale-free)

| pair | David | Bradshaw mean±SD | z | verdict |
|---|---|---|---|---|
| lateral_posterior | 85.39° | 89.443±5.73° | -0.71 | consistent_within_population |
| posterior_anterior | 60.76° | 91.643±3.688° | -8.37 | outside_population_range |
| lateral_anterior | 88.27° | 85.684±4.968° | 0.52 | consistent_within_population |

## Canal radius of curvature (ratios, normalised to lateral)

| canal | David ratio | Bradshaw ratio | |Δ| | fit reliable |
|---|---|---|---|---|
| lateral | 1.0 | 1.0 | 0.0 | True |
| anterior | 0.844 | 1.285 | 0.441 | False |
| posterior | 1.031 | 1.236 | 0.205 | False |

## Lumen/radius ratio (lateral): David 0.0651 vs literature [0.045, 0.065] — consistent: True

## Caveats

- Bradshaw measures the full semicircular canal; here only the membranous slender duct (Sa/Sl/Sp) is measured -- related but not identical paths.
- Canals are non-planar (Bradshaw twist ~21-26 deg); a single-plane circle fit is least reliable for the most twisted (anterior) canal.
- The unit->mm scale cannot be pinned from radii because the per-canal implied scales disagree; absolute mm values are therefore not reported.
- Next step for full radius validation: a twist-aware full-canal centerline (ampulla+duct+crus) and a 3D circle/helix fit matching Bradshaw's radius definition.
