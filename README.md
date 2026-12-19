# ALP-ttbar Toy MC v4.1 — Post-Registration

**Position-Only, Full and Two-Stage Material Tags in a Simplified LHCb VELO Geometry, with Three Variants of the Longitudinal Fit Term — Results**

- DOI: [10.5281/zenodo.25388157](https://doi.org/10.5281/zenodo.25388157)
- Pre-registration: [10.5281/zenodo.25194501](https://doi.org/10.5281/zenodo.25194501) (code: [ALP-ttbar-Toy-MC-v4.1-Prereg](https://github.com/wspaik5/ALP-ttbar-Toy-MC-v4.1-Prereg))
- Related: v4.0c exploratory pilot [10.5281/zenodo.25236454](https://doi.org/10.5281/zenodo.25236454)
- Date: 2026-12-19
- Author: Won Shik Paik (Independent Researcher, Auckland, New Zealand)

A toy Monte Carlo study of a displaced 17 MeV ALP → e⁺e⁻ in tt̄, not a detector simulation. v4.1 keeps the simplified LHCb VELO layout of v4.0 and runs the fit term in three variants on the same events: as published (L0), without the longitudinal term Δχ²_L (L1), and with the band distance capped at 6.25 mm (L2).

## Verdict: PARTIAL

C1, C3 and C4 were confirmed and C2 was refuted. Of the secondary predictions, S1, S2 and S4 were confirmed and S3 and S5 were refuted. The diagnostics D1 and D2 were confirmed. All three gates passed:

- **G0:** all 900 published v4.0 rows were reproduced with variant L0, 0 mismatches.
- **G1:** passed for L0, L1 and L2; stage 1 identical in all three.
- **G2:** worst ceiling fraction 0.00.

The registered run started at 2026-12-18 15:06 UTC (2026-12-19 04:06 NZDT), after the pre-registration was published, and took 4320 s. Nothing was changed after publication.

## Results

x = 0, means over seeds 500–599. R_UL = UL_pos/UL_full; above 1 the full tag is better. Cost is the held-out two-stage cost ρ − 1 = UL_2s/UL_full − 1 at the 3% budget. S_fix / B_fix are at the fixed full-tag threshold λ ≥ 9 (reported without prediction).

| Variant, arm | R_UL | S_full | B_full | S_fix / B_fix | Cost (3%) | f_fit |
|---|---|---|---|---|---|---|
| L0, M | 0.9867 | 689 | 0.68 | 689 / 0.68 | +0.45% | 0.8298 |
| L1, M | 1.1366 | 793 | 0.00 | 444 / 0.00 | +1.08% | 0.8298 |
| L2, M | 0.9867 | 689 | 0.68 | 689 / 0.68 | +0.45% | 0.8298 |
| L0, T | 1.2213 | 853 | 1.03 | – | +0.58% | 0.8298 |
| L1, T | 1.1366 | 793 | 0.00 | – | +1.08% | 0.8298 |

- **C1 confirmed.** The v4.0 ordering replicates to four decimal places: R_UL = 0.9867 (published 0.9867).
- **C2 refuted — the gap reverses.** Without Δχ²_L, R_UL = UL_pos/UL_full = 1.137: the full tag's toy UL proxy is 12.0% lower than that of the position-only tag. The paired shift is +0.150 ± 0.001 and positive in all 100 seeds. The registered criterion |R_UL − 1| counts a reversal larger than the original gap as not closing it. The direction agrees with the hypothesis that the measured-position Δχ²_L costs the full tag its advantage; the size is about 11 times the gap.
- **S3 refuted.** With the true vertex position, Δχ²_L adds only 0.085 to R_UL (margin 0.10). Most of the full tag's advantage comes from the transverse term.
- **C3, D1 confirmed.** The cap changes nothing at x = 0 and at most 0.0017 at x = 400.
- **C4, S4 confirmed; S5 refuted.** The 3% held-out cost stays below 1% up to x = 200 for L0; with the stronger full tag of L1 the same stage-1 loss costs +1.08%.
- **D2 confirmed.** Under L0 the sign of R_UL − 1 changes three times over the overlay grid.

**Reading.** In this toy a longitudinal distance-to-material term built from a vertex position with about 1 mm resolution does more harm than good: without it the full-tag optimum has no background in any seed (B_full 0.68 → 0.00) and more signal (689 → 793). With the true position the same term helps. A resolution-aware term, and the VELO-like resolution of v4.2, are the natural next tests.

## Files

- **Registered outputs:**
  - `v41_prereg_results.json` (md5 `e59b61fd1e63a08bbceafea3c41e6269`)
  - `v41_prereg_per_seed.csv` (md5 `29db927b6d3e99e92566ec463de777f9`)
  - `v41_prereg_prediction_scorecard.csv` (md5 `035112e3bfa45b7bf1f22dec38eeb089`)
  - `v41_prereg_timing.csv` (md5 `a0a00979a1ce9a48da5e74fe309977f3`)
  - `registered_run.log`
  - `v41_registered_closure.json`: the G0 record of the registered run. The runner repeats G0 and rewrote `v41_prefreeze_closure.json` (only the runtime changed, 611.3 s → 653.8 s); the pre-registration file has been restored, so the pre-registration package below is byte-identical to its archive.
- **This report:**
  - `generate_v41_postreg.py`
  - the post-registration PDF
- **Pre-registration package, unchanged:**
  - `run_v41_prereg.py` (md5 `c27bb40759990883f5d2de2d53ae49c1`), `fitterm_v41.py` (md5 `cae2acfccb5cc0aaddc496c5fc1eb588`)
  - `logic_tests_v41.py` and its output, `analytic_expectations_v41.py` and its `.json`
  - `v41_prefreeze_closure.json`, `closure_run.log`, `smoke_run.log`, `superseded/`
  - the pre-registration PDF, `generate_v41_prereg.py`, `README_prereg.md`
  - v4.0b–v3.2 modules and reference data, `frozen/`

## Reproduce

Run in a separate, freshly unzipped copy: the registered run overwrites the four `v41_prereg_*` output files.

```
python run_v41_prereg.py            # registered run (G0, then seeds 500-699), ~72 min on 2 cores
python generate_v41_postreg.py      # this report from the registered outputs
```

- Requires Python 3, NumPy, SciPy, Matplotlib and ReportLab. The frozen modules are MD5-verified at start-up.
- The run was made on Linux with 2 worker processes (spawn start method).
- The PDF generators load the DejaVu fonts from `/usr/share/fonts/truetype/dejavu/`. On other systems, change those paths or install the fonts.
- A rerun should reproduce every per-seed value. The results JSON and the timing file record run times, so their MD5 can differ from the archived files even when all values agree; compare values, not the file hash.

## Next

- **v4.0c follow-up (next):** a pre-registered test of near/far material categories in a joint dielectron mass fit, following the rare-decay strategy described by E. Smith and used in LHCb B → μ⁺μ⁻ measurements. L0 is the registered baseline; L1 is reported as a secondary selection.
- **v4.2:** VELO-like vertex resolution and the nearly field-free region, then an η scan. Prediction proposed for its pre-registration: as σ_z falls, R_UL(L0, arm M) approaches the arm-T value.
- **Later:** a resolution-aware longitudinal term, a stage-1 score with a kinematic term, non-uniform material changes, and a combined material-and-resolution scan towards FCC-ee-like vertex detectors.
- **Outside the scope of this series:** whether these toy-level trends hold in a full chain (Geant4-based simulation with the experiment's own tracking and vertex reconstruction, e.g. Key4hep for FCC-ee) is not tested here and would be required before any statement about detector performance. A fast-simulation check (e.g. the IDEA detector in Key4hep) is a possible intermediate step for the FCC-ee extension.

## License

Code: MIT. Text and figures: CC BY 4.0.
