# Multi-source geometry overlay assessment (David 2016 vs IE-Map 2021)

**Verdict.** No global similarity transform co-registers the two sources: the best dense PSCC+LSCC fit leaves RMS = 64% of the David structure spread, and the inter-structure distance ratios span 0.562-2.945 (a clean overlay would give a constant ratio). IE-Map is a minimal/partial reconstruction of a different specimen in a different frame. The overlay viewer is therefore APPROXIMATE and for inspection only; single-source remains the sound basis for the canonical model.

## Best-effort similarity registration

| correspondence | structures | scale | RMS (% of David spread) |
|---|---|---|---|
| dense canal | PSCC, LSCC | 0.7094 | 64% |
| 4 centroids | PSCC, LSCC, common_crus, utricle_cue | 0.7367 | 59% |

Pairwise inter-structure distance ratio (David/IE-Map): 0.562–2.945 (a clean similarity would be constant).

`clean_overlay_achievable = False` (threshold 0.25).

## Research use

- **Canonical model:** IE-Map is set aside (not discarded): the canonical anatomy model stays SINGLE-source (David 2016), validated against Bradshaw 2010 and Spedaliere 2025. Mixing sources would inject this registration error into the model and lower accuracy.
- **Publication framing:** The quantified cross-source non-alignment (RMS ~64%; distance ratios 0.56-2.95) is candidate material for a methods/cautionary report on naive multi-source labyrinth overlay, alongside the Bradshaw radius-definition difference and the Spedaliere bony-vs-membranous scope distinction.

## Caveats

- IE-Map is a 'minimal' partial reconstruction: only PSCC and LSCC are clean curves; common crus is a 3-point stub and the utricle is a receiver cue, not a calibrated centroid.
- Different specimen + different normalisation frame -> no exact correspondence exists; the registration is best-effort only.
- For a faithful multi-source overlay, use same-specimen data or a landmark-based clinical-frame protocol; or compare against the Spedaliere 2025 statistical-shape-model mean (future work).
