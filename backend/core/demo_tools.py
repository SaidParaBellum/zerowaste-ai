import json
from pathlib import Path
from django.conf import settings
from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Product

@api_view(['GET','POST'])
def demo(request):
    if not settings.DEBUG:
        return Response({'error':'Demo tools are local-only until authentication is configured.'},status=403)
    try:
        rows=json.loads((Path(__file__).resolve().parent.parent/'bakery_demo_snapshot.json').read_text(encoding='utf-8'))
        if not isinstance(rows,list) or len(rows)!=18: raise ValueError('Invalid snapshot')
        from .urls import clean
        rows=[clean(r) for r in rows]
    except (OSError,ValueError,TypeError,KeyError):
        return Response({'error':'Create a valid demo snapshot first.'},status=400)
    if request.method=='GET': return Response(rows)
    with transaction.atomic():
        Product.objects.all().delete()
        Product.objects.bulk_create([Product(**r) for r in rows])
    return Response({'restored':len(rows)})
