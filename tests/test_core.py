import unittest
from collections import Counter
from solarshift.core import Appliance,load_city,rows_for,simulate

class SimulationTests(unittest.TestCase):
 def test_all_cities_have_at_least_30_real_archive_days(self):
  for city in ('Santiago','Antofagasta','Puerto Montt'):
   with self.subTest(city=city):
    dates={r['date'] for r in rows_for(load_city(city))}
    self.assertGreaterEqual(len(dates),30)

 def test_energy_conservation_for_every_strategy(self):
  out=simulate('Santiago')
  for mode,r in out['results'].items():
   with self.subTest(mode=mode):
    self.assertAlmostEqual(r['generation_kwh'],r['self_consumption_kwh']+r['export_kwh'],places=7)
    self.assertAlmostEqual(r['load_kwh'],r['self_consumption_kwh']+r['import_kwh'],places=7)

 def test_load_schedule_respects_window_and_duration(self):
  out=simulate('Antofagasta',appliance=Appliance(1.5,3,8,20,False,17))
  for mode,r in out['results'].items():
   byday={}
   for p in r['points']:
    if p['flex_kw']>0: byday.setdefault(p['date'],[]).append(p['hour'])
   for hours in byday.values():
    self.assertEqual(len(hours),3)
    self.assertEqual(hours, list(range(hours[0],hours[0]+3)))
    self.assertGreaterEqual(hours[0],8)
    self.assertLessEqual(hours[-1]+1,20)

 def test_interruptible_rejected_explicitly(self):
  with self.assertRaisesRegex(ValueError,'non-interruptible'):
   simulate('Santiago',appliance=Appliance(interruptible=True))

 def test_utc_and_chile_dst_spring_gap_are_preserved(self):
  rows=list(rows_for(load_city('Santiago')))
  counts=Counter(r['date'] for r in rows)
  self.assertEqual(counts['2026-09-06'],23)
  self.assertEqual(sum(counts.values()),len(rows))
  for row in rows:
   self.assertTrue(row['utc'].endswith('+00:00'))
   self.assertIn(row['local'][-6:],('-04:00','-03:00'))

 def test_persistence_scorecard_excludes_first_date(self):
  out=simulate('Puerto Montt')
  self.assertEqual(out['days_in_file'],45)
  self.assertEqual(out['days_evaluated'],44)
  self.assertEqual(out['results']['persistence']['days_evaluated'],44)

if __name__=='__main__': unittest.main()
