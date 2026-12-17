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
