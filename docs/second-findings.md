# Reviewed arrivals · 23 December 2026

**Three manual matches, zero fully validated pairs. Shelve the project under the agreed decision rule.** Real analyst readings support the ambiguity and the choice of station. The fixed waveform detector could not independently reproduce all ten readings for any pair. This distinguishes a reproducibility failure from evidence against the geometry.

## What changed

The [second protocol](second-protocol.md) kept the [first pass](findings.md) catalogue, site pool, detector and timing limits. Of 9,428 time-defining P rows, 2,355 passed the NEIC manual quality filter. Channel, geometry and time association yielded 515 event-site combinations, 510 after uniqueness checks. 49 events had at least five eligible sites. Excluding the three prior pairs left 4,733 distant pairs, 11,947 covered triples, 154 tight model triples and 96 qualifying configurations across 16 pairs.

Only the frozen top three were checked. Selection used availability of all five manual picks, broad association windows and the initial triple's times. Extra times did not score that configuration, though a site could enter another triple. The four Alaska events recur across pairs. Eight waveform windows were already known from the first pass. This was neither a blind replication nor three independent samples.

| Code | ComCat event | ISC origin | Latitude, longitude | Depth km |
|---|---|---|---|---:|
| A | ak0219neiszm | 620004177 | 55.3635, −157.8876 | 35 |
| B | us7000clnv | 619039216 | 52.7551, −168.2401 | 23 |
| C | us70006cb6 | 615777320 | 51.3808, −175.5115 | 20 |
| D | us6000b56k | 618671127 | 54.7905, −161.2041 | 35.15 |

## Manual results

Seconds relative to the first station. The remaining columns follow the station order. WVT was the weak choice and MAJO the decisive choice each time.

| Pair | Reference and other stations | First event offsets | Second event offsets |
|---|---|---|---|
| A/B, 734 km | ANMO SSPA WCI WVT MAJO | 93.71, 70.94, 76.81, 47.23 | 92.69, 71.99, 76.39, −49.95 |
| C/B, 520 km | HKT SSPA WCI WVT MAJO | 18.12, −1.73, 2.38, −194.03 | 18.50, −2.20, 2.20, −124.14 |
| D/C, 1,026 km | CCM TUC WCI WVT MAJO | −53.78, 20.83, 25.29, −33.25 | −55.80, 20.06, 24.17, −172.24 |

| Pair | Manual spread, triple / with weak | Weak difference, model / manual | Strong difference, model / manual |
|---|---:|---:|---:|
| A/B | 2.07 / 2.07 | 0.16 / 0.42 | 96.60 / 97.18 |
| C/B | 0.85 / 0.85 | 0.10 / 0.18 | 70.71 / 69.89 |
| D/C | 2.02 / 2.02 | 2.12 / 1.12 | 139.79 / 138.99 |

Absolute differences in seconds. All manual paths were within 2 s of predictions. All three manual matches passed at ±1 and ±1.5 s per pick. Only C/B passed at ±0.5 s. B at HKT and D at WVT used manual HHZ readings. The rest used BHZ. All independent checks used IU.00.BHZ. A manual station reading does not prove the analyst used that exact stream.

## Independent waveform check

**D/C is the strongest near miss.** Relative to CCM, D's trigger offsets were −52.40, 22.25, 25.875 and −32.85 s. C's were −56.10, 19.70, 23.775 and −172.60 s. With WVT the joint spread remained 3.70 s. MAJO separated the histories by 139.75 s with the expected sign. Both manual and trigger comparisons pass at ±1 s and fail initial overlap at ±0.5 s.

Three triggers were too late relative to manual picks, D at TUC (+1.55 s) and WCI (+1.59 s), C at CCM (+1.21 s). The [second protocol](second-protocol.md) added the one-second cross-check to make independent corroboration explicit. The first protocol had no manual picks to compare. This additional test is what excludes D/C before clock review. The trigger measures sustained energy and can lag first motion. No retuning or alternative detector was tried.

A/B failed because B's ANMO, SSPA, WCI and WVT triggers were 4.52–5.52 s after prediction. A's ANMO and WCI also lagged manual picks by over 3 s. C/B failed because neither HKT trace triggered and B again had late flags. Across 23 unique records (15 new), no sample gap or clipping screen failed. No pair qualified for miniSEED clock review. Absolute timing and phase identification remain unverified. Thirteen other screened pairs had no full follow-up.

## Reproduce and credit

Run from the repository root in Bash with Python 3.14.8 and the standard library. The script prints the original selection first for exclusions, then the reviewed selection, ISC arrival IDs, channels, offsets, residuals, noise profiles and tests in order of increasing uncertainty. Each test row gives triple overlap, overlap including WVT and MAJO separation. Missing comparisons print None.

```sh
python -m unittest
python reviewed.py
sha256sum .twins/{ak*,events,isc-*,model,stations,us*} | sha256sum
```

With both passes cached (~5 MiB) the combined hash was `9228c24a4c26b59f37f7a5a9d1cb64d43d83c1ff34681da7397550a5e0b3e7f9`. Run `python verify.py` first on an empty cache to include all first-pass records. Live archives may change. Downloads are ignored by Git.

In addition to the [first-pass sources and conditions](findings.md), credit NEIC for the picks and International Seismological Centre (2026), [On-line Bulletin](https://doi.org/10.31905/D808B830), retrieved 23 December 2026 via the [arrivals service](https://www.isc.ac.uk/iscbulletin/search/webservices/arrivals/). [ISF specification](https://www.isc.ac.uk/standards/isf/) field 119 distinguishes manual from automatic readings. Follow [ISC citation requirements](https://www.isc.ac.uk/iscbulletin/citing.php) for all uses, including [Bondár and Storchak (2011)](https://doi.org/10.1111/j.1365-246X.2011.05107.x) for location procedures.
