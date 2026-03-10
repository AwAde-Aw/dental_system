"""
公共模块视图
"""
import json
from django.views.decorators.http import require_GET
from api.utils import ok, fail
from api.models import Department, Banner, SiteResource


@require_GET
def get_banners(request):
    """获取轮播图"""
    banners = Banner.objects.filter(is_active=True).order_by('order_num')
    data = [{'id': b.id, 'img_url': b.img_url, 'link': b.link} for b in banners]
    return ok(data)


@require_GET
def get_departments(request):
    """获取科室列表"""
    depts = Department.objects.all().order_by('parent_id', 'order_num')
    data = [{'id': d.id, 'name': d.name, 'icon': d.icon, 'parent_id': d.parent_id} for d in depts]
    return ok(data)


@require_GET
def get_home_video(request):
    """获取首页近期动态视频信息"""
    try:
        item = SiteResource.objects.filter(
            scene='home_recent_video',
            is_active=True
        ).order_by('sort_num', 'id').first()

        if item:
            data = {
                'video_url': item.resource_url,
                'poster_url': item.poster_url or ''
            }
            return ok(data)
    except Exception:
        pass

    # 兜底配置，防止数据库无数据时前端空白
    data = {'video_url': '/static/videos/intro.mp4', 'poster_url': '/static/images/video_poster.jpg'}
    return ok(data)


@require_GET
def get_intro_content(request):
    """获取医院简介页面内容"""
    try:
        top_video = SiteResource.objects.filter(
            scene='intro_top_video',
            is_active=True
        ).order_by('sort_num', 'id').first()

        doctor_team_qs = SiteResource.objects.filter(
            scene='intro_doctor_team',
            is_active=True
        ).order_by('sort_num', 'id')

        honors_qs = SiteResource.objects.filter(
            scene='intro_honor',
            is_active=True
        ).order_by('sort_num', 'id')

        group_item = SiteResource.objects.filter(
            scene='intro_group',
            is_active=True
        ).order_by('sort_num', 'id').first()
    except Exception:
        top_video = None
        doctor_team_qs = []
        honors_qs = []
        group_item = None

    doctor_team = []
    for item in doctor_team_qs:
        detail_url = ''
        poster_url = ''
        if item.extra_json:
            try:
                extra = json.loads(item.extra_json)
                detail_url = extra.get('detail_url', '')
                poster_url = extra.get('poster_url', '')
            except json.JSONDecodeError:
                detail_url = ''
                poster_url = ''
        final_poster_url = poster_url or detail_url or item.resource_url
        doctor_team.append({
            'id': item.id,
            'name': item.name,
            'image_url': item.resource_url,
            'detail_url': detail_url or item.resource_url,
            'poster_url': final_poster_url,
        })

    honors = [{'id': item.id, 'image_url': item.resource_url} for item in honors_qs]

    data = {
        'video_url': top_video.resource_url if top_video else '/static/videos/intro.mp4',
        'poster_url': top_video.poster_url if top_video else '/static/images/intro_poster.jpg',
        'doctor_team': doctor_team,
        'honors': honors,
        'group_intro_image': group_item.resource_url if group_item else '/static/images/intro/group_intro.jpg',
    }
    return ok(data)
