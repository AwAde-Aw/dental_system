"""
用户模块视图
"""
import json
import requests
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from api.utils import ok, fail
from api.models import User
from api.security import encrypt_text


@csrf_exempt
@require_POST
def login(request):
    """微信登录"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误', 400)
    
    code = body.get('code')
    user_info = body.get('userInfo', {})
    
    if not code:
        return fail('缺少code', 400)
    
    # 请求微信服务器获取 openid
    wx_url = 'https://api.weixin.qq.com/sns/jscode2session'
    params = {
        'appid': settings.WECHAT_APPID,
        'secret': settings.WECHAT_SECRET,
        'js_code': code,
        'grant_type': 'authorization_code'
    }
    
    try:
        resp = requests.get(wx_url, params=params, timeout=5)
        wx_data = resp.json()
    except:
        return fail('微信服务器请求失败', 500)
    
    if 'errcode' in wx_data and wx_data['errcode'] != 0:
        return fail(wx_data.get('errmsg', '登录失败'), 400)
    
    openid = wx_data.get('openid')
    if not openid:
        return fail('获取openid失败', 400)
    
    user, created = User.objects.get_or_create(
        openid=openid,
        defaults={
            'nickname': user_info.get('nickName', ''),
            'avatar_url': user_info.get('avatarUrl', ''),
            'phone': encrypt_text(user_info.get('phone', '')),
        }
    )
    
    if not created and user_info:
        if user_info.get('nickName'):
            user.nickname = user_info['nickName']
        if user_info.get('avatarUrl'):
            user.avatar_url = user_info['avatarUrl']
        if user_info.get('phone'):
            user.phone = encrypt_text(user_info['phone'])
        user.save()
    
    token = f"token_{user.id}_{openid}"
    
    return ok({
        'token': token,
        'openid': openid,
        'user_id': user.id,
        'nickname': user.nickname,
        'avatar_url': user.avatar_url,
    }, '登录成功')
