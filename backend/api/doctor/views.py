"""
医生模块视图
"""
from django.views.decorators.http import require_GET
from api.utils import ok, fail
from api.models import Doctor, Schedule


@require_GET
def get_list(request):
    """获取医生列表"""
    dept_id = request.GET.get('dept_id')
    
    doctors = Doctor.objects.all()
    if dept_id:
        doctors = doctors.filter(dept_id=dept_id)
    
    data = []
    for doc in doctors:
        data.append({
            'id': doc.id,
            'name': doc.name,
            'title': doc.title,
            'dept_name': doc.dept.name if doc.dept else '',
            'good_at': doc.good_at,
            'avatar': doc.avatar,
            'price': float(doc.price),
            'tags': doc.tags,
            'is_recommend': doc.is_recommend
        })
    return ok(data)


@require_GET
def get_detail(request):
    """获取医生详情"""
    doctor_id = request.GET.get('id')
    if not doctor_id:
        return fail('缺少医生ID')
    
    try:
        doc = Doctor.objects.get(id=doctor_id)
    except Doctor.DoesNotExist:
        return fail('医生不存在')
    
    data = {
        'id': doc.id,
        'name': doc.name,
        'title': doc.title,
        'dept_name': doc.dept.name if doc.dept else '',
        'good_at': doc.good_at,
        'intro': doc.intro,
        'avatar': doc.avatar,
        'price': float(doc.price),
        'tags': doc.tags
    }
    return ok(data)


@require_GET
def get_schedule(request):
    """获取医生未来7天的排班"""
    doctor_id = request.GET.get('doctor_id')
    if not doctor_id:
        return fail('缺少医生ID')
    
    from datetime import date, timedelta
    from api.models import Appointment

    today = date.today()
    data = []
    
    weekday_map = {1: '周一', 2: '周二', 3: '周三', 4: '周四', 5: '周五', 6: '周六', 7: '周日'}
    time_type_map = {1: '上午', 2: '下午'}
    
    # 遍历未来7天
    for i in range(7):
        current_date = today + timedelta(days=i)
        weekday = current_date.isoweekday()
        
        # 查找当天的排班模板
        schedules = Schedule.objects.filter(doctor_id=doctor_id, weekday=weekday, status=1).order_by('time_type')
        
        day_schedules_list = []
        for s in schedules:
            used_count = Appointment.objects.filter(
                schedule=s, 
                appoint_date=current_date, 
                status__in=[0, 1]
            ).count()
            
            real_left = s.total_count - used_count
            if real_left < 0:
                real_left = 0
                
            day_schedules_list.append({
                'id': s.id,
                'weekday': s.weekday,
                'time_type': s.time_type,
                'time_type_text': time_type_map.get(s.time_type, ''),
                'total_count': s.total_count,
                'left_count': real_left,
                'status': s.status
            })
            
        # 只有当天有排班才加入返回列表
        if day_schedules_list:
            data.append({
                'date': str(current_date),
                'weekday': weekday,
                'weekday_text': weekday_map.get(weekday, ''),
                'is_today': i == 0,
                'is_tomorrow': i == 1,
                'schedules': day_schedules_list
            })
            
    return ok(data)
