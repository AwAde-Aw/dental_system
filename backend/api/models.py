"""
数据模型
"""
from django.db import models


class User(models.Model):
    """用户表"""
    openid = models.CharField(max_length=64, unique=True)
    nickname = models.CharField(max_length=32, blank=True)
    avatar_url = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=11, blank=True)
    real_name = models.CharField(max_length=32, blank=True)
    register_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'users'


class Clinic(models.Model):
    """门诊表"""
    name = models.CharField(max_length=64)
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    order_num = models.IntegerField(default=0)

    class Meta:
        db_table = 'clinics'


class Department(models.Model):
    """科室表"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=32)
    parent_id = models.IntegerField(default=0) 
    desc = models.TextField(null=True, blank=True)
    icon = models.CharField(max_length=255, null=True, blank=True)
    order_num = models.IntegerField(default=0)

    class Meta:
        db_table = 'departments'


class Doctor(models.Model):
    """医生表"""
    dept = models.ForeignKey(Department, on_delete=models.CASCADE)
    name = models.CharField(max_length=32)
    title = models.CharField(max_length=32)
    avatar = models.CharField(max_length=255, blank=True)
    tags = models.CharField(max_length=128, blank=True)
    good_at = models.TextField(blank=True)
    intro = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_recommend = models.BooleanField(default=False)

    class Meta:
        db_table = 'doctors'


class Schedule(models.Model):
    """排班表(按周模板)"""
    WEEKDAY_CHOICES = [(1, '周一'), (2, '周二'), (3, '周三'), (4, '周四'), (5, '周五'), (6, '周六'), (7, '周日')]
    TIME_CHOICES = [(1, '上午'), (2, '下午')]
    STATUS_CHOICES = [(0, '停诊'), (1, '正常')]
    
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    weekday = models.IntegerField(choices=WEEKDAY_CHOICES) 
    time_type = models.IntegerField(choices=TIME_CHOICES)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    total_count = models.IntegerField(default=10)
    left_count = models.IntegerField(default=10)
    status = models.IntegerField(choices=STATUS_CHOICES, default=1)

    class Meta:
        db_table = 'schedules'


class Patient(models.Model):
    """就诊人表"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=32)
    phone = models.CharField(max_length=11)
    relation = models.CharField(max_length=16)
    medical_id = models.CharField(max_length=32, blank=True)
    clinic = models.ForeignKey(Clinic, on_delete=models.SET_NULL, null=True, blank=True)
    is_default = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'patients'


class Appointment(models.Model):
    """预约订单表"""
    STATUS_CHOICES = [(0, '待就诊'), (1, '已完成'), (2, '已取消'), (3, '已爽约')]
    
    id = models.CharField(max_length=32, primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    patient_name = models.CharField(max_length=32)
    patient_phone = models.CharField(max_length=11)
    desc = models.TextField(blank=True)
    status = models.IntegerField(choices=STATUS_CHOICES, default=0)
    appoint_date = models.DateField(null=True)  # 具体的预约日期
    create_time = models.DateTimeField(auto_now_add=True)
    cancel_reason = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'appointments'


class Comment(models.Model):
    """评价表"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    order = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    score = models.IntegerField()
    content = models.TextField(blank=True)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'comments'


class Consultation(models.Model):
    """在线咨询表"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    reply = models.TextField(blank=True)
    reply_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'consultations'


class Banner(models.Model):
    """轮播图表"""
    img_url = models.CharField(max_length=255)
    link = models.CharField(max_length=255, blank=True, default='')
    order_num = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'banners'


class SiteResource(models.Model):
    """静态资源配置表"""
    scene = models.CharField(max_length=64)
    name = models.CharField(max_length=128)
    resource_type = models.CharField(max_length=16, default='image')
    resource_url = models.CharField(max_length=255)
    poster_url = models.CharField(max_length=255, blank=True)
    target_url = models.CharField(max_length=255, blank=True)
    group_key = models.CharField(max_length=64, blank=True)
    sort_num = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    extra_json = models.TextField(blank=True)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'site_resources'


# ========== 商城模块 ==========

class ProductCategory(models.Model):
    """商品分类表"""
    name = models.CharField(max_length=32)
    parent_id = models.IntegerField(default=0)
    icon = models.CharField(max_length=255, blank=True)
    order_num = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'product_categories'


class Product(models.Model):
    """商品表"""
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE)
    name = models.CharField(max_length=128)
    subtitle = models.CharField(max_length=255, blank=True)
    cover_img = models.CharField(max_length=255, blank=True)
    images = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    sales = models.IntegerField(default=0)
    stock = models.IntegerField(default=999)
    detail = models.TextField(blank=True)
    is_recommend = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'products'


class CartItem(models.Model):
    """购物车表"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cart_items'


class Order(models.Model):
    """订单表"""
    STATUS_CHOICES = [
        (0, '待付款'), 
        (1, '待核销'), 
        (2, '已完成'), 
        (3, '已取消'), 
        (4, '退款/售后')
    ]
    
    id = models.CharField(max_length=32, primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.IntegerField(choices=STATUS_CHOICES, default=0)
    remark = models.CharField(max_length=255, blank=True)
    create_time = models.DateTimeField(auto_now_add=True)
    pay_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'orders'


class OrderItem(models.Model):
    """订单明细表"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    product_name = models.CharField(max_length=128)
    product_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField()

    class Meta:
        db_table = 'order_items'
