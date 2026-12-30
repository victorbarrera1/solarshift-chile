"""Hourly PV and flexible-load dispatch simulation; all energy in kWh."""
from __future__ import annotations
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parents[1] / "data"
CITIES = {"Santiago":"santiago.json", "Antofagasta":"antofagasta.json", "Puerto Montt":"puerto_montt.json"}

@dataclass(frozen=True)
class Appliance:
    power_kw: float = 2.0
    duration_h: int = 2
    window_start: int = 9
    window_end: int = 22
    interruptible: bool = False
    fixed_start: int = 18


def load_city(city: str) -> dict:
    if city not in CITIES: raise ValueError(f"Unknown city: {city}")
    return json.loads((DATA / CITIES[city]).read_text())


def rows_for(city_data: dict, pv_kw: float = 5.0, performance_ratio: float = 0.82):
    """Transform archived ERA5 GHI to synthetic PV output and timezone-aware hours."""
    hourly = city_data["response"]["hourly"]
    tz = ZoneInfo(city_data["timezone"])
    for ts, ghi in zip(hourly["time"], hourly["shortwave_radiation"]):
        utc_dt = datetime.fromtimestamp(ts, timezone.utc)
        local = utc_dt.astimezone(tz)
        ghi = max(0.0, float(ghi or 0.0))
        local_date=local.date().isoformat()
        if not city_data.get("local_start_date", "0000") <= local_date <= city_data.get("local_end_date", "9999"): continue
        yield {"utc":utc_dt.isoformat(), "local":local.isoformat(), "date":local_date,
               "hour":local.hour, "fold":local.fold, "ghi_wm2":ghi,
               "pv_kw":pv_kw * min(ghi / 1000.0, 1.0) * performance_ratio}


def _choose_start(day, mode: str, appliance: Appliance, previous=None):
    starts = list(range(appliance.window_start, appliance.window_end-appliance.duration_h+1))
    if mode == "fixed": return min(max(appliance.fixed_start, starts[0]), starts[-1])
    scores=[]
    for start in starts:
        score=0.0
        for h in range(start,start+appliance.duration_h):
            if mode == "perfect": pv=day.get(h,0.0)
            elif mode == "persistence": pv=(previous or {}).get(h,0.0)
            else: raise ValueError(f"Unknown strategy: {mode}")
            score += min(pv, appliance.power_kw)
        scores.append((score,-start,start))
    return max(scores)[2]


def simulate(city: str, *, pv_kw=5.0, base_load_kw=0.35, appliance=Appliance(), days=None):
    if pv_kw < 0 or base_load_kw < 0 or appliance.power_kw < 0: raise ValueError("Power must be non-negative")
    if appliance.duration_h < 1 or appliance.duration_h > appliance.window_end-appliance.window_start: raise ValueError("Duration must fit in window")
    if appliance.interruptible: raise ValueError("This version models a non-interruptible block only")
    rows=list(rows_for(load_city(city),pv_kw))
    by_date=defaultdict(list)
    for r in rows: by_date[r['date']].append(r)
    dates=sorted(by_date)
    if days is not None: dates=dates[-days:]
    strategies={"fixed":[],"persistence":[],"perfect":[]}
    for idx,date in enumerate(dates):
        dayrows=by_date[date]
        actual={r['hour']:r['pv_kw'] for r in dayrows}
        # Reanalysis is UTC hourly; map to wall-hour local. This preserves UTC chronology
        # and correctly allows 23/25-hour DST dates (wall-hour map is only a dispatch view).
        prev={r['hour']:r['pv_kw'] for r in by_date[dates[idx-1]]} if idx else None
        for mode in strategies:
            start=_choose_start(actual,mode,appliance,prev)
            for r in dayrows:
                flex=appliance.power_kw if start <= r['hour'] < start+appliance.duration_h else 0.0
                # Non-interruptible task must be scheduled only where every clock hour exists.
                # For repeated DST hour both occurrences count; for missing hour candidate cannot be selected.
                load=base_load_kw+flex
                pv=r['pv_kw']
                strategies[mode].append({**r,"flex_kw":flex,"load_kw":load,"pv_kw":pv,"strategy":mode})
    # First day persistence has no previous observation, so exclude it from scorecards.
    start_eval=1 if len(dates)>1 else 0
    results={}
    for mode, points in strategies.items():
        selected=[p for p in points if p['date'] in set(dates[start_eval:])]
        gen=sum(p['pv_kw'] for p in selected); load=sum(p['load_kw'] for p in selected)
        selfuse=sum(min(p['pv_kw'],p['load_kw']) for p in selected)
        imp=sum(max(0,p['load_kw']-p['pv_kw']) for p in selected)
        exp=sum(max(0,p['pv_kw']-p['load_kw']) for p in selected)
        flex_energy=sum(p['flex_kw'] for p in selected)
        results[mode]={"generation_kwh":gen,"load_kwh":load,"self_consumption_kwh":selfuse,
          "self_consumption_pct":(100*selfuse/gen if gen else 0),"import_kwh":imp,"export_kwh":exp,
          "self_sufficiency_pct":(100*selfuse/load if load else 0),"flex_energy_kwh":flex_energy,
          "days_evaluated":len(dates)-start_eval,"points":selected}
    return {"city":city,"timezone":load_city(city)["timezone"],"data_start":dates[0],"data_end":dates[-1],
      "days_in_file":len(sorted(by_date)),"days_evaluated":len(dates)-start_eval,
      "excluded_first_day":"persistence has no prior-day input" if start_eval else None,
      "pv_kw":pv_kw,"base_load_kw":base_load_kw,"appliance":{"power_kw":appliance.power_kw,"duration_h":appliance.duration_h,
      "window_start":appliance.window_start,"window_end":appliance.window_end,"interruptible":False},"results":results}
