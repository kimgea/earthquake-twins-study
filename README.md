# Earthquake Twins

**Two earthquakes happened 1,026 km apart. Three stations recorded nearly the same pattern of arrival times. If you could ask for one more station, which would you choose?**

![North Pacific map showing two Alaska epicentres, four stations in the United States and MAJO in Japan](docs/stations.svg)

## Try the strongest case

A P wave is usually the first seismic wave to reach a station. For each earthquake, set the clock to zero when the P wave arrives at station CCM. This hides the date and origin time. A negative number means the wave arrived at that station before CCM.

| Station | July 2020 | November 2019 |
|---|---:|---:|
| CCM | 0 s | 0 s |
| TUC | −53.78 s | −55.80 s |
| WCI | +20.83 s | +20.06 s |

These are analyst readings for the [2020 earthquake](https://earthquake.usgs.gov/earthquakes/eventpage/us6000b56k) and the [2019 earthquake](https://earthquake.usgs.gov/earthquakes/eventpage/us70006cb6). The relative times agree within our working uncertainty. The full seismograms can look different.

**Would you ask for WVT or MAJO?**

<details>
<summary>Reveal both observations</summary>

![WVT differs by 1.12 seconds across the two histories. MAJO differs by 138.99 seconds.](docs/timing.svg)

**MAJO** saw the wave 33.25 seconds before CCM in 2020 and 172.24 seconds before CCM in 2019. That 138.99-second difference separates the histories easily. WVT saw the wave 25.29 and 24.17 seconds after CCM, leaving both histories plausible.

The map gives a clue. WVT lies close to two stations we already used. MAJO samples the earthquakes from the other side of the Pacific. We chose the stations using predicted travel times, then checked what each recorded.

</details>

## Why we tried this

Learning to locate an earthquake often starts with a set of seismograms. We wanted learners to decide **which observation is worth requesting next** and then replay that decision with a different earthquake. [EQLocate](https://www.iris.edu/hq/inclass/software-web-app/eqlocate_app) already lets learners pick arrivals and select stations. Our question was whether we could find real pairs that make the choice consequential in both histories.

We searched 100 earthquakes from 2019–2021 and 20 stations. We required epicentres at least 500 km apart, three shared initial stations and two alternative fourth stations. One extra observation had to preserve the ambiguity and the other had to resolve it. We aimed for three fully checked pairs.

## What happened

| Search | Candidates | Finalists checked | Fully verified |
|---|---:|---:|---:|
| [Travel-time predictions first](docs/findings.md) | 47 | 3 | 0 |
| [Reviewed arrivals required](docs/second-findings.md) | 16 | 3 | 0 |

The second search revisited the same catalogue and excluded the first three finalists. Its three new pairs shared four Alaska earthquakes. **All three matched on manual readings.** For the example above, a simple detector applied to the waveforms also reproduced the station choice. It measured a 139.75-second separation at MAJO.

### Why we stopped

We needed to trust the individual arrival times as well as the overall pattern. Before the second search, we required each of ten waveform detections per pair to agree with its manual pick within one second. In the example above, three detections came **1.21 to 1.59 seconds late**. The detector waits for sustained signal energy, which can build after the first motion. In the other two pairs, some detections were missing or too late to use.

No pair reached the separate clock-quality review. We kept the thresholds and stopped after the second search because we fell short of three fully checked pairs. The examples remain provisional. We did not test learning outcomes, establish novelty or estimate how common these pairs are.

**Project status — complete and inactive.** A useful follow-up would be to calibrate a first-motion detector on independent records, check station clocks and test on fresh pairs. The six finalists here have already influenced our understanding of the detector.

## Reproduce the results

Use Python 3.11+ from the repository root. The scripts use the standard library. Tested on Python 3.14.8.

```sh
python -m unittest
python reproduce.py
```

This works offline. It recomputes timing decisions from [60 derived observations](data/finalists.csv). Look for three passing manual comparisons, one passing waveform comparison and zero pairs with all ten readings corroborated. A dash means a comparison lacked usable observations.

To repeat both searches, fetch the source data and compare fresh results with the snapshot, run

```sh
python reproduce.py --rebuild
```

Allow several minutes. The original inputs totalled about 5 MiB. The script caches downloads in `.twins/` and writes its comparison files under `.twins/replay/`. Public catalogues and service responses can change. See [data, credits and reproducibility](data/README.md) for exact inputs, limitations and figure generation.

### Research record

- [First protocol](docs/protocol.md) and [first findings](docs/findings.md)
- [Second protocol](docs/second-protocol.md) and [second findings](docs/second-findings.md)
- [Related work and initial data access](docs/sources.md)

This was an AI-assisted feasibility study. An AI coding agent researched prior work, wrote and ran the scripts, and drafted the reports under human direction. The manual readings come from NEIC analysts via the International Seismological Centre. No independent seismologist reviewed this study.
