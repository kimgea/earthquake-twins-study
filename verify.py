"""Retrieve only the frozen finalists and inspect raw onset diagnostics."""
from datetime import datetime, timedelta
from math import sqrt
from statistics import mean
from urllib.error import HTTPError

from search import base, get, screen


def trace(key, code, event):
    origin,_,stations,_ = event
    tt,c = stations[code]
    pred = origin+timedelta(seconds=tt)
    start,end = [pred+timedelta(seconds=i) for i in (-30,30)]
    url = (base+'dataselect/1/query?net=IU&sta='+code+'&loc=00&cha=BHZ&format=geocsv'
           '&starttime='+start.isoformat()+'&endtime='+end.isoformat())
    lines = get(key+'-'+code,url)
    assert datetime.fromisoformat(c[15]) <= start
    assert not c[16] or datetime.fromisoformat(c[16]) > end
    assert all(x == '# SID: IU_'+code+'_00_BHZ' for x in lines if x.startswith('# SID'))
    assert all(float(x.split()[-1]) == float(c[14]) for x in lines if x.startswith('# sample_rate'))
    return lines, pred, c


def compatible(delta,e):
    return max(delta)-min(delta)<=4*e


def inspect(record):
    if not record or not record[0]:
        return 'no data'
    lines,pred,c = record
    rate = int(float(c[14]))
    rows = [s.split(',') for s in lines if s and s[0].isdigit()]
    t = [(datetime.fromisoformat(s).replace(tzinfo=None)-pred).total_seconds() for s,_ in rows]
    x = [int(v) for _,v in rows]
    if (not t or abs(t[0]+30) > 1/rate or abs(t[-1]-30) > 1/rate
            or any(abs(b-a-1/rate) > .001 for a,b in zip(t,t[1:]))):
        return 'gap or timing'
    if any(x.count(v)>2 for v in (min(x),max(x))):
        return 'possible clipping'
    energy = [(b-a)**2 for a,b in zip(x,x[1:])]
    noise = sqrt(mean(energy[:20*rate]))
    if not noise:
        return 'flat'

    def ratio(i):
        return sqrt(mean(energy[i:i+rate]))/noise

    # One-second bins from the first sample. Timestamp the bin centre.
    profile = [ratio(j*rate) for j in range(58)]
    onset = next((j for j in range(22,38) if profile[j]>=4 and profile[j+1]>=3),None)
    print('noise peak %.1f, bins -8..+9'%max(profile[:22]),
          ' '.join('%.1f'%v for v in profile[22:40]))
    return 'no trigger' if onset is None else t[onset*rate]+.5


if __name__ == '__main__':
    events, pairs = screen()
    records = {}
    for _,_,a,b,codes,_ in pairs:
        for key in (a,b):
            for code in codes:
                if (key,code) in records:
                    continue
                try:
                    records[key,code] = trace(key,code,events[key])
                except HTTPError as exc:
                    print(key,code,exc,exc.read(200))
                    if exc.code != 404:
                        raise
                    records[key,code] = None
    residuals = {}
    for (key,code),record in records.items():
        value = inspect(record)
        residuals[key,code] = value
        print(key,code,value)
    for _,_,a,b,codes,_ in pairs:
        rows, predictions = [], []
        for key in (a,b):
            times = [events[key][2][s][0] for s in codes]
            offsets = [round(t-times[0],2) for t in times]
            predictions.append(times[-1]-times[0])
            errors = [residuals[key,s] for s in codes]
            flags = [t+r if isinstance(r,float) and abs(r)<=4 else None
                     for t,r in zip(times,errors)]
            relative = [None if t is None or flags[0] is None else round(t-flags[0],2)
                        for t in flags]
            print(key,codes,'model',offsets,'provisional',relative)
            rows.append(flags)
        delta = [None if None in (x,y) else x-y for x,y in zip(*rows)]
        direction = 1 if predictions[0]>predictions[1] else -1
        for e in (.5,1,1.5):
            strong = None if None in (delta[4],delta[0]) else direction*(delta[4]-delta[0])>4*e
            print('e',e,'triple, weak, strong',
                  *(None if None in delta[:n] else compatible(delta[:n],e) for n in (3,4)),
                  strong)
