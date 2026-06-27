# Inner-ear dimensional cross-validation (authoritative, v2)

Specimen `david_2016_pmid_27604473` Ariadne morphometry (`Hsapiens_Cor.morph`) vs **Bradshaw AP et al. 2010, JARO 11(2):145-159, PMID 19949828**; corroborating: Spedaliere C et al. 2025, Anat Rec, PMID 41031437.

**Verdict.** Using the specimen's own Ariadne morphometry, all three inter-canal angles and the slender-duct lumen radii fall within the Bradshaw 2010 human population, and the lateral canal is the smallest as in humans. The radii of curvature exceed Bradshaw's because Ariadne reports an enclosed-area-equivalent radius of the full streamline loop (R ~ sqrt(area/pi)), not Bradshaw's canal-arc fit -- a definitional difference, not an abnormal specimen. The David bony labyrinth volume -- total AND the cochlear/vestibular split -- falls within the Spedaliere 2025 (n=54) normative ranges, independently confirming the ~1 um/unit scale. The David single specimen is therefore representative of the human population.

## Inter-canal angles (direct comparison)

| pair | David (Ariadne) | Bradshaw mean±SD | z | verdict |
|---|---|---|---|---|
| lateral_posterior | 92.1° | 89.443±5.73° | 0.46 | consistent_within_population |
| posterior_anterior | 96.67° | 91.643±3.688° | 1.36 | consistent_within_population |
| lateral_anterior | 78.5° | 85.684±4.968° | -1.45 | consistent_within_population |

## Radius of curvature (definition differs across studies)

| canal | David Ariadne (mm) | √(area/π) (mm) | Ariadne/√(area/π) | Bradshaw mean±SD | z |
|---|---|---|---|---|---|
| lateral | 3.736 | 3.615 | 1.034 | 2.685±0.216 | 4.87 |
| posterior | 4.135 | 4.015 | 1.03 | 3.319±0.196 | 4.16 |
| anterior | 4.001 | 3.842 | 1.042 | 3.45±0.22 | 2.51 |

Radius ratio (lateral:posterior:anterior) — David 1.0:1.107:1.071 vs Bradshaw 1.0:1.236:1.285; lateral smallest in both.

## Slender-duct lumen radius vs literature (0.13–0.20 mm)

| canal | David (mm) | within range |
|---|---|---|
| lateral | 0.175 | True |
| posterior | 0.197 | True |
| anterior | 0.191 | True |

## Bony volume vs Spedaliere 2025 (n=54, bony labyrinth)

Scale 0.9279 µm/unit (derived from the membranous lumen). Split: approximate plane between membranous cochlea and sacculus centroids (not Spedaliere's round-window/modiolar-axis plane).

| structure | David mm³ (@scale / @1µm) | Spedaliere mean±SD (range) | z (@scale / @1µm) | within range |
|---|---|---|---|---|
| total inner ear | 172.5 / 215.9 | 199.9±22.8 (143.1–244.6) | -1.2 / 0.7 | True |
| cochlear | 63.8 / 79.9 | 80.5±11.2 (52.7–107.7) | -1.49 / -0.05 | True |
| vestibular | 108.7 / 136.0 | 118.3±14.7 (82.8–151.8) | -0.65 / 1.2 | True |

## Caveats

- David values are the original authors' Ariadne computation for this exact specimen (mm), superseding v1's noisier mesh circle fit.
- Radius of curvature is not directly comparable across studies: Ariadne uses an enclosed-area-equivalent radius (confirmed: R/sqrt(area/pi) ~ 1.03-1.04); v1's independent arc fit (~2.9 mm lateral) matches Bradshaw's canal-arc definition and the Bradshaw value.
- Spedaliere 2025 (n=54) is the newest/largest normative reference but is bony-labyrinth; it corroborates human normative ranges rather than providing a like-for-like numeric comparison for these membranous values.
- Single specimen: representativeness is assessed against population means, not a guarantee for any individual patient.
