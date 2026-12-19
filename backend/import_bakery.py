"""Import historical bakery sales with explicitly simulated inventory fields."""
import argparse, csv, json, math, os
from collections import defaultdict
from datetime import date, timedelta, datetime
from pathlib import Path
from statistics import median

def prepare(path, benchmark):
    report=json.loads(Path(benchmark).read_text(encoding='utf-8-sig'))
    names=[r['product'] for r in report['products_detail']]
    start,end=date.fromisoformat(report['start']),date.fromisoformat(report['end'])
    days=[start+timedelta(days=i) for i in range((end-start).days+1)]
    if len(days)!=84 or len(set(names))!=20: raise ValueError('Expected 20 benchmark products and 84 days')
    sales=defaultdict(lambda:defaultdict(float)); prices=defaultdict(list)
    with open(path,encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f); cols={v.strip().lower():i for i,v in enumerate(next(reader))}
        for row in reader:
            if len(row)==1: row=next(csv.reader([row[0]]),[])
            try:
                d=date.fromisoformat(row[cols['date']].strip()); n=row[cols['article']].strip(); q=float(row[cols['quantity']])
            except (ValueError,IndexError): continue
            if n not in names or not start<=d<=end or not math.isfinite(q) or q<=0: continue
            sales[n][d]+=q
            try:
                p=float(row[cols['unit_price']].replace('€','').replace(' ','').replace(',','.'))
                if math.isfinite(p) and p>0: prices[n].append(p)
            except (ValueError,IndexError,KeyError): pass
    result=[]
    for n in names:
        h=[sales[n][d] for d in days]
        if not sum(h) or not prices[n]: raise ValueError(f'Missing sales or prices: {n}')
        expected=next(r['actual_total'] for r in report['products_detail'] if r['product']==n)
        if abs(sum(h[-7:])-expected)>0.01: raise ValueError(f'Benchmark mismatch: {n}')
        # COUPE is a slicing service, not a physical food item.
        if n in {'COUPE','FORMULE SANDWICH'}: continue
        weight=0.25 if 'BAGUETTE' in n or 'BANETTE' in n else 0.4 if '400G' in n else 0.2 if '200G' in n else 0.08 if n in {'CROISSANT','PAIN AU CHOCOLAT','COOKIE','TARTELETTE','KOUIGN AMANN'} else 0.3
        shelf=1 if n in {'CROISSANT','PAIN AU CHOCOLAT','TARTELETTE'} else 2
        stock=max(1,math.ceil(sum(h[-7:])/7*shelf*1.35))
        # Illustrative cost in USD, using an assumed conversion, not historical FX.
        result.append(dict(name=n,stock=stock,days=shelf,weight=weight,cost=round(median(prices[n])*0.45*1.05,2),history=h))
    return result

def main():
    p=argparse.ArgumentParser(); p.add_argument('--csv',default='bakery_sales.csv'); p.add_argument('--benchmark',default='benchmark_results.json'); p.add_argument('--apply',action='store_true'); a=p.parse_args()
    rows=prepare(a.csv,a.benchmark)
    print(f'Prepared {len(rows)} physical food products; COUPE and FORMULE SANDWICH excluded. Inventory, shelf life, weights and USD costs are simulated.')
    for r in rows: print(r['name'],r['stock'],r['days'],len(r['history']))
    if not a.apply: print('Preview only. Run with --apply to replace inventory after backup.'); return
    os.environ.setdefault('DJANGO_SETTINGS_MODULE','core.settings')
    import django; django.setup()
    from django.db import transaction
    from core.models import Product
    backup=Path('inventory_backup_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
    with transaction.atomic():
        old=list(Product.objects.values('name','stock','days','weight','cost','history'))
        with backup.open('x',encoding='utf-8') as f: json.dump(old,f,ensure_ascii=False,indent=2)
        Product.objects.all().delete()
        Product.objects.bulk_create([Product(**r) for r in rows])
    print(f'Imported {len(rows)} products. Previous inventory saved to {backup}')
if __name__=='__main__': main()
