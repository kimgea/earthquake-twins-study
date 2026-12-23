"""Replay the six finalist decisions offline, or rebuild the inputs from services."""
import argparse
import csv
import hashlib
from itertools import groupby
from pathlib import Path
from urllib.error import HTTPError

from reviewed import arrivals
from search import cache, load_events, screen
from verify import inspect, trace

DATA = Path('data')
ROLES = ['reference', 'initial', 'initial', 'weak', 'strong']


def build():
    """Re-run selection before opening any waveform windows."""
    events = load_events()
    first = screen(events)[1]
    picks, ids = arrivals(events)
    second = screen(events, picks, {p[2:4] for p in first})[1]
    inputs = {'model', 'events', 'stations', 'isc-2019', 'isc-2020', 'isc-2021'}
    rows = []
    for stage, pairs in enumerate((first, second), 1):
        for rank, (_, _, a, b, sites, km) in enumerate(pairs, 1):
            for key in (a, b):
                origin, pos, stations, _ = events[key]
                for role, site in zip(ROLES, sites):
                    model, meta = stations[site]
                    try:
                        flag = inspect(trace(key, site, events[key]))
                    except HTTPError as exc:
                        if exc.code != 404:
                            raise
                        flag = 'no data'
                    inputs.add(key + '-' + site)
                    isc, arrival, channel = ids[key, site] if stage == 2 else ('', '', '')
                    rows.append(dict(
                        case=f'{stage}.{rank}', km=round(km, 3), event=key,
                        utc=origin.isoformat()+'Z', lat=pos[0], lon=pos[1],
                        role=role, site=site, site_lat=meta[4], site_lon=meta[5],
                        model_s=f'{model:.6f}', isc_origin=isc, isc_arrival=arrival,
                        pick_channel=channel,
                        pick_residual_s=f'{picks[key,site]-model:.6f}' if stage == 2 else '',
                        trigger_residual_s=f'{flag:.6f}' if isinstance(flag, float) else '',
                        status='trigger' if isinstance(flag, float) else flag))
    output = cache / 'replay'
    output.mkdir(exist_ok=True)
    with (output/'finalists.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    with (output/'inputs.sha256').open('w', newline='') as f:
        for name in sorted(inputs):
            path = cache/name
            if path.exists():
                print(hashlib.sha256(path.read_bytes()).hexdigest(), ' '+path.as_posix(), file=f)
    return output


def assess(rows, kind, e=1):
    """Return initial spread, four-site spread, signed decisive offset and pass."""
    times = []
    for row in rows:
        residual = row[kind+'_residual_s']
        times.append(float(row['model_s']) + float(residual)
                     if residual and abs(float(residual)) <= 4 else None)
    delta = [a-b if None not in (a,b) else None for a,b in zip(times[:5], times[5:])]
    spreads = [None if None in delta[:n] else max(delta[:n])-min(delta[:n]) for n in (3,4)]
    strong = None if None in (delta[0], delta[4]) else delta[4]-delta[0]
    model = [float(r['model_s']) for r in rows]
    expected = (model[4]-model[0]) - (model[9]-model[5])
    # Per-path residuals within 4 s imply offset errors within 8 s.
    passed = (None not in times and spreads[1] <= 4*e and
              abs(strong) > 4*e and strong*expected > 0)
    return *spreads, strong, passed


def replay(path):
    results = []
    with path.open(newline='') as f:
        for case, group in groupby(csv.DictReader(f), key=lambda r: r['case']):
            rows = list(group)
            assert [r['role'] for r in rows] == ROLES*2
            assert [r['site'] for r in rows[:5]] == [r['site'] for r in rows[5:]]
            assert len({r['site'] for r in rows}) == 5
            assert len({r['event'] for r in rows}) == 2 and float(rows[0]['km']) >= 500
            manual = case.startswith('2.')
            flags = []
            for kind in (['pick', 'trigger'] if manual else ['trigger']):
                triple, four, strong, passed = assess(rows, kind)
                flags.append(passed)
                values = ['—' if x is None else f'{x:.2f}' for x in (triple, four, strong)]
                print(case, kind.ljust(7), *values, 'pass' if passed else 'incomplete or failed')
            agrees = manual and all(
                r['trigger_residual_s'] and abs(float(r['trigger_residual_s']) -
                                                float(r['pick_residual_s'])) <= 1 for r in rows)
            results.append((case, *flags, agrees) if manual else (case, *flags))
            if manual:
                print('    All ten within 1 s of manual picks:', agrees)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild', action='store_true', help='fetch missing inputs and rerun both searches')
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Run without -O so data checks remain active.')
    folder = build() if args.rebuild else DATA
    print('Case / method / initial spread / four-site spread / signed strong difference (seconds)')
    replay(folder/'finalists.csv')
    if args.rebuild:
        for name in ('inputs.sha256', 'finalists.csv'):
            if (folder/name).read_text() != (DATA/name).read_text():
                print('Changed:', name, '— inspect', folder/name)
            else:
                print('Matched:', name)
        if (folder/'finalists.csv').read_text() != (DATA/'finalists.csv').read_text():
            raise SystemExit(1)
