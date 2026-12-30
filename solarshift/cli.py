import argparse,json
from .core import Appliance,simulate
p=argparse.ArgumentParser(description='SolarShift Chile hourly PV/flexible-load simulation')
p.add_argument('--city',choices=['Santiago','Antofagasta','Puerto Montt'],default='Santiago')
p.add_argument('--pv-kw',type=float,default=5); p.add_argument('--base-kw',type=float,default=.35)
p.add_argument('--load-kw',type=float,default=2); p.add_argument('--duration-h',type=int,default=2)
p.add_argument('--window-start',type=int,default=9); p.add_argument('--window-end',type=int,default=22); p.add_argument('--fixed-start',type=int,default=18)
p.add_argument('--days',type=int)
def main():
 a=p.parse_args(); out=simulate(a.city,pv_kw=a.pv_kw,base_load_kw=a.base_kw,appliance=Appliance(a.load_kw,a.duration_h,a.window_start,a.window_end,False,a.fixed_start),days=a.days)
 for mode,r in out['results'].items(): print(f"{mode:12s} autoconsumo={r['self_consumption_kwh']:.1f} kWh | importación={r['import_kwh']:.1f} | exportación={r['export_kwh']:.1f} | % autoconsumo={r['self_consumption_pct']:.1f}")
if __name__=='__main__': main()
