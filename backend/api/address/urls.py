"""
地址模块路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('list', views.get_list),
    path('detail', views.get_detail),
    path('create', views.create),
    path('update', views.update),
    path('delete', views.delete),
    path('set_default', views.set_default),
]
