import unittest
from engine import analyze, extract_details
class V2Tests(unittest.TestCase):
    def test_highlights(self):
        h,t=extract_details('每組最多5人。第一名獎金15000元。請上傳提案簡報。')
        self.assertIn('資格與人數',[x['label'] for x in h]); self.assertIn('費用與獎勵',[x['label'] for x in h]); self.assertEqual(t,['請上傳提案簡報'])
    def test_no_invention(self):
        self.assertEqual(extract_details('學校近期將舉辦講座。')[1],[])
    def test_api_fields(self):
        r=analyze('獎學金申請。請備妥成績單與申請資料。')
        self.assertTrue(r['tasks']); self.assertTrue(r['highlights'])
