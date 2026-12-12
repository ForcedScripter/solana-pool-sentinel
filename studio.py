import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def build(path,latest=None):
    reports=[latest] if latest else [json.loads((ROOT/f'examples/scan{i}.json').read_text()) for i in range(2)]
    page=(ROOT/'studio.html').read_text(encoding='utf8')
    Path(path).write_text(page.replace('/*DATA*/',json.dumps(reports,allow_nan=False).replace('<',r'\u003c')),encoding='utf8')
if __name__=='__main__':build(ROOT/'index.html')
