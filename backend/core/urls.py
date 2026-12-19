import csv,io,math
from django.urls import path
from django.db import transaction
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Product
from .forecast import analyze
FIELDS=['name','stock','days','weight','cost','history']
def clean(d):
 name=str(d['name']).strip(); stock=int(d['stock']); days=int(d['days']); weight=float(d['weight']); cost=float(d['cost']); h=d['history']; h=[float(x) for x in h.split(';')] if isinstance(h,str) else [float(x) for x in h]
 if not name or len(name)>120 or not 0<=stock<=1000000 or not 0<=days<=90 or not 1<=len(h)<=365 or any(not math.isfinite(x) or x<0 for x in [weight,cost,*h]): raise ValueError('Invalid product values')
 return dict(name=name,stock=stock,days=days,weight=weight,cost=cost,history=h)
@api_view(['GET','POST'])
def products(request):
 if request.method=='POST':
  try: p=Product.objects.create(**clean(request.data)); return Response({'id':p.id},status=201)
  except (ValueError,TypeError,KeyError,OverflowError): return Response({'error':'Invalid product'},status=400)
 try:
  uplift=float(request.query_params.get('uplift',.25)); assert 0<=uplift<=1
 except (ValueError,AssertionError): return Response({'error':'Invalid uplift'},status=400)
 return Response([analyze(p,uplift) for p in Product.objects.values('id',*FIELDS)])
@api_view(['DELETE'])
def remove(request,pk):
 Product.objects.filter(pk=pk).delete(); return Response(status=204)
@api_view(['POST'])
def upload(request):
 try:
  f=request.FILES['file']; assert f.size<=2000000
  rows=[clean(r) for r in csv.DictReader(io.StringIO(f.read().decode('utf-8-sig')))]; assert 0<len(rows)<=500
  with transaction.atomic(): Product.objects.bulk_create([Product(**r) for r in rows])
  return Response({'imported':len(rows)})
 except (ValueError,KeyError,TypeError,AssertionError,OverflowError): return Response({'error':'Invalid CSV. Check template and values.'},status=400)
urlpatterns=[path('api/products/',products),path('api/products/<int:pk>/',remove),path('api/import/',upload)]

from .assistant import assistant
urlpatterns.append(path('api/assistant/',assistant))

from .demo_tools import demo
urlpatterns.append(path('api/demo/', demo))

# Smart import V8
from .smart_import import preview as smart_preview, commit as smart_commit
urlpatterns += [path("api/smart-import/preview/", smart_preview), path("api/smart-import/commit/", smart_commit)]
