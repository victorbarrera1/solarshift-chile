from pathlib import Path
import unittest

class AttributionTests(unittest.TestCase):
 def test_location_adjacent_weather_attribution_links(self):
  html=(Path(__file__).resolve().parents[1]/'static'/'index.html').read_text()
  self.assertIn('id="sourceCity">Santiago</span>',html)
  self.assertLess(html.index('id="sourceCity"'),html.index('id="ideal"'))
  self.assertIn('class="attribution"',html)
  self.assertIn('href="https://open-meteo.com/"',html)
  self.assertIn('Weather data by Open-Meteo.com',html)
  self.assertIn('href="https://creativecommons.org/licenses/by/4.0/"',html)
  self.assertIn("$('sourceCity').textContent=d.city",html)

if __name__=='__main__': unittest.main()
