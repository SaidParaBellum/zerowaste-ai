from pathlib import Path
import json
from import_bakery import prepare
rows=prepare('bakery_sales.csv','benchmark_results.json')
Path('bakery_demo_snapshot.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
p=Path('core/urls.py')
s=p.read_text(encoding='utf-8')
marker="urlpatterns.append(path('api/demo/', demo))"
if marker not in s:
    p.write_text(s+'\nfrom .demo_tools import demo\n'+marker+'\n',encoding='utf-8')
print('Demo snapshot created; endpoint registered. Inventory unchanged.')
