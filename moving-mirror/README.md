# Moving mirror — A — tracked anchor, drifting meaning-homes

Classical toy simulations only. No claim about nature, quantum mechanics,
brains, consciousness, gravity, spacetime, genetics, or medical benefit.
External replication: zero. Old bars never moved; FAILs kept in each
version's results.md. "100%" = new preregistration on fresh disjoint seeds.

Scores: exp-a 6/9, exp-a2 11/12, exp-a3 12/12 (both seed sets each).

Each experiment folder: prereg.md (frozen before code, sha256 where
present), audit.py, test_audit.py, results.md, results.json.
Run tests per folder (module names repeat across folders):
`cd moving-mirror/<exp> && python3 -m pytest -q test_audit.py`

Full evaluation: sparkainlp-x/dna-civilization-euclid moving-mirror-eval/
(INVENTORY.md, SUMMARY.md, FINAL.md).

## Noise for higher calibration (N1/N2, 2026-12-26)

Scores (both fresh seed sets each): exp-n1 10/10, exp-n2 7/10.
Law: known subtractive dither helps where a nonlinearity binds —
quantized reports (step 6x report sd) taxed the A3 mirror 1.25x,
dither at half-step recovered MSE to 0.89/0.88x of quantized,
home-estimate MSE 0.75/0.74x, sham (wrong-channel subtraction)
1.12/1.14x worse, over-dose plateau, stationary tax 1.001 and gate
abstention restored (quantized gate false-opened 0.87 stationary,
dithered 0.008/0.003); at step 2x report sd dither bought nothing
(exploratory ratio 1.000 — ambient noise already dithers).
Stochastic-resonance gate noise under sub-threshold drift opened
sooner (t~15 vs ~110) and cut time-averaged MSE 0.934x, but a matched
deterministic threshold lowering got 0.937x at stationary tax
1.009/1.011 vs SR 1.128/1.127 — noise on a threshold statistic is a
noisy threshold move, dominated by moving the threshold. FAILs kept
in each results.md. Classical toys only, zero external replication.
