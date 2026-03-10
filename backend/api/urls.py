"""
API 路由入口
"""
from django.urls import path, include

urlpatterns = [
    path('user/', include('api.user.urls')),
    path('common/', include('api.common.urls')),
    path('doctor/', include('api.doctor.urls')),
    path('address/', include('api.address.urls')),
    path('patient/', include('api.patient.urls')),
    path('appointment/', include('api.appointment.urls')),
    path('clinic/', include('api.clinic.urls')),
    path('shop/', include('api.shop.urls')),
]
