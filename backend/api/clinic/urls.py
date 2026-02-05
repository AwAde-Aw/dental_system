"""
门诊模块路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('list', views.get_list),
]
