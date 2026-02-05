"""
商城模块路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('categories', views.get_categories),
    path('products', views.get_products),
    path('product/<int:product_id>', views.get_product_detail),
    path('recommend', views.get_recommend_products),
    path('cart/list', views.get_cart),
    path('cart/add', views.add_to_cart),
    path('cart/update', views.update_cart),
    path('cart/remove', views.remove_from_cart),
    path('order/submit', views.submit_order),
    path('order/list', views.get_orders),
    path('order/detail/<str:order_id>', views.get_order_detail),
    path('order/cancel', views.cancel_order),
    path('order/admin_update_status', views.admin_update_status),
]
