import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
SECRET_KEY=os.getenv('SECRET_KEY','local-demo-only-not-for-production')
DEBUG=os.getenv('DEBUG','1')=='1'
ALLOWED_HOSTS=os.getenv('ALLOWED_HOSTS','localhost,127.0.0.1').split(',')
ROOT_URLCONF='core.urls'
INSTALLED_APPS=['django.contrib.contenttypes','rest_framework','corsheaders','core']
MIDDLEWARE=['corsheaders.middleware.CorsMiddleware','django.middleware.common.CommonMiddleware']
CORS_ALLOWED_ORIGINS=os.getenv('CORS_ORIGINS','http://localhost:3000').split(',')
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
if os.getenv('POSTGRES_HOST'):
 DATABASES={'default':{'ENGINE':'django.db.backends.postgresql','HOST':os.environ['POSTGRES_HOST'],'NAME':os.getenv('POSTGRES_DB','zerowaste'),'USER':os.getenv('POSTGRES_USER','postgres'),'PASSWORD':os.environ['POSTGRES_PASSWORD']}}
REST_FRAMEWORK={'UNAUTHENTICATED_USER':None,'DEFAULT_AUTHENTICATION_CLASSES':[]}
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'

if not DEBUG and SECRET_KEY == 'local-demo-only-not-for-production':
    raise RuntimeError('Set SECRET_KEY before production deployment')
if not DEBUG:
    REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES']=['rest_framework.permissions.IsAuthenticated']

if os.getenv('PUBLIC_DEMO', '0') == '1':
    REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'] = [
        'rest_framework.permissions.AllowAny'
    ]
    REST_FRAMEWORK['DEFAULT_THROTTLE_CLASSES'] = [
        'rest_framework.throttling.AnonRateThrottle'
    ]
    REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] = {
        'anon': '60/min'
    }
REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES'] = ['rest_framework.renderers.JSONRenderer']
