# Christmas Day maximum temperatures in each capital, 1910 to 2025, from the Bureau of Meteorology's ACORN-SAT v2.7
# daily maximum series (homogenised station records: moves and instrument changes adjusted to the present site; the
# Bureau's anonymous FTP, CC BY 4.0). -> tables/christmas_max.csv (city, year, max_c), tables/capitals.csv (one row a
# city), tables/christmas_by_year.csv, tables/years_<city>.csv (with the first 30 years' middle 80% as a band),
# numbers.json
#   python3 py/analyse.py <build dir>
# (SILO's grids, py/analyse_silo.py, were the first source: before the late 1950s they vary far less than any station
# does, filled towards the average where few daily records were digitised, so they cannot show then against now.)
import sys, json, csv, numpy as np
B = sys.argv[1]
A = f'{B}/raw/bom/acorn'
# ACORN-SAT site for each capital, its state and the site name as the Bureau gives it; lat and lng of the site
CITIES = {
    'Sydney': ('066214', 'NSW', 'Sydney (Observatory Hill)', -33.8607, 151.2050), 'Melbourne': ('086338', 'Vic.', 'Melbourne (Olympic Park)', -37.8255, 144.9816),
    'Brisbane': ('040842', 'Qld', 'Brisbane Aero', -27.3917, 153.1292), 'Perth': ('009021', 'WA', 'Perth Airport', -31.9275, 115.9764),
    'Adelaide': ('023000', 'SA', 'Adelaide (West Terrace)', -34.9257, 138.5832), 'Hobart': ('094029', 'Tas.', 'Hobart (Ellerslie Road)', -42.8897, 147.3278),
    'Darwin': ('014015', 'NT', 'Darwin Airport', -12.4239, 130.8925), 'Canberra': ('070351', 'ACT', 'Canberra Airport', -35.3088, 149.2004)}
EARLY, LATE = (1950, 1979), (1996, 2025)
rows = []
for c, (stn, *_) in CITIES.items():
    for line in open(f'{A}/tmax.{stn}.daily.csv'):
        if line[5:10] == '12-25' and line[:4].isdigit():
            v = line.split(',')[1].strip()
            rows.append((c, int(line[:4]), float(v) if v else None))
years = sorted({y for _, y, _ in rows})
with open(f'{B}/tables/christmas_max.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['city', 'year', 'max_c']); w.writerows(rows)
caps = []
for c, (stn, st, site, la, ln) in CITIES.items():
    v = [(y, m) for cc, y, m in rows if cc == c and m is not None]
    xs = np.array([m for _, m in v]); ys = np.array([y for y, _ in v])
    hot = max(v, key=lambda t: t[1]); cold = min(v, key=lambda t: t[1])
    early = xs[(ys >= EARLY[0]) & (ys <= EARLY[1])]; late = xs[(ys >= LATE[0]) & (ys <= LATE[1])]
    caps.append({'city': c, 'state': st, 'station': site, 'site': stn, 'lat': la, 'lng': ln, 'years': len(v), 'missing': [y for y in years if y not in set(ys.tolist())], 'first': int(ys.min()), 'last': int(ys.max()),
           'mean': round(float(xs.mean()), 1), 'median': round(float(np.median(xs)), 1),
           'p30': round(100 * float((xs >= 30).mean()), 1), 'p35': round(100 * float((xs >= 35).mean()), 1), 'n30': int((xs >= 30).sum()), 'n35': int((xs >= 35).sum()),
           'hottest': {'year': hot[0], 'max_c': hot[1]}, 'coldest': {'year': cold[0], 'max_c': cold[1]},
           'early': {'from': EARLY[0], 'to': EARLY[1], 'mean': round(float(early.mean()), 1), 'p30': round(100 * float((early >= 30).mean()), 1), 'n30': int((early >= 30).sum()), 'n': len(early)},
           'recent': {'from': LATE[0], 'to': LATE[1], 'mean': round(float(late.mean()), 1), 'p30': round(100 * float((late >= 30).mean()), 1), 'n30': int((late >= 30).sum()), 'n': len(late)},
           'last10': [m for y, m in v if y >= ys.max() - 9]})
by = {}
for c, y, m in rows: by.setdefault(y, {})[c] = m
names = list(CITIES)
with open(f'{B}/tables/christmas_by_year.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['year', *names]); [w.writerow([y, *[by[y].get(c) for c in names]]) for y in years]
# each city's every Christmas over the first 30 years' middle 80% (10th to 90th percentile) as a band
for c in names:
    v = [(y, by[y].get(c)) for y in years if by[y].get(c) is not None]
    e = np.array([m for y, m in v if EARLY[0] <= y <= EARLY[1]]); lo, hi = round(float(np.percentile(e, 10)), 1), round(float(np.percentile(e, 90)), 1)
    with open(f'{B}/tables/years_{c.lower()}.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['year', 'max_c', 'band_low', 'band_high']); [w.writerow([y, m, lo, hi]) for y, m in v]
    rc = next(r for r in caps if r['city'] == c); rc['earlier_band'] = [lo, hi]; rc['above_band'] = sum(1 for y, m in v if y >= LATE[0] and m > hi); rc['below_band'] = sum(1 for y, m in v if y >= LATE[0] and m < lo)
with open(f'{B}/tables/capitals.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['city', 'state', 'site', 'lat', 'lng', 'coldest', 'coldest_year', 'median', 'hottest', 'hottest_year', 'mean', 'chance_30', 'chance_35', 'earlier_mean', 'recent_mean', 'earlier_30', 'recent_30'])
    for r in caps: w.writerow([r['city'], r['state'], r['station'], r['lat'], r['lng'], r['coldest']['max_c'], r['coldest']['year'], r['median'], r['hottest']['max_c'], r['hottest']['year'], r['mean'], r['p30'], r['p35'], r['early']['mean'], r['recent']['mean'], r['early']['p30'], r['recent']['p30']])
perth = next(r for r in caps if r['city'] == 'Perth')
json.dump({'source': 'ACORN-SAT v2.7', 'years': [years[0], years[-1]], 'n_years': len(years), 'early': list(EARLY), 'late': list(LATE), 'capitals': caps, 'perth_above_band': perth['above_band']}, open(f'{B}/numbers.json', 'w'), indent=1)
for r in sorted(caps, key=lambda r: -r['p30']): print(f"{r['city']:10} n{r['years']} miss{r['missing']} 30+ {r['p30']}% ({r['n30']}) 35+ {r['p35']}% hot {r['hottest']} cold {r['coldest']} 30+ {r['early']['p30']}->{r['recent']['p30']} band {r['earlier_band']} above {r['above_band']}")
