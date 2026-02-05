"""
用户模块路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('login', views.login),
]
