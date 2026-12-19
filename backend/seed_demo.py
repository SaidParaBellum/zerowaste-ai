import os
import json
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

import django
django.setup()

from django.db import transaction
from core.models import Product
from core.urls import clean

if not Product.objects.exists():
    path = Path(__file__).resolve().parent / "bakery_demo_snapshot.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    products = [Product(**clean(row)) for row in rows]

    with transaction.atomic():
        Product.objects.bulk_create(products)

    print(f"Loaded {len(products)} demo products.")
else:
    print("Inventory already initialized.")
