from scout import observe
from test_sentinel import item,A,B
import unittest,json
from pathlib import Path

class Fake:
    base='https://example.invalid'
    def __init__(self,*pages):
        self.pages=iter(pages)
        self.calls=[]
    def get(self,path):
        self.calls.append(path)
        page=next(self.pages)
        if page is None:raise RuntimeError('offline')
        return {'data':page}

class ScoutTests(unittest.TestCase):
    def test_rotation(self):
        c=Fake([item(A,6000)],[item(B)],[item(A,3000)])
        _,state=observe(c,{},'public')
        r,_=observe(c,state,'public')
        self.assertEqual(r['results'][0]['previous_liquidity'],6000)
        self.assertEqual(len(c.calls),3)
        self.assertIn('/pools/multi/',c.calls[-1])
    def test_missing(self):
        r,_=observe(Fake([item(l=None)]),{},'demo')
        self.assertEqual(r['results'][0]['action'],'Recheck')
        self.assertIsNone(r['results'][0]['liquidity'])
    def test_provider_boundary(self):
        _,s=observe(Fake([item(l=2000)]),{},'demo')
        c=Fake([item(B)])
        observe(c,s,'public')
        self.assertEqual(len(c.calls),1)
    def test_unavailable_followup(self):
        _,s=observe(Fake([item(l=2000)]),{},'public')
        r,_=observe(Fake([item(B)],None),s,'public')
        self.assertEqual(r['missed'],[A])
        self.assertTrue(r['errors'])
    def test_empty_feed(self):
        with self.assertRaises(ValueError):observe(Fake([]),{},'public')
    def test_budget(self):
        _,s=observe(Fake([item(x*32,50) for x in 'ABCDEFG']),{},'public')
        self.assertEqual(len(s['watch']),5)
    def test_outlier(self):
        r,_=observe(Fake([item(x*32,v=i+10) for i,x in enumerate('ABCDEFGH')]+[item('J'*32,v=999999)]),{},'public')
        self.assertIn('VOLUME_OUTLIER',[f['code'] for f in r['results'][0]['flags']])
    def test_archive(self):
        a,b=[json.loads(Path(f'examples/scan{i}.json').read_text()) for i in range(2)]
        self.assertEqual(set(a['watch']),{p['address'] for p in b['results'] if '/multi/' in p['endpoint']})
        first=b['results'][0]
        self.assertEqual(first['previous_liquidity'],a['results'][0]['liquidity'])
        self.assertEqual(round((first['liquidity']/first['previous_liquidity']-1)*100,1),-75.5)
