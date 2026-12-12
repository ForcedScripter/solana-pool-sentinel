"""Read-only Solana liquidity monitoring agent; Python 3.10+, no dependencies."""
from dashboard import render
import argparse, datetime as dt, json, math, os, pathlib, re, time, urllib.request, urllib.error
from dataclasses import dataclass

DEMO='https://api.coingecko.com/api/v3'
PRO='https://pro-api.coingecko.com/api/v3'
PATH='/onchain/networks/solana/new_pools?page=1'

def now(): return dt.datetime.now(dt.timezone.utc).isoformat()
def num(v):
    if isinstance(v,bool): return None
    try:
        x=float(v)
        return x if math.isfinite(x) and x>=0 else None
    except (TypeError, ValueError): return None

def read_json(path): return json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
def save_json(path, obj):
    p=pathlib.Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8'); tmp.replace(p)

class Gecko:
    def __init__(self, pro=False):
        self.base=PRO if pro else DEMO
        self.key=os.getenv('COINGECKO_API_KEY','')
        self.header='x-cg-pro-api-key' if pro else 'x-cg-demo-api-key'
    def get(self,path):
        headers={'Accept':'application/json','User-Agent':'SolanaPoolSentinel/0.1'}
        if self.key: headers[self.header]=self.key
        for attempt in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(self.base+path,headers=headers),timeout=20) as res: return json.load(res)
            except urllib.error.HTTPError as e:
                if e.code not in (429,500,502,503,504) or attempt==2: raise RuntimeError(f'CoinGecko HTTP {e.code}') from None
                time.sleep(min(30, 2**attempt*2))
            except (OSError, ValueError) as e:
                if attempt==2: raise RuntimeError(f'CoinGecko unavailable: {type(e).__name__}') from None
                time.sleep(2**attempt)

def normalize(item):
    a=item.get('attributes');
    if not isinstance(a,dict): return None
    address=a.get('address')
    if not isinstance(address,str) or not re.fullmatch(r'[1-9A-HJ-NP-Za-km-z]{32,44}',address): return None
    def mapping(x): return x if isinstance(x,dict) else {}
    tx=mapping(mapping(a.get('transactions')).get('m5'))
    return {'address':address,'name':str(a.get('name') or address)[:100], 'liquidity':num(a.get('reserve_in_usd')), 'volume_5m':num(mapping(a.get('volume_usd')).get('m5')), 'buys_5m':num(tx.get('buys')), 'sells_5m':num(tx.get('sells'))}

def assess(pool, previous=None, minimum=10000):
    flags=[]; gaps=[]; l=pool['liquidity']; v=pool['volume_5m']; b=pool['buys_5m']; s=pool['sells_5m']
    def flag(code, severity, note, fields): flags.append({'code':code,'severity':severity,'note':note,'evidence_fields':fields})
    if l is None: gaps.append('liquidity unavailable')
    elif l<minimum: flag('THIN_LIQUIDITY',2,f'Observed liquidity ${l:,.0f} below configured ${minimum:,.0f} threshold.', ['liquidity'])
    if previous and previous.get('liquidity') and l is not None:
        change=(l/previous['liquidity']-1)*100
        if change<=-25: flag('LIQUIDITY_DROP',3,f'Liquidity declined {abs(change):.1f}% between observations.', ['liquidity','previous_liquidity'])
    else: gaps.append('no comparable prior liquidity observation')
    if v is None: gaps.append('five-minute volume unavailable')
    elif l and v/l>=1: flag('HIGH_TURNOVER',1,f'Five-minute volume is {v/l:.2f} times observed liquidity; investigate activity.', ['volume_5m','liquidity'])
    if b is None or s is None: gaps.append('trade counts unavailable')
    elif b+s>=20 and s/(b+s)>=.8: flag('SELL_IMBALANCE',2,f'{s/(b+s):.0%} of {b+s:.0f} observed five-minute trades were sells.', ['buys_5m','sells_5m'])
    gaps.append('mint/freeze authority and holder concentration not assessed')
    return flags,gaps

