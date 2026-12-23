# Earthquake Twins · 23 December 2026

**Revise. Zero of three tested pairs validated.** The geometry looks promising. The limiting step was obtaining ten credible P arrivals per pair. A future pass should first establish coverage of reviewed phase picks and station timing records, keeping extra arrival values hidden until selection. Stop here under the [protocol](protocol.md). The other 44 model candidates remain untested.

## Prior art gate

Searches for classroom location ambiguity, two epicentres, paired real earthquakes and choosing a fourth station found substantial overlap. [EQLocate](https://www.iris.edu/hq/inclass/software-web-app/eqlocate_app) already offers real records, station choice, picking and iterative location. [FindingEpicenter](https://muirscience.weebly.com/uploads/2/9/2/5/2925372/findingepicenter.pdf) uses two earthquakes and a fourth station for accuracy with S–P lags. Neither description showed the same relative P evidence deliberately matched across distant real events with a weak and a decisive choice replayed on both. That narrower contribution warranted the search. Novelty and learning benefit remain open.

## Frozen selections

Of 4,950 event pairs, 4,736 met the distance floor. Of 88,738 common eligible triples, 949 met the tight spread limit and 771 also had both extra choices. These reduced to 47 distinct pairs. The three best by four-station spread share one event between ranks 2 and 3. No waveform data informed ranking.

| Rank | Events | km | Initial stations, reference first | Weak / strong | Model four-station spread | Model strong offset difference |
|---|---|---:|---|---|---:|---:|
|1|A B|514.5|ANMO SSPA WCI|WVT / MAJO|0.575 s|66.86 s|
|2|C D|616.6|SSPA WCI WVT|HRV / SNZO|0.601 s|54.78 s|
|3|C E|703.5|SSPA WCI WVT|HRV / SNZO|0.752 s|62.64 s|

ComCat coordinates are latitude, longitude in degrees and depth in km. Offset vectors in seconds follow the station order above, omitting the zero reference. Dashes indicate unavailable offsets. Provisional values are measured trigger times relative to the reference, **not verified first arrivals**.

| Event and USGS ID | Catalogue coordinates | Predicted offsets | Provisional offsets |
|---|---|---|---|
|A us6000b56k|54.7905, −161.2041, 35.15|93.63, 72.15, 76.79, 18.07|—, 70.17, 73.80, 15.07|
|B us7000clnv|52.7551, −168.2401, 23|93.55, 72.65, 76.79, −48.78|—, —, —, —|
|C us60004yps|−34.2364, −72.3102, 25|−8.33, −18.89, 9.69, 41.41|−4.32, −19.90, 11.72, —|
|D us7000eijt|−28.7361, −71.4818, 22|−7.73, −18.59, 9.88, 96.19|—, —, —, —|
|E us7000bfjr|−27.9686, −71.3062, 21|−7.58, −18.46, 9.87, 104.05|−7.57, −19.47, 12.88, —|

## Why they failed

- **Closest observational miss C/E.** Provisional initial spread was about 3.68 s, within 4 s. HRV differed by 1.15 s between histories versus 0.18 s predicted. Both HRV offsets were within 8 s of prediction, but adding HRV raised joint spread to about 4.40 s. At ±0.5 s per pick neither set overlaps, at ±1 s only the triple does, at ±1.5 s both do. Neither SNZO trace triggered, so no decisive comparison at any setting. C's WCI energy rose several seconds before triggering and E's HRV had an earlier isolated burst. Phase identity is uncertain even for the provisional overlap.
- **A/B.** A lacked SSPA data. B's ANMO, SSPA, WCI and WVT flags were 4.52–5.52 s late, excluding the reference and both extra comparisons. B's MAJO alone cannot establish an offset.
- **C/D.** D had only WVT in range. SSPA, WCI, HRV and SNZO did not trigger. Both extra comparisons were unavailable.

Of 25 distinct windows, one was empty, six lacked triggers and four exceeded the residual limit. None of the 24 populated traces failed the sample-spacing, coverage or repeated-extrema checks. Channel epochs covered the windows. GeoCSV spacing cannot establish absolute clock quality. No independent clock or analyst confirmation was obtained. A missed trigger does not establish an absent P wave. Prediction-centred windows and threshold latency can bias the flags.

## Reproduce locally

Run from the repository root in Bash with standard Python (tested 3.14.8).

```sh
python -m unittest
python search.py
python verify.py
sha256sum .twins/{events,model,stations} .twins/us60004yps-* .twins/us6000b56k-{ANMO,MAJO,SSPA,WCI,WVT} .twins/us7000bfjr-* .twins/us7000clnv-{ANMO,MAJO,SSPA,WCI,WVT} .twins/us7000eijt-* | sha256sum
```

The scripts cache responses in ignored `.twins/` (~1.7 MiB). The first pass retried one empty SSPA request. The combined checksum here was `b8713b5ca60867f4426b3cfa6ddf42c3522d2383b329d3829101d682fabab942`. Live catalogue or metadata revisions can change results. Compare selections before fetching traces on a fresh run. The screen prints counts in the order events, distant pairs, triples, tight triples, viable triples, viable pairs.

The retired IRIS travel-time endpoint and blocked USGS table led to local spherical ray integration using [ObsPy 1.4.2 iasp91 nodes](https://raw.githubusercontent.com/obspy/obspy/1.4.2/obspy/taup/data/iasp91.tvel) (Kennett & Engdahl, 1991). Power-law layers, integer ray parameters 260–510 s/radian and linear interpolation approximate mantle P. The constant-speed test checks geometry only. No independent travel-time calibration. The trigger uses the first 20 s for noise and timestamps the centre of the first qualifying one-second bin. The ±1 s assumption remains uncalibrated.

Data from [USGS ComCat](https://earthquake.usgs.gov/fdsnws/event/1/) and the [IU Global Seismograph Network, IRIS/USGS](https://doi.org/10.7914/SN/IU) via the NSF NGF archive operated by EarthScope Consortium (NSF award 2435260). [GSN access is open](https://www.earthscope.org/gsn/). Follow [archive attribution guidance](https://www.earthscope.org/how-to-cite/) and retain network credit. No raw data or third-party model files included in Git.
