# Reproduction notes

## What the snapshot contains

[finalists.csv](finalists.csv) contains six cases in selection order. Each has two groups of five rows, one group per event. Read the two groups in parallel by station. Rows can recur across cases. The 60 rows represent 40 distinct waveform requests, including one empty response.

| Field | Meaning |
|---|---|
| case, km | Search number and rank, then spherical epicentre separation in km |
| event, utc, lat, lon | ComCat identifier, catalogue origin in UTC and decimal degrees |
| role, site, site_lat, site_lon | Reference, other initial stations, weak and strong choices. IU station and channel coordinates in degrees |
| model_s | Calculated P travel time from origin, in seconds |
| isc_origin, isc_arrival, pick_channel | Reviewed ISC origin and arrival identifiers and reported NEIC channel. These are populated only in pass two |
| pick_residual_s | Manual time minus catalogue origin minus our model time, in seconds |
| trigger_residual_s | Detected bin centre minus catalogue origin minus our model time, in seconds |
| status | Detector result. A trigger still needs residual and agreement checks |

To recover a travel time, add its residual to the model. Subtract the reference travel time for that event to obtain an offset. Blank fields are missing or inapplicable, never zero. Six decimals preserve arithmetic for replay. The detector uses one-second bins.

For each station subtract the second event's travel time from the first's. If each arrival has error at most *e*, each difference allows a common shift of ±2*e*. All stations can agree on one shift exactly when the largest and smallest differences are at most 4*e* apart. This joint check accounts for the shared reference. The strong choice must exceed 4*e* relative to the reference with the predicted sign. The [protocols](../docs/second-protocol.md) specify the additional filters. The snapshot tests timing only. It cannot establish waveform quality, phase identity or clock lock.

## Full replay

1. Start in a clean checkout. Run `python reproduce.py --rebuild` without Python optimisation. Existing cached responses are reused. Repeating this command resumes interrupted downloads.
2. Compare `.twins/replay/finalists.csv` with the published file. A changed result returns a nonzero exit code. The original files remain intact.
3. Compare [inputs.sha256](inputs.sha256) with `.twins/replay/inputs.sha256`. This covers 46 original response bodies, including the empty SSPA window. Dynamic timestamps in ISC responses can change hashes even if the measurements agree. Check the derived results separately.
4. For the original verbose diagnostics, run `python verify.py` and `python reviewed.py`. These include individual noise profiles, exclusions and sensitivity tests at ±0.5, ±1 and ±1.5 s. The latter script prints first-pass finalists before excluding them.
5. Run `python figures.py` to regenerate both SVGs. This downloads a checksum-pinned Natural Earth land layer once. The North Pacific map uses a cylindrical projection. Distances are calculated on a sphere.

The archive includes IDs and derived measurements. Raw waveforms, service responses and velocity nodes are retrieved directly from providers. An offline run checks the finalist arithmetic only. Repeating selection and picking requires those external sources or a previously populated cache.

## Sources and attribution

- [USGS ComCat](https://earthquake.usgs.gov/fdsnws/event/1/) provides origin times and hypocentres. [search.py](../search.py) defines the query, channel epochs and the local approximation to the iasp91 model of Kennett and Engdahl (1991) using [ObsPy 1.4.2 velocity nodes](https://raw.githubusercontent.com/obspy/obspy/1.4.2/obspy/taup/data/iasp91.tvel).
- [IU Global Seismograph Network, IRIS/USGS](https://doi.org/10.7914/SN/IU). Data accessed through the NSF NGF data archive operated by EarthScope Consortium (NSF award 2435260). See [EarthScope attribution guidance](https://www.earthscope.org/how-to-cite/). [verify.py](../verify.py) requests IU station location 00, channel BHZ, ±30 s around the model prediction in GeoCSV.
- NEIC manual arrivals via International Seismological Centre (2026), [On-line Bulletin](https://doi.org/10.31905/D808B830). See [Bondár and Storchak (2011)](https://doi.org/10.1111/j.1365-246X.2011.05107.x) and [ISC citation requirements](https://www.isc.ac.uk/iscbulletin/citing.php). [bulletin.py](../bulletin.py) specifies the annual queries. [reviewed.py](../reviewed.py) associates each reading with a unique eligible event. All historical data for this study were accessed on 23 December 2026.
- Map made with [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), public-domain 1:110m land, v5.1.2.

Retain source credit when reusing results. No rights over third-party source material are granted here.
