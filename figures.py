"""Draw case 2.3 from the published CSV. Only the base map needs a download."""
import csv
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

NAVY = '#122d42'
TEAL = '#00685c'
GOLD = '#ac420b'
BLUE = '#275680'
WIDTH = 1020


def label(x, y, text, size=19, color=NAVY, anchor='start', weight=400):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{text}</text>')


def circle(x, y, color, radius=7):
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{color}" '
            'stroke="white" stroke-width="2"/>')


def save(name, height, title, parts):
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
           f'viewBox="0 0 {WIDTH} {height}" font-family="Liberation Sans,Arial,sans-serif">',
           f'<title>{title}</title>', f'<rect width="1020" height="{height}" fill="#f7f9fa"/>',
           *parts, '</svg>']
    Path(f'docs/{name}.svg').write_text('\n'.join(svg)+'\n')


def map_figure(rows):
    path = Path('.twins-land.geojson')
    if not path.exists():
        url = ('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/'
               'v5.1.2/geojson/ne_110m_land.geojson')
        with urlopen(url, timeout=30) as response:
            path.write_bytes(response.read(500000))
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            '9e0729ee253ca7d7a5c4ae9395fb1902264c5377c52e224d13dd85010e2835d9'):
        raise ValueError('Unexpected Natural Earth base map')

    def project(lon, lat):
        return (lon-125)*6, (72-lat)*8+48

    title = 'Two Alaska earthquakes, five stations'
    parts = [label(24,33,title,25,weight=700),
             '<svg x="0" y="48" width="1020" height="395" viewBox="0 48 1020 395" overflow="hidden">',
             '<rect y="48" width="1020" height="395" fill="#dfedf5"/>']
    for feature in json.loads(path.read_bytes())['features']:
        ring = feature['geometry']['coordinates'][0]
        if max(lat for lon,lat in ring)<22:
            continue
        for shift in (0,360):
            coords = [project(lon+shift,lat) for lon,lat in ring]
            if max(x for x,y in coords)<0 or min(x for x,y in coords)>WIDTH:
                continue
            points = ' '.join(f'{x:.1f},{y:.1f}' for x,y in coords)
            parts.append(f'<polygon points="{points}" fill="#bdd5c6" stroke="#91b6a7"/>')
    for lon in range(150,295,30):
        x,_ = project(lon,0)
        parts.append(f'<path d="M{x} 48 V443" stroke="#829da8" stroke-opacity=".35"/>')
        parts.append(label(x,430,f'{min(lon,360-lon)}°'+('E' if lon<180 else 'W' if lon>180 else ''),
                           15,BLUE,'middle'))
    parts += [label(388,337,'NORTH PACIFIC',17,BLUE,'middle'),
              label(451,115,'ALASKA',16,TEAL,'middle')]
    for row,year,color,dx,dy in [(rows[0],'2020',GOLD,12,26),(rows[5],'2019',TEAL,-64,28)]:
        x,y = project(float(row['lon'])+360,float(row['lat']))
        parts += [circle(x,y,color,10),label(x+dx,y+dy,year,20,color,weight=700)]
    for r,(dx,dy) in zip(rows, [(-65,-11),(-22,31),(14,-12),(15,27),(14,6)]):
        x,y = project(float(r['site_lon'])%360,float(r['site_lat']))
        parts += [f'<rect x="{x-6:.1f}" y="{y-6:.1f}" width="12" height="12" fill="{NAVY}" stroke="white"/>',
                  label(round(x)+dx,round(y)+dy,r['site'],19,weight=700)]
    parts += ['</svg>',label(24,472,'Circles mark epicentres 1,026 km apart. Squares mark IU stations.',18),
              label(996,472,'Land · Natural Earth',16,BLUE,'end')]
    save('stations',490,title,parts)


def timing(rows):
    title = 'Manual P arrivals relative to CCM'
    parts = [label(24,36,title,26,weight=700),circle(610,28,GOLD),label(625,35,'2020',20),
             circle(716,28,TEAL),label(731,35,'2019',20),label(990,35,'Difference',18,BLUE,'end')]
    for second in (-180,-120,-60,0,30):
        x = 735+second*3
        color = NAVY if second==0 else '#cfdae0'
        parts += [f'<path d="M{x} 90 V380" stroke="{color}"/>',
                  label(x,78,f'{second} s',17,BLUE,'middle')]
    for i,(a,b) in enumerate(zip(rows[:5],rows[5:])):
        y = 117+58*i
        parts.append(label(24,y+6,a['site'],21,weight=700))
        def offset(r):
            return float(r['model_s'])+float(r['pick_residual_s'])
        u,v = offset(a)-offset(rows[0]),offset(b)-offset(rows[5])
        parts += [f'<path d="M{735+3*u:.2f} {y-7} L{735+3*v:.2f} {y+7}" stroke="#829da8" stroke-width="2"/>',
                  circle(735+3*u,y-7,GOLD),circle(735+3*v,y+7,TEAL),
                  label(990,y+6,f'{abs(u-v):.2f} s' if i else 'reference',20,NAVY,'end',700 if i>=3 else 400)]
    parts.append(label(24,411,'Negative times mean the wave reached that station before CCM. Each event has its own zero.',18))
    save('timing',435,title,parts)


if __name__ == '__main__':
    with open('data/finalists.csv') as f:
        rows = [r for r in csv.DictReader(f) if r['case']=='2.3']
    timing(rows)
    map_figure(rows)
