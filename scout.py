"""Bounded follow-up of new Solana pools, with explicit missing-data handling."""
from sentinel import Gecko, scan, now, save_json, read_json, markdown, PATH
from pathlib import Path
import argparse, time, math, statistics

PUBLIC='https://api.geckoterminal.com/api/v2'
NETWORK='/networks/solana'
def observe(client, state, provider, at=None):
    prefix='' if provider=='public' else '/onchain'
    path=prefix+NETWORK+'/new_pools?page=1'
    raw=client.get(path)
    old=state if state.get('provider')==provider else {}
    report,_=scan(raw,old,'live')
    present={r['address'] for r in report['results']}
    watch=[a for a in old.get('watch',[]) if a not in present][:5]
    errors=[]
    if watch:
        path2=prefix+NETWORK+'/pools/multi/'+','.join(watch)
        try:
            extra=client.get(path2)
            valid,_=scan(extra,{},'live')
            allowed={p['address'] for p in valid['results']} & set(watch)
            raw['data'].extend(x for x in extra['data'] if isinstance(x,dict) and
                isinstance(x.get('attributes'),dict) and x['attributes'].get('address') in allowed)
        except (RuntimeError,ValueError):
            errors.append('Follow-up request failed')
    report,new=scan(raw,old,'live',observed=at or now())
    rows=report['results']
    if not rows: raise ValueError('Empty scan. Retaining prior state.')
    missed=sorted(set(watch)-{r['address'] for r in rows})
    logvol=[math.log1p(r['volume_5m']) for r in rows if r['volume_5m'] is not None]
    med=statistics.median(logvol) if logvol else 0
    mad=statistics.median(abs(x-med) for x in logvol) if logvol else 0
    for r in rows:
        v=r['volume_5m']
        score=0.67449*(math.log1p(v)-med)/mad if len(logvol)>=8 and mad>0 and v is not None else None
        r['relative_volume_z']=score
        if score is not None and score>=3.5:
            r['flags'].append(dict(code='VOLUME_OUTLIER',severity=1,note=f'Log volume is {score:.2f} robust deviations above the cohort median.',evidence_fields=['volume_5m']))
        r['endpoint']=client.base+(path if r['address'] in present else path2)
        r['action']='Recheck' if r['liquidity'] is None else 'Investigate' if r['flags'] else 'Observe'
        if provider=='public': r['name']=r['address'][:8]+'…'+r['address'][-5:]
    rows.sort(key=lambda r:(-max([f['severity'] for f in r['flags']],default=0),-len(r['flags']),r['address']))
    candidates=[r['address'] for r in rows if r['action']!='Observe']
    new.update(provider=provider,watch=candidates[:5])
    report.update(provider=provider,data_provider='Data provided by CoinGecko via GeckoTerminal https://www.geckoterminal.com/' if provider=='public' else 'Data provided by CoinGecko https://www.coingecko.com/',api_path=path,watch=new['watch'],missed=missed,errors=errors,cohort=dict(count=len(logvol),median_log=med,mad_log=mad))
    return report,new

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--provider',choices=['public','demo','pro'],default='public')
    p.add_argument('--interval',type=int,default=0)
    a=p.parse_args()
    if a.interval and a.interval<60:p.error('Use at least 60 seconds')
    client=Gecko(a.provider=='pro')
    if a.provider=='public':client.base,client.key=PUBLIC,''
    out=Path('reports')/a.provider
    out.mkdir(parents=True,exist_ok=True)
    state=out/'state.json'
    while True:
        try:
            report,new=observe(client,read_json(state) if state.exists() else {},a.provider)
            from studio import build
            build(out/'index.html',report)
            save_json(out/'latest.json',report)
            (out/'latest.md').write_text(markdown(report),encoding='utf8')
            save_json(state,new)
            print(report['observed_at'],len(report['results']),'pools',len(new['watch']),'queued',report['errors'],report['missed'],flush=True)
        except (RuntimeError,ValueError,OSError) as e:
            print('Scan failed:',e,flush=True)
            if not a.interval:return 1
        if not a.interval:return 0
        time.sleep(a.interval)
if __name__=='__main__':raise SystemExit(main())
