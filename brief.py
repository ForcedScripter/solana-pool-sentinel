"""Export a shareable monitoring brief. Optional dependency: Pillow."""
from PIL import Image, ImageDraw, ImageFont
import sys
from sentinel import read_json

def export(report, target, index=0):
    image=Image.new('RGB',(1440,810),'#091421')
    d=ImageDraw.Draw(image)
    mint='#71e6c4'
    dim='#b0c6dc'
    def line(x,y,text,size=24,color='white'):
        d.text((x,y),text,font=ImageFont.truetype('DejaVuSans.ttf',size),fill=color)
    rows=report['results']
    r=rows[index]
    line(60,42,'◈   POOL SENTINEL   /   SOLANA',25,mint)
    line(850,42,'Data provided by CoinGecko' if report['mode']=='live' else 'SYNTHETIC REPLAY   /   OFFLINE',24,dim)
    line(60,112,r['name'][:32],46)
    line(990,120,f"Rank {index+1} of {len(rows)}   /   {len(r['flags'])} signals",26,'#ffba90')
    for i,(key,label) in enumerate([('previous_liquidity','Prior liquidity'),('liquidity','Current liquidity'),('volume_5m','5 min volume'),('sells_5m','5 min sells')]):
        x=60+334*i
        d.rounded_rectangle((x,205,x+312,335),14,'#172b41')
        line(x+22,222,label,23,dim)
        value=r[key]
        line(x+22,262,'Unknown' if value is None else ('$' if i<3 else '')+f'{value:,.0f}',34)
    for i,f in enumerate(r['flags']):
        line(60,380+i*54,f['code'].replace('_',' '),22,mint)
        line(325,380+i*54,f['note'],21)
    if not r['flags']: line(60,380,'No rules triggered. Safety remains unverified.',26,mint)
    line(60,606,'Unknowns   /   '+', '.join(r['unknowns']),19,dim)
    line(60,658,r['address']+'    /    '+report['observed_at'],20,dim)
    line(60,705,r['source'],18,dim)
    image.save(target)

if __name__=='__main__':
    export(read_json(sys.argv[1]),sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 0)
