"""
门诊模块视图
"""
from django.views.decorators.http import require_GET
from api.utils import ok, fail
from api.models import Clinic


@require_GET
def get_list(request):
    """获取门诊列表"""
    clinics = Clinic.objects.all().order_by('order_num')
    data = [{'id': c.id, 'name': c.name, 'address': c.address} for c in clinics]
    return ok(data)
