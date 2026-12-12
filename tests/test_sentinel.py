import unittest
from sentinel import scan, assess, num, markdown
A='A'*32
B='B'*32
def item(address=A,l='20000',v='1000',buys=15,sells=15):
    return {'attributes':{'address':address,'name':'SYNTHETIC','reserve_in_usd':l,'volume_usd':{'m5':v},'transactions':{'m5':{'buys':buys,'sells':sells}}}}
class TestSentinel(unittest.TestCase):
    def test_normal(self):
        r,s=scan({'data':[item()]},{},'fixture'); self.assertEqual(r['results'][0]['flags'],[])
    def test_thin(self):
        r,_=scan({'data':[item(l='5000')]},{},'fixture'); self.assertEqual(r['results'][0]['flags'][0]['code'],'THIN_LIQUIDITY')
    def test_drop(self):
        _,s=scan({'data':[item(l='20000')]},{},'fixture'); r,_=scan({'data':[item(l='10000')]},s,'fixture'); self.assertIn('LIQUIDITY_DROP',[x['code'] for x in r['results'][0]['flags']])
    def test_mode_isolation(self):
        _,s=scan({'data':[item(l='20000')]},{},'fixture'); r,_=scan({'data':[item(l='10000')]},s,'live'); self.assertIsNone(r['results'][0]['previous_liquidity'])
    def test_unknown(self):
        r,_=scan({'data':[item(l=None,v=None,buys=None)]},{},'fixture'); self.assertIn('liquidity unavailable',r['results'][0]['unknowns']); self.assertEqual(r['results'][0]['flags'],[])
    def test_invalid_numbers(self):
        for x in ['nan','inf',-3,None,'foo']: self.assertIsNone(num(x))
    def test_sell_and_turnover(self):
        r,_=scan({'data':[item(v='30000',buys=2,sells=28)]},{},'fixture'); self.assertEqual({f['code'] for f in r['results'][0]['flags']},{'HIGH_TURNOVER','SELL_IMBALANCE'})
    def test_dedupe(self):
        r,_=scan({'data':[item(),item(),item('bad')]},{},'fixture'); self.assertEqual(len(r['results']),1); self.assertEqual(r['skipped_records'],1)
    def test_schema(self):
        with self.assertRaises(ValueError): scan({'error':'bad'},{},'live')
    def test_fixture_label(self):
        r,_=scan({'data':[item()]},{},'fixture'); self.assertIn('Synthetic demo',markdown(r)); self.assertNotIn('geckoterminal.com',markdown(r))
if __name__=='__main__': unittest.main()
