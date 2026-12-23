"""Second pass. Lock the selection before printing or testing extra times."""
from collections import defaultdict
from datetime import datetime
from urllib.error import HTTPError

from bulletin import bulletin
from search import distance, load_events, pool, screen
from verify import compatible, inspect, trace


def arrivals(events):
    candidates = defaultdict(list)
    origins = defaultdict(set)
    ids = {}
    total = manual = 0
    for year in range(2019,2022):
        for row in bulletin(year):
            s = row[10:15].strip()
            if s not in pool or row[29:37].strip()!='P' or row[92:93]!='T':
                continue
            total += 1
            if row[118]!='m' or row[120] in 'eq' or row[145:155].strip()!='NEIC':
                continue
            manual += 1
            channel = row[197:200]
            if channel not in ('BHZ','HHZ'):
                continue
            lat,lon = map(float,row[206:].split()[:2])
            when = datetime.fromisoformat(row[38:61].strip().replace('/','-'))
            matches = []
            for key,(origin,pos,stations,_) in events.items():
                if s not in stations:
                    continue
                pred,c = stations[s]
                tt = (when-origin).total_seconds()
                if abs(tt-pred)>30 or abs(float(row[16:22])-distance(pos,(lat,lon)))>.5:
                    continue
                if abs(lat-float(c[4]))<=.05 and abs(lon-float(c[5]))<=.05:
                    matches.append((key,tt))
            if len(matches)==1:
                key,tt = matches[0]
                candidates[key,s].append(tt)
                origins[key].add(row[133:144].strip())
                ids[key,s] = (row[133:144].strip(),row[155:166].strip(),channel)
    picks = {k:v[0] for k,v in candidates.items() if len(v)==1 and len(origins[k[0]])==1}
    print('P rows, manual NEIC, matched sites, retained, events, events with >=5',
          total,manual,len(candidates),len(picks),len(origins),
          sum(sum((k,s) in picks for s in pool)>=5 for k in events))
    return picks, ids


def compare(label, rows, direction):
    delta = [None if None in (x,y) else x-y for x,y in zip(*rows)]
    results = []
    for e in (.5,1,1.5):
        strong = None if None in (delta[4],delta[0]) else direction*(delta[4]-delta[0])>4*e
        results.append([None if None in delta[:n] else compatible(delta[:n],e) for n in (3,4)]+[strong])
    print(label,results)
    return all(results[1])


def offsets(times):
    return [round(t-times[0],3) if None not in (t,times[0]) else None for t in times]


def evaluate(events,pairs,picks,ids):
    for _,_,a,b,codes,_ in pairs:
        predicted,manual,observed = [],[],[]
        corroborated = True
        for key in (a,b):
            times = [events[key][2][s][0] for s in codes]
            predicted.append(times[-1]-times[0])
            arrivals = [picks[key,s] for s in codes]
            print(key,codes,[ids[key,s] for s in codes])
            print('model',offsets(times),'manual',offsets(arrivals))
            errors = [t-p for t,p in zip(arrivals,times)]
            manual.append([t if abs(r)<=4 else None for t,r in zip(arrivals,errors)])
            wave = []
            for s,p,r in zip(codes,times,errors):
                try:
                    flag = inspect(trace(key,s,events[key]))
                except HTTPError as exc:
                    if exc.code != 404:
                        raise
                    flag = 'no data'
                print(key,s,'manual residual',round(r,3),'trigger',flag)
                ok = isinstance(flag,float) and abs(flag)<=4
                wave.append(p+flag if ok else None)
                corroborated &= ok and abs(flag-r)<=1
            observed.append(wave)
            print('trigger offsets',offsets(wave))
        # Per-path residual <=4 implies extra offset error <=8 by triangle inequality.
        direction = 1 if predicted[0]>predicted[1] else -1
        m = compare('manual',manual,direction)
        w = compare('trigger',observed,direction)
        print('requires clock review',m and w and corroborated)


if __name__=='__main__':
    events = load_events()
    previous = screen(events)[1]
    picks,ids = arrivals(events)
    _,pairs = screen(events,picks,{p[2:4] for p in previous})
    evaluate(events,pairs,picks,ids)
