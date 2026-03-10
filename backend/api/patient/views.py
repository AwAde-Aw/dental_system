"""
就诊人模块视图
"""
import json
import random
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from api.utils import ok, fail, login_check
from api.models import Patient, Clinic
from api.security import encrypt_text, decrypt_text


@require_GET
@login_check
def get_list(request):
    """获取就诊人列表"""
    user = request.user
    patients = Patient.objects.filter(user=user).order_by('-is_default', '-id')
    
    data = []
    for p in patients:
        plain_phone = decrypt_text(p.phone)
        plain_medical_id = decrypt_text(p.medical_id)
        data.append({
            'id': p.id,
            'name': p.name,
            'phone': plain_phone[:3] + '****' + plain_phone[-4:] if len(plain_phone) == 11 else plain_phone,
            'relation': p.relation,
            'medical_id': plain_medical_id,
            'clinic_name': p.clinic.name if p.clinic else '',
            'is_default': p.is_default,
        })
    return ok(data)


@csrf_exempt
@require_POST
@login_check
def create(request):
    """创建就诊人"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误', 400)
    
    name = body.get('name')
    phone = body.get('phone')
    relation = body.get('relation')
    clinic_id = body.get('clinic_id')
    
    if not name:
        return fail('请输入姓名', 400)
    if not phone or len(phone) != 11:
        return fail('请输入正确的手机号', 400)
    if not relation:
        return fail('请选择关系', 400)
    
    user = request.user
    medical_id = 'L' + str(random.randint(10000, 99999))
    
    clinic = None
    if clinic_id:
        try:
            clinic = Clinic.objects.get(id=clinic_id)
        except Clinic.DoesNotExist:
            pass
    
    is_first = not Patient.objects.filter(user=user).exists()
    
    patient = Patient.objects.create(
        user=user,
        name=name,
        phone=encrypt_text(phone),
        relation=relation,
        medical_id=encrypt_text(medical_id),
        clinic=clinic,
        is_default=is_first,
    )
    
    return ok({'id': patient.id, 'medical_id': medical_id}, '创建成功')


@csrf_exempt
@require_POST
@login_check
def delete(request):
    """删除就诊人"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误', 400)
    
    patient_id = body.get('id')
    if not patient_id:
        return fail('缺少参数', 400)
    
    user = request.user
    
    try:
        patient = Patient.objects.get(id=patient_id, user=user)
        patient.delete()
        return ok(msg='删除成功')
    except Patient.DoesNotExist:
        return fail('就诊人不存在', 404)


@csrf_exempt
@require_POST
@login_check
def set_default(request):
    """设置默认就诊人"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误', 400)
    
    patient_id = body.get('id')
    if not patient_id:
        return fail('缺少参数', 400)
    
    user = request.user
    
    try:
        patient = Patient.objects.get(id=patient_id, user=user)
        Patient.objects.filter(user=user).update(is_default=False)
        patient.is_default = True
        patient.save()
        return ok(msg='设置成功')
    except Patient.DoesNotExist:
        return fail('就诊人不存在', 404)
