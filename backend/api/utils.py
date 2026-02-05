"""
通用工具函数
"""
from django.http import JsonResponse
from api.models import User
import functools

def ok(data=None, msg='success'):
    """成功响应"""
    return JsonResponse({'code': 200, 'msg': msg, 'data': data})


def fail(msg='error', code=500):
    """失败响应"""
    return JsonResponse({'code': code, 'msg': msg, 'data': None})

def login_check(func):
    """登录校验装饰器"""
    @functools.wraps(func)
    def wrapper(request, *args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return fail('请先登录', 401)
        
        # 简单 Token 解析: token_USERID_OPENID
        try:
            parts = token.split('_')
            if len(parts) < 3:
                return fail('Token无效', 401)
            
            user_id = parts[1]
            user = User.objects.filter(id=user_id).first()
            if not user:
                return fail('用户不存在', 401)
            
            # 将用户对象挂载到 request 上
            request.user = user
            return func(request, *args, **kwargs)
        except Exception as e:
            return fail('认证失败', 401)
            
    return wrapper
