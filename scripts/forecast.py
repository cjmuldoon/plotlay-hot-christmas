# The Christmas Day maximum the two global ensembles forecast for each capital, as issued now, from Open-Meteo's
# ensemble API (CC BY 4.0): ECMWF ENS (IFS 0.25 degrees, 51 runs) and NOAA GEFS (0.25 degrees, 31 runs), each read at
# the cell of the city's main weather station. Each model is run dozens of times from slightly different starting
# conditions; for each run we take its highest hourly temperature on 25 December (local time), then the median and
# the 10th and 90th percentiles across the runs: the middle 80% is where 80% of the runs land. No forecast of our own
# and no blend of the two models: each model's spread as it was issued, with the time it was fetched and the models'
# latest run times from Open-Meteo's metadata.
# Each median is placed against the city's Christmas Days from numbers.json (py/analyse.py): hotter than how many.
#   python3 py/forecast.py <build dir>   -> raw/forecast/<UTC stamp>-ens.json (the answers kept), forecast.json
import sys, json, os, csv, datetime, urllib.request, urllib.parse
B = sys.argv[1]
N = json.load(open(f'{B}/numbers.json'))
CITIES = {c['city']: c for c in N['capitals']}
# the same sites as the history (ACORN-SAT, py/analyse.py)
NAMES = ['Sydney', 'Melbourne', 'Brisbane', 'Perth', 'Adelaide', 'Hobart', 'Darwin', 'Canberra']
# Open-Meteo's model name, our label, and the name of its metadata (for the run time)
MODELS = {'ecmwf_ifs025': ('ECMWF ensemble', 'ecmwf_ifs025_ensemble'), 'gfs025': ('GFS ensemble', 'ncep_gefs025')}
DAY = os.environ.get('DAY', '2026-12-25')
UA = {'User-Agent': 'plotlay-showcase-fetch/1.0'}
get = lambda url: urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()

def pct(xs, p):
    # linear between closest ranks (numpy's default), xs sorted
    k = (len(xs) - 1) * p / 100; f = int(k); c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)

def run_time(meta):
    try:
        j = json.loads(get(f'https://ensemble-api.open-meteo.com/data/{meta}/static/meta.json'))
        return datetime.datetime.fromtimestamp(j['last_run_initialisation_time'], datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
    except Exception:
        return None

hist = {}
for r in csv.DictReader(open(f'{B}/tables/christmas_max.csv')):
    if r['max_c']: hist.setdefault(r['city'], []).append(float(r['max_c']))

now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
stamp = now.strftime('%Y%m%dT%H%MZ')
os.makedirs(f'{B}/raw/forecast', exist_ok=True)
out = {'issued_utc': now.isoformat().replace('+00:00', 'Z'), 'day': DAY, 'kind': 'ensemble',
       'source': 'Open-Meteo ensemble API (CC BY 4.0)', 'models': {m: v[0] for m, v in MODELS.items()},
       'method': 'Each run\'s highest hourly temperature on the day, local time; median and 10th to 90th percentile across the runs.',
       'latest_runs_utc': {v[0]: run_time(v[1]) for v in MODELS.values()}, 'cities': []}
per = {c: {} for c in NAMES}
for m, (label, _) in MODELS.items():
    q = {'latitude': ','.join(str(CITIES[c]['lat']) for c in NAMES), 'longitude': ','.join(str(CITIES[c]['lng']) for c in NAMES),
         'hourly': 'temperature_2m', 'timezone': 'auto', 'forecast_days': 16, 'models': m}
    raw = get('https://ensemble-api.open-meteo.com/v1/ensemble?' + urllib.parse.urlencode(q))
    open(f'{B}/raw/forecast/{stamp}-ens-{m}.json', 'wb').write(raw)
    for c, d in zip(NAMES, json.loads(raw)):
        h = d['hourly']; idx = [i for i, t in enumerate(h['time']) if t.startswith(DAY)]
        runs = []
        for k in h:
            if not k.startswith('temperature_2m'): continue
            v = [h[k][i] for i in idx if h[k][i] is not None]
            if len(v) >= 20: runs.append(max(v))   # a run with the whole day only
        if not runs: continue
        runs.sort(); med = round(pct(runs, 50), 1)
        per[c][m] = {'model': label, 'runs': len(runs), 'p10': round(pct(runs, 10), 1), 'median': med, 'p90': round(pct(runs, 90), 1),
                     'lowest': runs[0], 'highest': runs[-1], 'median_hotter_than': sum(1 for y in hist[c] if y < med), 'of': len(hist[c]),
                     'grid': [d['latitude'], d['longitude']]}
for c in NAMES:
    out['cities'].append({'city': c, 'models': per[c], 'not_yet': [MODELS[m][0] for m in MODELS if m not in per[c]]})
json.dump(out, open(f'{B}/forecast.json', 'w'), indent=1)
for r in out['cities']: print(r['city'], {v['model']: (v['p10'], v['median'], v['p90'], v['runs']) for v in r['models'].values()}, 'not yet:', r['not_yet'])
print('issued', out['issued_utc'], 'latest runs', out['latest_runs_utc'])
