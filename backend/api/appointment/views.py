"""
预约模块视图
"""
import json
import time
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from api.utils import ok, fail, login_check
from api.models import Appointment, Schedule, User, Patient
from api.security import encrypt_text, decrypt_text


@csrf_exempt
@require_POST
@login_check
def submit(request):
    """提交预约"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误', 400)
    
    schedule_id = body.get('schedule_id')
    patient_id = body.get('patient_id')
    desc = body.get('desc', '')
    appoint_date = body.get('work_date')  # 前端传过来的具体日期 "YYYY-MM-DD"
    
    if not schedule_id:
        return fail('请选择预约时间', 400)
    if not patient_id:
        return fail('请选择就诊人', 400)
    if not appoint_date:
        return fail('缺少预约日期', 400)
    
    try:
        schedule = Schedule.objects.get(id=schedule_id)
    except Schedule.DoesNotExist:
        return fail('排班不存在', 404)
    
    used_count = Appointment.objects.filter(
        schedule=schedule, 
        appoint_date=appoint_date, 
        status__in=[0, 1]
    ).count()

    if used_count >= schedule.total_count:
        return fail('手慢了，该时段号源已空', 400)
    
    user = request.user
    
    try:
        patient = Patient.objects.get(id=patient_id, user=user)
    except Patient.DoesNotExist:
        return fail('就诊人不存在', 404)
    
    order_id = str(int(time.time() * 1000))
    
    Appointment.objects.create(
        id=order_id,
        user=user,
        patient=patient,
        schedule=schedule,
        appoint_date=appoint_date,  # 保存日期
        patient_name=patient.name,
        patient_phone=encrypt_text(decrypt_text(patient.phone)),
        desc=desc,
    )
    
    return ok({'order_id': order_id}, '预约成功')


@require_GET
@login_check
def get_my_list(request):
    """我的预约列表"""
    user = request.user
    status = request.GET.get('status')
    
    qs = Appointment.objects.filter(user=user).order_by('-create_time')
    if status is not None and status != '':
        qs = qs.filter(status=int(status))
    
    status_map = {0: '待就诊', 1: '已完成', 2: '已取消', 3: '已爽约'}
    time_map = {1: '上午', 2: '下午'}
    
    data = []
    for apt in qs[:50]:
        data.append({
            'order_id': apt.id,
            'doctor_name': apt.schedule.doctor.name,
            'dept_name': apt.schedule.doctor.dept.name,
            'work_date': str(apt.appoint_date) if apt.appoint_date else '', # 使用 appoint_date
            'time_info': f"{apt.appoint_date} {time_map.get(apt.schedule.time_type, '')}", # 使用 appoint_date
            'patient_name': apt.patient_name,
            'status': apt.status,
            'status_text': status_map.get(apt.status, ''),
            'create_time': apt.create_time.strftime('%Y-%m-%d %H:%M'),
        })
    return ok(data)


@csrf_exempt
@require_POST
@login_check
def cancel(request):
    """取消预约"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误', 400)
    
    order_id = body.get('order_id')
    if not order_id:
        return fail('缺少订单号', 400)
    
    user = request.user
    
    try:
        apt = Appointment.objects.get(id=order_id, user=user)
    except Appointment.DoesNotExist:
        return fail('订单不存在', 404)
    
    if apt.status != 0:
        return fail('该订单无法取消', 400)
    
    apt.status = 2
    apt.cancel_reason = body.get('reason', '用户主动取消')
    apt.save()
    
    return ok(msg='取消成功')
