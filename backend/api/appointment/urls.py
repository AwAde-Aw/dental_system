"""
预约模块路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('submit', views.submit),
    path('my_list', views.get_my_list),
    path('cancel', views.cancel),
]
