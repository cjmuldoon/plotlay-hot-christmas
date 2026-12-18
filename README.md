# Will it be a hot Christmas?

The highest temperature on Christmas Day in each Australian capital for every year since 1910, made in
[Plotlay](https://www.getplotlay.com/showcase/hot-christmas/) from the Bureau of Meteorology's ACORN-SAT record.

- **Darwin** reached 30 °C on 100 of 116 Christmas Days (86%). **Hobart** managed it 5 times in 108.
- **Perth** has changed most: 13 of its 30 Christmas Days from 1950 to 1979 reached 30 °C (43%), and 25 of the last
  30 (83%). It also has the most 35 °C Christmases (21%), and the hottest: 43.1 °C in 2021.
- Sydney went the other way: 7 of 30 then, 3 of 30 now.

Open the [example in Plotlay](https://app.plotlay.io/?example=hot-christmas) (no account needed).

![Perth's Christmas Day maximum since 1910](visuals/perth_16x9.jpg)

## What is here

| Path | What |
|---|---|
| `data/christmas_max.csv` | Every capital and year: the Christmas Day maximum (°C) |
| `data/capitals.csv` | One row a city: its ACORN-SAT station, years of record, the share of Christmas Days of 30 °C and 35 °C or more, hottest and coldest, and 1950 to 1979 against 1996 to 2025 |
| `data/christmas_by_year.csv` | One row a year, one column a city |
| `data/years_<city>.csv` | One city's years, with the middle 80% of 1950 to 1979 as a band |
| `data/forecast.json`, `forecast.csv` | Each ensemble's Christmas Day maximum for each capital, as issued at the time in the file: the median and the 10th to 90th percentile of its runs |
| `data/numbers.json` | The headline numbers |
| `python/hot_christmas.ipynb` | Works out the shares, the eras, hottest and coldest again from `christmas_max.csv` |
| `scripts/analyse.py` | Reads the ACORN-SAT daily maximum series for the eight stations and writes the tables |
| `scripts/forecast.py` | Reads the ECMWF and GFS ensembles from Open-Meteo and works out each one's median and middle 80% |
| `visuals/` | Charts and the map from the app |

## Method

**The record.** ACORN-SAT v2.7 is the Bureau's homogenised daily temperature record: each station's series is
adjusted for site moves and instrument changes so that it reads as if taken at the present site. Each capital uses
its ACORN-SAT station: Sydney (Observatory Hill), Melbourne (Olympic Park), Brisbane Aero (from 1949), Perth Airport,
Adelaide (West Terrace), Hobart (Ellerslie Road, from 1918), Darwin Airport and Canberra Airport (from 1913). A year with
no value for 25 December is left out of that city's count.

**The eras.** 1950 to 1979 against the latest 30 years, 1996 to 2025. Both are 30 Christmas Days, so the counts compare
directly. Thirty days is a small sample: a difference of two or three days in a city is within ordinary year to year
variation.

**The forecast.** The two global ensembles' Christmas Day maximum at each city's station, from Open-Meteo's ensemble
API: ECMWF ENS (51 runs) and NOAA's GFS ensemble, GEFS (31 runs). Each model is run dozens of times from slightly
different starting conditions. For each run we take its highest hourly temperature on 25 December, local time, then
the median across the runs and the 10th to 90th percentile: the range where 80% of the runs land. The file in `data/`
was fetched on 18 December 2026 at 4:10 pm AEDT, 7 days before Christmas; the file also records each model's latest
run at that time from Open-Meteo's metadata (`latest_runs_utc`). A single run this far out is one of many possible outcomes, so
the spread says more than any one run. The figures are the models' own, not our forecast, and the two models are not
averaged. Forecasts change; check the Bureau of Meteorology on the day.

## Sources and licences

- Bureau of Meteorology, ACORN-SAT v2.7 daily maximum temperature, CC BY 4.0.
- Forecast: Open-Meteo (open-meteo.com) ensemble API, CC BY 4.0, from the ECMWF IFS ensemble (CC BY 4.0) and NOAA GEFS (public domain).
- The data here is released under CC BY 4.0, crediting the Bureau of Meteorology and Open-Meteo. The code is MIT.

Made in [Plotlay](https://www.getplotlay.com/showcase/hot-christmas/).
