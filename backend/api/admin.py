"""Django Admin注册"""
from django.contrib import admin
from .models import (
    User,
    Department,
    Doctor,
    Schedule,
    Appointment,
    Comment,
    Consultation,
    Banner,
    SiteResource,
)

@admin.register(SiteResource)
class SiteResourceAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'scene', 'name', 'resource_type', 'group_key',
        'sort_num', 'is_active', 'update_time'
    )
    list_filter = ('scene', 'resource_type', 'is_active', 'group_key')
    search_fields = ('name', 'scene', 'group_key', 'resource_url')
    ordering = ('scene', 'sort_num', 'id')
    list_editable = ('sort_num', 'is_active')


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('id', 'img_url', 'order_num', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('img_url', 'link')
    ordering = ('order_num', 'id')
    list_editable = ('order_num', 'is_active')


# 其余模型按默认方式注册
admin.site.register(User)
admin.site.register(Department)
admin.site.register(Doctor)
admin.site.register(Schedule)
admin.site.register(Appointment)
admin.site.register(Comment)
admin.site.register(Consultation)
