"""Fetch annual Reviewed ISC Bulletin extracts serially."""
import time
import urllib.request
from search import pool, cache


def bulletin(year):
    path = cache / f'isc-{year}'
    if not path.exists():
        cache.mkdir(exist_ok=True)
        url = ('https://www.isc.ac.uk/cgi-bin/web-db-run?request=STNARRIVALS&out_format=ISF2'
               '&stnsearch=STN&sta_list='+','.join(pool)+'&searchshape=GLOBAL'
               f'&start_year={year}&start_month=01&start_day=01&start_time=00:00:00'
               f'&end_year={year}&end_month=12&end_day=31&end_time=23:59:59'
               '&iscreview=on&tdef=on&phaselist=P&min_mag=6.2&req_mag_agcy=Any'
               '&req_mag_type=Any&min_dep=10&max_dep=60')
        time.sleep(2)
        with urllib.request.urlopen(url,timeout=100) as response:
            body = response.read(4500001)
        assert len(body)<=4500000 and b'ARRIVAL:ASSOCIATED' in body and b'</html>' in body, (len(body),body[-300:])
        path.write_bytes(body)
    return path.read_text(errors='replace').splitlines()


if __name__=='__main__':
    for year in range(2019,2022):
        print(year,len(bulletin(year)))
