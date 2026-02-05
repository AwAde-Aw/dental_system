"""
主路由
"""
from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.conf import settings
from django.conf.urls.static import static


def index(request):
    return JsonResponse({
        'name': '口腔预约系统 API',
        'version': '1.0',
        'docs': '/api/'
    })


urlpatterns = [
    path('', index),
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
]

# 开发模式下提供静态文件服务
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / 'static')
