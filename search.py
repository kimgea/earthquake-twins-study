"""Run with Python 3.11+ and an empty or previously populated .twins cache."""
import csv
import hashlib
import itertools
import math
import time
import urllib.request
from bisect import bisect_left
from datetime import datetime, timedelta
from pathlib import Path

cache = Path('.twins')
base = 'https://service.earthscope.org/fdsnws/'
dates = 'starttime=2019-01-01&endtime=2022-01-01'
pool = 'ANMO TUC COR RSSD CCM WCI WVT HKT DWPF HRV SSPA COLA ADK KIP POHA MAJO TATO GUMO KONO SNZO'.split()


def get(name, url):
    path = cache / name
    if not path.exists():
        cache.mkdir(exist_ok=True)
        time.sleep(1)
        with urllib.request.urlopen(url, timeout=20) as response:
            data = response.read(300001)
        assert len(data) <= 300000
        path.write_bytes(data)
    data = path.read_bytes()
    print(name, hashlib.sha256(data).hexdigest())
    return data.decode().splitlines()


def ray_table(model, depth):
    # Power-law velocity between nodes. q=r/v, k=d log(q)/d log(r).
    # Integrate angle and time exactly per segment, twice below source.
    nodes = [(6371-z, (6371-z)/v) for z,v in model if z < 2890]
    layers = []
    for (r,q),(s,u) in itertools.pairwise(nodes):
        if r == s:
            continue
        k = math.log(q/u)/math.log(r/s)
        if s < 6371-depth < r:
            mid = q*((6371-depth)/r)**k
            layers.append((q,mid,1/k))
            q = mid
        layers.append((q,u,(2 if s < 6371-depth else 1)/k))
    points = []
    for p in range(260, 511):
        angle = travel = 0
        for q,u,w in layers:
            if p >= q:
                break
            b = max(u,p)
            angle += w*(math.acos(p/q)-math.acos(p/b))
            travel += w*(math.sqrt(q*q-p*p)-math.sqrt(b*b-p*p))
            if u <= p:
                points.append((math.degrees(angle),travel))
                break
    return sorted(points)


def distance(a,b):
    x,y = map(math.radians,a)
    z,t = map(math.radians,b)
    h = math.sin((x-z)/2)**2+math.cos(x)*math.cos(z)*math.sin((y-t)/2)**2
    return math.degrees(2*math.asin(math.sqrt(min(1,h))))


def load_events():
    model = [tuple(map(float,line.split()[:2])) for line in get('model',
        'https://raw.githubusercontent.com/obspy/obspy/1.4.2/obspy/taup/data/iasp91.tvel')[2:]]
    catalog = get('events','https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&'+dates+
                  '&minmagnitude=6&mindepth=20&maxdepth=45&limit=100&orderby=magnitude&eventtype=earthquake')
    channels = [line.split('|') for line in get('stations',base+'station/1/query?net=IU&loc=00&cha=BHZ&level=channel&format=text&'+dates)[1:]]
    tables, events = {}, {}
    for row in csv.DictReader(catalog):
        depth = round(float(row['depth']))
        if depth not in tables:
            tables[depth] = ray_table(model,depth)
        table = tables[depth]
        origin = datetime.fromisoformat(row['time']).replace(tzinfo=None)
        position = float(row['latitude']),float(row['longitude'])
        stations = {}
        for code in pool:
            hits = [c for c in channels if c[1]==code and datetime.fromisoformat(c[15])<=origin
                    and (not c[16] or origin<datetime.fromisoformat(c[16]))]
            if len(hits)!=1:
                continue
            c = hits[0]
            angle = distance(position,map(float,c[4:6]))
            if 32<=angle<=88:
                i = bisect_left(table,(angle,))
                assert 0<i<len(table)
                (x,y),(z,t) = table[i-1:i+1]
                stations[code] = (y+(angle-x)*(t-y)/(z-x),c)
        events[row['id']] = origin,position,stations,row['depth']
    return events


def screen(events=None, picks=None, excluded=()):
    if events is None:
        events = load_events()
    ranked = []
    far = triples = tight = viable = 0
    for a,b in itertools.combinations(sorted(events),2):
        _,x,A,_ = events[a]
        _,y,B,_ = events[b]
        km = math.radians(distance(x,y))*6371
        if km<500 or (a,b) in excluded:
            continue
        far += 1
        d = {s:A[s][0]-B[s][0] for s in sorted(A.keys() & B.keys()) if A[s][1][4:6]==B[s][1][4:6]}
        if picks is not None:
            d = {s:v for s,v in d.items() if (a,s) in picks and (b,s) in picks}
        best = []
        for group in itertools.combinations(d,3):
            triples += 1
            lo,hi = min(map(d.get,group)),max(map(d.get,group))
            if hi-lo>4:
                continue
            tight += 1
            if len(d)<5:
                continue
            width,weak = min((max(hi,v)-min(lo,v),s) for s,v in d.items() if s not in group)
            gap,strong = min((-abs(v-d[group[0]]),s) for s,v in d.items() if s not in group+(weak,))
            if width<=4 and gap < -16:
                if picks is not None:
                    if any(abs(picks[k,s]-events[k][2][s][0])>4 for k in (a,b) for s in group):
                        continue
                    delta = [picks[a,s]-picks[b,s] for s in group]
                    if max(delta)-min(delta)>4:
                        continue
                viable += 1
                best.append((width,gap,a,b,group+(weak,strong),km))
        if best:
            ranked.append(min(best))
    print(len(events),far,triples,tight,viable,len(ranked))
    for item in sorted(ranked)[:3]:
        print(item)
        for key in item[2:4]:
            origin,pos,stations,depth = events[key]
            print(key,origin,pos,depth,[(s,round(stations[s][0],3)) for s in item[4]])
    return events,sorted(ranked)[:3]


if __name__ == '__main__':
    screen()
