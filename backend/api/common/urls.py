"""
公共模块路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('banners', views.get_banners),
    path('depts', views.get_departments),
    path('home_video', views.get_home_video),
    path('intro_content', views.get_intro_content),
]
