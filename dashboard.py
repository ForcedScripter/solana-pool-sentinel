from html import escape
from pathlib import Path

def render(report, output):
    def money(x):
        return 'Unknown' if x is None else f'${x:,.2f}'
    live = report['mode']=='live'
    badge = 'SOLANA / API' if live else 'SOLANA / SYNTHETIC REPLAY'
    rows=report['results']
    html=f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
    <title>Pool Sentinel</title><style>
    *{{box-sizing:border-box}}body{{background:#091421;color:#eef6ff;font:18px/1.5 system-ui;margin:4% auto;width:90%;max-width:1150px}}
    header,summary,.metrics{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}}
    header,b,a{{color:#67e9ca}}h1{{font-size:44px;letter-spacing:-2px;margin:16px 0 0}}
    p,small{{color:#afc3d8}}details{{background:#122338;border:1px solid #29405c;border-radius:14px;margin:16px 0;padding:22px}}
    summary{{cursor:pointer;font-size:21px}}strong{{color:#ffb889}}.metrics{{border-top:1px solid #345;margin-top:18px;padding-top:16px}}
    div span{{display:block;font-size:25px}}li{{margin:6px 0}}code{{overflow-wrap:anywhere;font-size:15px}}
    </style><header><b>◈ &nbsp; POOL SENTINEL</b>{badge}</header>
    <h1>Review queue</h1><p>{len(rows)} pools · {sum(bool(r['flags']) for r in rows)} flagged · {escape(report['observed_at'])} &nbsp; / &nbsp; Select a pool for evidence</p>"""
    for r in rows:
        flags=r['flags']
        label='Review now' if any(f['severity']==3 for f in flags) else 'Investigate' if flags else 'Monitor'
        tag='strong' if flags else 'b'
        html+=f"""<details><summary><{tag}>{label} · {len(flags)} signals</{tag}> {escape(r['name'])} <small>{money(r['liquidity'])} liquidity &nbsp; ＋</small></summary><div class=metrics>"""
        for key,title in [('previous_liquidity','Prior liquidity'),('liquidity','Liquidity'),('volume_5m','Volume / 5m'),('buys_5m','Buys / 5m'),('sells_5m','Sells / 5m')]:
            x=r[key]
            value=money(x) if key not in ('buys_5m','sells_5m') else ('Unknown' if x is None else f'{x:g}')
            html+=f'<div><small>{title}</small><span>{value}</span></div>'
        html+='</div><ul>'+''.join('<li>'+escape(f['note'])+'</li>' for f in flags)+'</ul>'
        html+='<small>Unknowns · '+escape(', '.join(r['unknowns']))+'</small><br>'
        html+=f'<code>{r["address"]}</code>'
        if live: html+=f' · <a href="{escape(r["source"])}">Inspect pool ↗</a>'
        html+='</details>'
    html+=('<a href="https://www.coingecko.com/">Data provided by CoinGecko</a>' if live else 'Synthetic examples only · No market observations')+' · Monitoring signals do not establish safety.'
    Path(output).write_text(html,encoding='utf8')
