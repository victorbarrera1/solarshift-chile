# SolarShift Chile

**SolarShift Chile** is a small, reproducible simulator for scheduling one flexible electrical load against synthetic rooftop PV. It uses 45 local calendar days of hourly historical shortwave radiation for Santiago, Antofagasta, and Puerto Montt. The bundled weather snapshot is ERA5 served by Open-Meteo; timestamps are stored as UTC Unix seconds and converted with `America/Santiago` for local scheduling, including the 2026 spring DST gap.

The PV plant, household base load, and appliance are synthetic assumptions. The application is an educational scenario tool: it does not estimate real bills, savings, grid impacts, or operational forecasts.

## Quickstart (ES)

Requirements: Python 3.10 or newer. Runtime and tests use only the Python standard library.

```sh
python -m unittest discover -s tests -v
python -m solarshift.server 3000
```

Open `http://localhost:3000`. The local server binds only to loopback and serves only the static dashboard and documented API. The controls change city, synthetic PV size, base load, appliance kW, duration, and allowed local start window. The appliance runs as one continuous, non-interruptible block.

CLI:

```sh
python -m solarshift.cli --city Santiago --pv-kw 5 --base-kw 0.35 --load-kw 2 --duration-h 2
```

`solarshift` can also be installed locally with `python -m pip install -e .` and run with the same flags.

## Strategies

- **Horario fijo / fixed:** starts at the configured fixed hour (18:00 by default), clamped to the legal window.
- **Persistencia / persistence:** for each evaluated day, treats the prior local day's observed PV profile as the forecast at each wall-clock hour and chooses the allowed continuous block with greatest modeled PV overlap. This is a deliberately simple hindsight benchmark, not a deployable forecast.
- **Conocimiento perfecto / perfect:** chooses using the target day's actual reanalysis-derived synthetic PV profile. This is an idealized upper bound, not achievable information.

The first local date is omitted from each scorecard because persistence has no prior day. All methods are evaluated on the same remaining 44 days. “Autoconsumo” means PV energy used by the modeled load; “importación” and “exportación” are hourly positive net load and surplus. These are kWh totals, not monetary values. The PV conversion is `capacity_kW × min(GHI/1000, 1) × 0.82`, one-hour intervals. The 0.82 is a synthetic performance ratio.

## HTTP API

- `GET /api/cities` returns supported city names.
- `GET /api/simulate?city=Santiago&pv_kw=5&base_kw=0.35&load_kw=2&duration_h=2&window_start=9&window_end=22&fixed_start=18` returns scenario metadata and strategy totals with hourly points.

All powers are kW and all interval energies are kWh. Invalid or unsupported inputs return HTTP 400 with an `error` field.

## Data, licences, and attribution

- **Original code:** MIT, see [LICENSE](LICENSE).
- **Bundled weather data:** separate from the code licence. These files contain hourly `shortwave_radiation` from Open-Meteo Historical Weather API, model ERA5. Open-Meteo describes its weather data as CC BY 4.0 and requests appropriate attribution; see [DATA-LICENSE.md](DATA-LICENSE.md). API terms and service access are separate from the dataset licence.
- Open-Meteo's current free/open-access tier is for **non-commercial** use, has rate limits and no uptime guarantee. This repository does not use a paid endpoint, key, or commercial plan. Do not use the free API for a commercial deployment; check current terms and obtain an appropriate commercial licence before doing so.
- Reproducibility note: bundled snapshot retrieval timestamp, city coordinates, requested dates, timezone, and model are recorded in each `data/*.json`. The API can be unavailable or revised; the bundle keeps this demo deterministic.

Attribution: “Weather data by [Open-Meteo](https://open-meteo.com/), based on ERA5 reanalysis from ECMWF, CC BY 4.0. Data transformed into synthetic PV output for this demo.”

## Data window

Local dates: 2026-09-01 through 2026-10-15 (45 days per city). The UTC request includes boundary hours so the selected local calendar dates are complete. Santiago DST advances clocks on 2026-09-06; the local day has 23 hours. The simulation retains the UTC sequence and timezone-aware local timestamps rather than fabricating a missing hour.

## Evidence and limitations

The included default Santiago scenario is deterministic on the bundled snapshot. In this model, persistence schedules the synthetic appliance closer to PV hours than the fixed 18:00 schedule. The perfect-knowledge row is an upper bound under the objective and constraints. Results depend on the chosen synthetic load and PV assumptions. They do not show actual customer savings or system performance.

See `artifacts/demo.png` for the static default comparison graphic. A separate private LinkedIn draft is delivered outside the project archive.

## Quickstart (EN)

SolarShift Chile is a reproducible simulator for one flexible electrical load and synthetic rooftop PV, driven by 45 local calendar days of hourly Open-Meteo ERA5 shortwave radiation in three Chilean cities. The weather is historical; PV and loads are explicitly synthetic. It does not estimate bills or real savings.

Install Python 3.10+ (no runtime dependencies), run `python -m unittest discover -s tests -v`, then `python -m solarshift.server 3000` and open `http://localhost:3000`. The CLI is `python -m solarshift.cli --city Santiago --pv-kw 5 --base-kw 0.35 --load-kw 2 --duration-h 2`. See the Spanish sections above for the strategy definitions, API, licensing, and limitations. Open-Meteo's no-cost API use is non-commercial only; no paid key or endpoint is used here.
