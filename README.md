# fidelity-ledger

Sealed forward predictions from the [fidelity](https://github.com/zakhardavydov/fidelity) harness. Nothing here is ever edited: new predictions and their resolutions are appended.

## Format

`gaia/predictions.jsonl` holds one JSON entry per line:

```
{"seq": n, "prev": "<hash of entry n-1>", "sealed_at": "...", "payload": {...}, "hash": "<sha256>"}
```

`hash` is the SHA-256 of the entry's canonical JSON without `hash` (keys sorted, no spaces). Each entry includes the previous entry's hash, so changing any line breaks every line after it. Check the chain with:

```
python -c "from verify_ledger import Ledger; print(Ledger('gaia/predictions.jsonl').verify(), 'entries OK')"
```

The git history of this repository timestamps each head hash.

## Gaia DR4 batch 1 (sealed 2026-12-17)

These are 183 Gaia DR4 astrometric companion candidates. The predictions come from an independent re-fit of the DR4 epoch astrometry (released 2026-12-02). Each candidate has a delta-BIC above 20 and a closed period range. Its host sits on the main sequence, which screens out near-twin binaries. The implied dark-companion mass is below 80 Jupiter masses, and none of the candidates is in the NASA Exoplanet Archive.

Each prediction gives:

- the host's radial-velocity semi-amplitude, both from the Monte Carlo (`K_ms`) and with the empirical widening (`K_ms_calibrated`)
- the period range
- the eccentricity
- the time of periastron
- the companion mass

The resolution rule is written into each entry. In short, a prediction is a **hit** if a published RV orbit has K inside `K_ms_calibrated` and a period inside the predicted range. It is a **miss** if the system is double-lined or K falls outside that range. It is **void** if no RV data exists by 2029-12-31.

Head hash of batch 1: `55753d152e3601eccd802ae753eddc347e9dea9daf62f52332c61aa178b6d32c`

## Gaia DR4 batch 2 (sealed 2026-12-17)

These are 1,962 candidates from a search of every star within 200 pc in the DR4 bulk epoch astrometry (1.01 million stars). They use a magnitude-dependent noise model calibrated on 617,000 quiet stars. Each candidate:

- has no DR4 non-single-star solution of any kind (no orbit, acceleration or other model)
- has a delta-BIC above 200; at that level the false-positive rate on quiet control stars is below 0.03%
- has a period of 30–4,000 d with a closed period range
- sits on the main sequence
- has an implied dark-companion mass below 80 Jupiter masses
- is not a NASA Exoplanet Archive host and is not in batch 1

Each entry carries `tier` (`planetary`, 112 entries, below 13 Jupiter masses; or `brown_dwarf`) and `context`, which gives RUWE, photometry and colour-magnitude offset.

Many hosts with a high RUWE will turn out to be stellar binaries with a luminous companion. In those systems the photocentre orbit is smaller than the star's, so K is under-predicted and the entry resolves as a miss. That is the test.

Head hash of batch 2: `dde023688ad7ea466df0df325acc7566eb3fde441e63a21564822b8d6d0155d8`

## Pre-check of batch 2 against Gaia DR4 epoch radial velocities (appended 2026-12-17)

Entry 2145 is an annotation, not a resolution. It tests every batch-2 orbit against DR4's own epoch radial velocities (`RvsEpochParametersSingle`). Those RVs existed when the batch was sealed, but the search never saw them. Each sealed orbit fixes the shape of the host's RV curve, so a two-parameter fit measures its semi-amplitude.

On DR4's own published astrometric orbits, the method agrees with the RVs: for 8,455 AstroSpectroSB1 solutions, the median ratio of measured to predicted K is 1.02. Batch 2 does not hold up:

- 1,502 of the 1,962 candidates have epoch RVs.
- 557 of those have RVs precise enough to refute the prediction.
- Of those 557, 487 move far less than the astrometric orbit implies and only 70 are consistent.

Most of batch 2 is therefore expected to resolve as misses. The likely cause is close, partly resolved pairs. Their image centroid depends on the scan angle, and an orbit model can mistake that for motion. Later batches are screened for this.

Head after the annotation: `2e9cab30183ea13601d555c6de52068272cef67cf904eff132179c36ce7992ba`

## Gaia DR4 batch 3 (sealed 2026-12-17)

Entries 2146-3910: 1,765 astrometric orbits that are not in DR4's astrometric orbit table and that DR4's own epoch radial velocities already confirm under a tight criterion. They come from a joint astrometry + epoch-RV search of every star within 200 pc (fidelity `docs/gaia-step4.md`).

Selection (criterion C_t): the RVs are consistent with the astrometric orbit's shape (reduced chi2 < 3), the measured K is more than 5 sigma, and |log10(K_rv / K_pred)| < 0.15 dex. On a 20,000-star bench, swapping RV series between stars gives about 1.5% of this count by chance. On DR4's own orbits the same RV test agrees with the astrometric K to 0.05 dex.

Unlike batches 1 and 2, these orbits are not untested: the DR4 RVs that confirm them are recorded in each entry under `evidence_existing`. The forward prediction is the orbit itself:

- **Gaia DR5** should publish an orbital solution with a period inside `period_days`.
- An RV orbit should match `K_ms_calibrated` for blended (single-lined) spectra. Gaia RVS velocities of an unresolved binary follow the photocentre, so this holds for any companion. For spectra that resolve both stars, it should match `K1_resolved_lines_kms`, the host's K from a photocentre model with the colour-magnitude diagram choosing the companion's brightness. This is null for evolved stars, where the model does not apply.

A prediction is a **miss** if DR5 (or an RV orbit) finds a period outside the range, or if DR5 epoch astrometry shows no orbital motion. It is **void** if neither exists by 2031-12-31. Tiers: 24 `brown_dwarf` (median dark-companion mass below 80 Jupiter masses), 1,741 `stellar`, none planetary. Four sources were also in earlier batches, marked in `context.previously_sealed_in`.

Head hash of batch 3: `e4d757fb4ad7fd2c308d03315aaa388798ac8be09ba202a138f4a700de0f9ec5`

## Gaia DR4 batch 4 (sealed 2026-12-18)

Entries 3911-4245: 335 astrometric orbits from a second survey search that ties the epoch-RV curve to the astrometric orbit (a coupled fit, fidelity `docs/gaia-step4.md` section 6). They pass the same tight RV criterion C_t as batch 3, are not in batch 3 or in DR4's astrometric orbit table, and have periods above 300 days.

Selection and chance: the coupled search confirms 422 C_t orbits outside batch 3. An RV-swap null test puts the chance confirmations almost entirely below 300 days, so only the 335 above 300 days are sealed. Their chance rate is at most about 5% (a conservative bound that assigns every chance match to this group).

Predictions and resolution rules are the same as batch 3 (DR5 orbit period inside `period_days`; RV orbit K inside `K_ms_calibrated`, or within a factor 2.6 of `K1_resolved_lines_kms` for resolved lines; void if neither exists by 2031-12-31).

Caveat: most of these periods exceed DR4's ~2,000-day time span. 294 of the 335 entries predict an open-ended period (`period_days = [lower, best, null]`), so DR5 can refute them only with a shorter period. 137 have a DR4 acceleration solution and 181 have no DR4 non-single-star solution. Tiers: 7 `brown_dwarf`, 328 `stellar`. One source was in batch 2 (`context.previously_sealed_in`).

Head hash of batch 4: `ebcaee4aea559424f5700850501bcd2de6e87f75001142087b30ecd97fea3442`
