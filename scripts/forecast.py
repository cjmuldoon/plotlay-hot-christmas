# The Christmas Day maximum each global model forecasts for each capital, as issued now, from Open-Meteo's forecast API
# (CC BY 4.0): ECMWF IFS (0.25 degrees, 15 days ahead), NOAA GFS (16 days) and the Bureau of Meteorology's ACCESS-G (10
# days), each read at the cell of the city's main weather station. A model whose range does not reach 25 December yet is
# left out and said so. No forecast of our own: each model's figure as it was issued, with the time it was fetched.
# Each forecast is placed against the city's Christmas Days from numbers.json (py/analyse.py): hotter than how many.
#   python3 py/forecast.py <build dir>   -> raw/forecast/<UTC stamp>.json (the answer kept), forecast.json
import sys, json, os, datetime, urllib.request, urllib.parse
B = sys.argv[1]
N = json.load(open(f'{B}/numbers.json'))
CITIES = {c['city']: c for c in N['capitals']}
# the same sites as the history (ACORN-SAT, py/analyse.py)
POS = {c: (CITIES[c]['lat'], CITIES[c]['lng']) for c in ['Sydney', 'Melbourne', 'Brisbane', 'Perth', 'Adelaide', 'Hobart', 'Darwin', 'Canberra']}
MODELS = {'ecmwf_ifs025': 'ECMWF IFS', 'gfs_seamless': 'NOAA GFS', 'bom_access_global': 'BoM ACCESS-G'}
DAY = os.environ.get('DAY', '2026-12-25')
names = list(POS)
q = {'latitude': ','.join(str(POS[c][0]) for c in names), 'longitude': ','.join(str(POS[c][1]) for c in names), 'daily': 'temperature_2m_max',
     'timezone': 'auto', 'forecast_days': 16, 'models': ','.join(MODELS)}
url = 'https://api.open-meteo.com/v1/forecast?' + urllib.parse.urlencode(q)
now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'plotlay-showcase-fetch/1.0'}), timeout=60).read()
os.makedirs(f'{B}/raw/forecast', exist_ok=True)
stamp = now.strftime('%Y%m%dT%H%MZ')
open(f'{B}/raw/forecast/{stamp}.json', 'wb').write(raw)
data = json.loads(raw)
hist = {}
import csv
for r in csv.DictReader(open(f'{B}/tables/christmas_max.csv')):
    if r['max_c']: hist.setdefault(r['city'], []).append(float(r['max_c']))
out = {'issued_utc': now.isoformat().replace('+00:00', 'Z'), 'day': DAY, 'source': 'Open-Meteo forecast API (CC BY 4.0)', 'models': MODELS, 'cities': []}
for c, d in zip(names, data):
    i = d['daily']['time'].index(DAY) if DAY in d['daily']['time'] else None
    fc = {}
    for m, label in MODELS.items():
        v = d['daily'].get(f'temperature_2m_max_{m}', [])
        x = v[i] if i is not None and i < len(v) else None
        if x is not None:
            h = hist[c]
            fc[m] = {'model': label, 'max_c': x, 'hotter_than': sum(1 for y in h if y < x), 'of': len(h)}
    vals = [f['max_c'] for f in fc.values()]
    out['cities'].append({'city': c, 'models': fc, 'low': min(vals) if vals else None, 'high': max(vals) if vals else None, 'not_yet': [MODELS[m] for m in MODELS if m not in fc]})
json.dump(out, open(f'{B}/forecast.json', 'w'), indent=1)
for r in out['cities']: print(r['city'], {k: (v['max_c'], v['hotter_than']) for k, v in r['models'].items()}, 'not yet:', r['not_yet'])
