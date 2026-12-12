import unittest
from unittest.mock import patch
from sentinel import Gecko
from scout import observe
from test_sentinel import item,A,B
import json, io

class ProviderTests(unittest.TestCase):
    def test_pro_transport_and_rotation(self):
        responses = [[item(A,4000)],[item(B)],[item(A,2000)]]
        requests=[]
        def respond(req,timeout):
            requests.append(req)
            return io.BytesIO(json.dumps({'data':responses.pop(0)}).encode())
        c=Gecko(True)
        c.key='mock-credential'
        with patch('urllib.request.urlopen',side_effect=respond):
            _,state=observe(c,{},'pro')
            result,_=observe(c,state,'pro')
        self.assertEqual(len(requests),3)
        self.assertEqual(requests[-1].full_url,'https://pro-api.coingecko.com/api/v3/onchain/networks/solana/pools/multi/'+A)
        for req in requests:
            self.assertEqual(req.get_header('X-cg-pro-api-key'),'mock-credential')
            self.assertNotIn('mock-credential',req.full_url)
        self.assertNotIn('mock-credential',json.dumps(result))