def scan(payload,state,mode,minimum=10000,observed=None):
    if not isinstance(payload,dict) or not isinstance(payload.get('data'),list): raise ValueError('Expected CoinGecko data array; state unchanged')
    observed=observed or now(); old=state.get('pools',{}) if state.get('mode')==mode else {}; updated={}; results=[]; skipped=0
    for item in payload['data']:
        p=normalize(item) if isinstance(item,dict) else None
        if not p: skipped+=1; continue
        if p['address'] in updated: continue
        prev=old.get(p['address']); flags,gaps=assess(p,prev,minimum)
        previous=prev.get('liquidity') if prev else None
        results.append({**p,'previous_liquidity':previous,'previous_observed_at':prev.get('observed_at') if prev else None,'flags':flags,'unknowns':gaps,'source':'https://www.geckoterminal.com/solana/pools/'+p['address'] if mode=='live' else 'synthetic fixture (not real market data)'})
        updated[p['address']]={'liquidity':p['liquidity'],'observed_at':observed}
    results.sort(key=lambda r:(-max((f['severity'] for f in r['flags']),default=0),-len(r['flags']),r['address']))
    return {'mode':mode,'observed_at':observed,'data_provider':'Data provided by CoinGecko https://www.coingecko.com/' if mode=='live' else 'Synthetic demo; CoinGecko-shaped schema','api_path':PATH,'skipped_records':skipped,'results':results}, {'mode':mode,'pools':updated}

def markdown(report):
    lines=['# Solana Pool Sentinel',f"Mode: **{report['mode'].upper()}** | Observed: {report['observed_at']}",f"Data: {report['data_provider']}", 'Read-only operational monitoring, not a safety certification or trading recommendation.',f"Skipped malformed records: {report['skipped_records']}",'']
    for p in report['results']:
        safe_name=p['name'].replace('\n',' ').replace('\r',' ').replace('<','&lt;').replace('>','&gt;')
        lines.extend([f"## {safe_name}",f"Pool: `{p['address']}`",f"Liquidity: {p['liquidity']} USD | 5m volume: {p['volume_5m']} USD",f"Source: {p['source']}"])
        lines.extend(f"- [{f['code']}] {f['note']} (fields: {', '.join(f['evidence_fields'])})" for f in p['flags'])
        if not p['flags']: lines.append('- No configured alert triggered; safety is not established.')
        lines.append('Unknowns: '+ '; '.join(p['unknowns'])); lines.append('')
    return '\n'.join(lines)

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--fixture'); ap.add_argument('--state',default='state.json'); ap.add_argument('--out',default='reports'); ap.add_argument('--pro',action='store_true'); ap.add_argument('--interval',type=int,default=0); ap.add_argument('--min-liquidity',type=float,default=10000); a=ap.parse_args()
    if a.interval and a.interval<60: ap.error('interval must be at least 60 seconds')
    if not math.isfinite(a.min_liquidity) or a.min_liquidity<0: ap.error('invalid minimum liquidity')
    state_path=pathlib.Path(a.state); output=pathlib.Path(a.out); output.mkdir(parents=True,exist_ok=True)
    while True:
        try:
            state=read_json(state_path) if state_path.exists() else {}; mode='fixture' if a.fixture else 'live'; payload=read_json(a.fixture) if a.fixture else Gecko(a.pro).get(PATH)
            report,new=scan(payload,state,mode,a.min_liquidity); save_json(output/'latest.json',report); (output/'latest.md').write_text(markdown(report),encoding='utf-8'); render(report,output/'index.html'); save_json(state_path,new); print(markdown(report),flush=True)
        except (RuntimeError,ValueError,OSError) as e:
            print(f'Run failed, no new observations: {e}',flush=True)
            if not a.interval: return 1
        if not a.interval: return 0
        time.sleep(a.interval)
if __name__=='__main__': raise SystemExit(main())
