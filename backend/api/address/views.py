"""
地址模块视图
"""
import json
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from api.utils import ok, fail, login_check
from api.models import Address
from api.security import encrypt_text, decrypt_text


def _build_full_address(item):
    return ''.join([item.province or '', item.city or '', item.district or '', item.detail or ''])


def _serialize(item):
    plain_phone = decrypt_text(item.phone)
    return {
        'id': item.id,
        'receiver_name': item.receiver_name,
        'phone': plain_phone,
        'province': item.province,
        'city': item.city,
        'district': item.district,
        'detail': item.detail,
        'tag': item.tag,
        'is_default': item.is_default,
        'full_address': _build_full_address(item),
    }


@require_GET
@login_check
def get_list(request):
    """获取地址列表"""
    user = request.user
    items = Address.objects.filter(user=user).order_by('-is_default', '-id')
    return ok([_serialize(x) for x in items])


@require_GET
@login_check
def get_detail(request):
    """获取地址详情"""
    address_id = request.GET.get('id')
    if not address_id:
        return fail('缺少参数', 400)
    user = request.user
    try:
        item = Address.objects.get(id=address_id, user=user)
    except Address.DoesNotExist:
        return fail('地址不存在', 404)
    return ok(_serialize(item))


@csrf_exempt
@require_POST
@login_check
def create(request):
    """创建地址"""
    try:
        body = json.loads(request.body)
    except Exception:
        return fail('参数错误', 400)

    receiver_name = (body.get('receiver_name') or '').strip()
    phone = (body.get('phone') or '').strip()
    province = (body.get('province') or '').strip()
    city = (body.get('city') or '').strip()
    district = (body.get('district') or '').strip()
    detail = (body.get('detail') or '').strip()
    tag = (body.get('tag') or '').strip()
    is_default = bool(body.get('is_default', False))

    if not receiver_name:
        return fail('请输入收货人', 400)
    if not phone or len(phone) != 11:
        return fail('请输入正确的手机号', 400)
    if not detail:
        return fail('请输入详细地址', 400)

    user = request.user
    is_first = not Address.objects.filter(user=user).exists()
    final_default = is_default or is_first
    if final_default:
        Address.objects.filter(user=user).update(is_default=False)

    item = Address.objects.create(
        user=user,
        receiver_name=receiver_name,
        phone=encrypt_text(phone),
        province=province,
        city=city,
        district=district,
        detail=detail,
        tag=tag,
        is_default=final_default,
    )
    return ok({'id': item.id}, '创建成功')


@csrf_exempt
@require_POST
@login_check
def update(request):
    """更新地址"""
    try:
        body = json.loads(request.body)
    except Exception:
        return fail('参数错误', 400)

    address_id = body.get('id')
    if not address_id:
        return fail('缺少参数', 400)

    receiver_name = (body.get('receiver_name') or '').strip()
    phone = (body.get('phone') or '').strip()
    province = (body.get('province') or '').strip()
    city = (body.get('city') or '').strip()
    district = (body.get('district') or '').strip()
    detail = (body.get('detail') or '').strip()
    tag = (body.get('tag') or '').strip()
    is_default = bool(body.get('is_default', False))

    if not receiver_name:
        return fail('请输入收货人', 400)
    if not phone or len(phone) != 11:
        return fail('请输入正确的手机号', 400)
    if not detail:
        return fail('请输入详细地址', 400)

    user = request.user
    try:
        item = Address.objects.get(id=address_id, user=user)
    except Address.DoesNotExist:
        return fail('地址不存在', 404)

    if is_default:
        Address.objects.filter(user=user).update(is_default=False)

    item.receiver_name = receiver_name
    item.phone = encrypt_text(phone)
    item.province = province
    item.city = city
    item.district = district
    item.detail = detail
    item.tag = tag
    if is_default:
        item.is_default = True
    item.save()
    return ok(msg='更新成功')


@csrf_exempt
@require_POST
@login_check
def delete(request):
    """删除地址"""
    try:
        body = json.loads(request.body)
    except Exception:
        return fail('参数错误', 400)

    address_id = body.get('id')
    if not address_id:
        return fail('缺少参数', 400)

    user = request.user
    try:
        item = Address.objects.get(id=address_id, user=user)
    except Address.DoesNotExist:
        return fail('地址不存在', 404)

    was_default = item.is_default
    item.delete()

    if was_default:
        fallback = Address.objects.filter(user=user).order_by('-id').first()
        if fallback:
            fallback.is_default = True
            fallback.save(update_fields=['is_default'])

    return ok(msg='删除成功')


@csrf_exempt
@require_POST
@login_check
def set_default(request):
    """设置默认地址"""
    try:
        body = json.loads(request.body)
    except Exception:
        return fail('参数错误', 400)

    address_id = body.get('id')
    if not address_id:
        return fail('缺少参数', 400)

    user = request.user
    try:
        item = Address.objects.get(id=address_id, user=user)
    except Address.DoesNotExist:
        return fail('地址不存在', 404)

    Address.objects.filter(user=user).update(is_default=False)
    item.is_default = True
    item.save(update_fields=['is_default'])
    return ok(msg='设置成功')
