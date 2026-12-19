"""Bakery sales benchmark for ZeroWaste ML 4.1. No database writes."""
import csv, json, sys
from collections import defaultdict
from datetime import date, timedelta
from core.forecast import select, predict, METHODS


def main(path):
    daily = defaultdict(lambda: defaultdict(float))
    dates = set()
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        header = next(reader, [])
        cols = {c.strip().lower(): i for i, c in enumerate(header)}
        if not {'date', 'article', 'quantity'} <= cols.keys():
            raise ValueError('Expected CSV columns: date, article, Quantity')
        skipped = 0
        for row in reader:
            if len(row) == 1:
                row = next(csv.reader([row[0]]), [])
            try:
                day = date.fromisoformat(row[cols['date']].strip())
                name = row[cols['article']].strip()
                qty = float(row[cols['quantity']])
            except (ValueError, IndexError):
                skipped += 1
                continue
            dates.add(day)
            if name and qty > 0:
                daily[name][day] += qty
    print(f"Parsed {len(dates)} distinct dates; skipped {skipped} malformed rows", flush=True)
    if not dates:
        raise ValueError('Empty dataset')
    end = max(dates)
    days = [end - timedelta(days=i) for i in range(83, -1, -1)]
    if min(dates) > days[0]:
        raise ValueError('Need at least 84 calendar days')
    # Rank only on pre-holdout sales to avoid test leakage.
    names = sorted(daily, key=lambda n: (-sum(daily[n].get(d, 0) for d in days[:-7]), n))
    names = [n for n in names if sum(daily[n].get(d, 0) for d in days[:-7]) > 0][:20]
    if not names:
        raise ValueError('No products with positive training sales')
    rows = []
    totals = dict.fromkeys((*METHODS, 'Selected per product'), 0.0)
    actual_total = 0.0
    for name in names:
        h = tuple(daily[name].get(d, 0.0) for d in days)
        method, metrics = select(h)
        errors = {m: sum(abs(a-b) for a,b in zip(h[-7:], predict(h[:-7], 7, m))) for m in METHODS}
        for m in METHODS:
            totals[m] += errors[m]
        totals['Selected per product'] += errors[method]
        actual_total += sum(h[-7:])
        rows.append({'product': name, 'selected': method, **metrics, 'actual_total': sum(h[-7:])})
        print(f'{len(rows)}/{len(names)}: {name} -> {method}', flush=True)
    summary = {m: {'MAE': round(e/(7*len(rows)), 3), 'WAPE_percent': round(100*e/actual_total, 2) if actual_total else None} for m,e in totals.items()}
    result = {'source': 'French Bakery Daily Sales', 'start': str(days[0]), 'end': str(end), 'products': len(rows), 'observations': len(rows)*84, 'missing_calendar_days': sum(d not in dates for d in days), 'assumptions': 'Positive sales only; missing product/day records treated as zero sales, including possible closures. Sales are not unconstrained demand.', 'summary': summary, 'products_detail': rows}
    with open('benchmark_results.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2))
    print('Saved benchmark_results.json')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'bakery_sales.csv')
