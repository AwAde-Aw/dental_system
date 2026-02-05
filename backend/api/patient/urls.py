"""
就诊人模块路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('list', views.get_list),
    path('create', views.create),
    path('delete', views.delete),
    path('set_default', views.set_default),
]
