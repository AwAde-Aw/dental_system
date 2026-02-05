"""
医生模块路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('list', views.get_list),
    path('detail', views.get_detail),
    path('schedule', views.get_schedule),
]
