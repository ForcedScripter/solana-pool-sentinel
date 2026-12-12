import unittest, tempfile
from pathlib import Path
from sentinel import scan,read_json,render

class Dashboard(unittest.TestCase):
    def test_escape(self):
        data=read_json('examples/after.json')
        data['data'][0]['attributes']['name']='<script>'
        report,_=scan(data,{},'fixture')
        with tempfile.TemporaryDirectory() as folder:
            page=Path(folder)/'index.html'
            render(report,page)
            self.assertNotIn('<script>',page.read_text())
            self.assertIn('SYNTHETIC REPLAY',page.read_text())

    def test_bad_attributes(self):
        report,_=scan({'data':[{'attributes':None}]},{},'live')
        self.assertEqual(report['skipped_records'],1)
