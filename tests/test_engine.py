import unittest
from datetime import date
from engine import analyze, calendar_event
class Tests(unittest.TestCase):
 def test_deadline(self):
  r=analyze('創新競賽活動報名。報名截止：115年12月04日 23:59 前。決賽日期：115年12月30日。',date(2026,12,2)); self.assertEqual(r['category'],'活動'); self.assertEqual(r['priority'],'近期'); self.assertEqual([d['kind'] for d in r['dates']],['截止候選','一般日期'])
 def test_no_year(self): self.assertEqual(analyze('報名截止12/4')['dates'],[])
 def test_invalid_date(self): self.assertEqual(analyze('截止2026/2/30')['dates'],[])
 def test_blank(self):
  with self.assertRaises(ValueError): analyze(' ')
 def test_calendar(self): self.assertIn('DTSTART;VALUE=DATE:20261204',calendar_event('報名','2026-12-04'))
 def test_past(self): self.assertEqual(analyze('截止2026/12/04',date(2026,12,5))['priority'],'已過期')
 def test_categories(self):
  for s,label in [('期末考試與作業繳交','課業'),('學雜費繳費與註冊','行政'),('社團活動報名','活動'),('獎學金助學金申請','資源')]: self.assertEqual(analyze(s)['category'],label)
if __name__=='__main__': unittest.main()
