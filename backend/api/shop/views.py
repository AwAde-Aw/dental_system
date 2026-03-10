"""
商城模块视图
"""
import json
import uuid
from datetime import datetime
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt
from api.utils import ok, fail
from api.models import ProductCategory, Product, CartItem, Order, OrderItem, User, Patient
from api.security import decrypt_text


@require_GET
def get_categories(request):
    """获取商品分类列表"""
    categories = ProductCategory.objects.filter(is_active=True).order_by('order_num')
    data = []
    for cat in categories:
        data.append({
            'id': cat.id,
            'name': cat.name,
            'parent_id': cat.parent_id,
            'icon': cat.icon
        })
    return ok(data)


@require_GET
def get_products(request):
    """获取商品列表"""
    category_id = request.GET.get('category_id')
    keyword = request.GET.get('keyword', '')
    
    products = Product.objects.filter(is_active=True)
    if category_id:
        products = products.filter(category_id=category_id)
    if keyword:
        products = products.filter(name__icontains=keyword)
    
    products = products.order_by('-sales', '-id')[:50]
    
    data = []
    for p in products:
        data.append({
            'id': p.id,
            'name': p.name,
            'subtitle': p.subtitle,
            'cover_img': p.cover_img,
            'price': float(p.price),
            'original_price': float(p.original_price) if p.original_price else None,
            'sales': p.sales
        })
    return ok(data)


@require_GET
def get_product_detail(request, product_id):
    """获取商品详情"""
    try:
        p = Product.objects.get(id=product_id, is_active=True)
    except Product.DoesNotExist:
        return fail('商品不存在')
    
    images = json.loads(p.images) if p.images else []
    
    data = {
        'id': p.id,
        'name': p.name,
        'subtitle': p.subtitle,
        'cover_img': p.cover_img,
        'images': images,
        'price': float(p.price),
        'original_price': float(p.original_price) if p.original_price else None,
        'sales': p.sales,
        'stock': p.stock,
        'detail': p.detail,
        'category_name': p.category.name
    }
    return ok(data)


@require_GET
def get_recommend_products(request):
    """获取推荐商品"""
    products = Product.objects.filter(is_active=True, is_recommend=True).order_by('-sales')[:10]
    data = []
    for p in products:
        data.append({
            'id': p.id,
            'name': p.name,
            'subtitle': p.subtitle,
            'cover_img': p.cover_img,
            'price': float(p.price),
            'original_price': float(p.original_price) if p.original_price else None,
            'sales': p.sales
        })
    return ok(data)


@require_GET
def get_cart(request):
    """获取购物车列表"""
    openid = request.GET.get('openid')
    if not openid:
        return fail('缺少 openid')
    
    try:
        user = User.objects.get(openid=openid)
    except User.DoesNotExist:
        return fail('用户不存在')
    
    items = CartItem.objects.filter(user=user).select_related('product')
    data = []
    for item in items:
        p = item.product
        data.append({
            'id': item.id,
            'product_id': p.id,
            'name': p.name,
            'cover_img': p.cover_img,
            'price': float(p.price),
            'quantity': item.quantity,
            'stock': p.stock
        })
    return ok(data)


@csrf_exempt
@require_POST
def add_to_cart(request):
    """添加到购物车"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误')
    
    openid = body.get('openid')
    product_id = body.get('product_id')
    quantity = body.get('quantity', 1)
    
    if not openid or not product_id:
        return fail('参数不完整')
    
    try:
        user = User.objects.get(openid=openid)
        product = Product.objects.get(id=product_id, is_active=True)
    except (User.DoesNotExist, Product.DoesNotExist):
        return fail('用户或商品不存在')
    
    # 检查是否已在购物车
    cart_item, created = CartItem.objects.get_or_create(
        user=user, product=product,
        defaults={'quantity': quantity}
    )
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    return ok({'message': '添加成功'})


@csrf_exempt
@require_POST
def update_cart(request):
    """更新购物车数量"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误')
    
    cart_id = body.get('cart_id')
    quantity = body.get('quantity')
    
    if not cart_id or quantity is None:
        return fail('参数不完整')
    
    try:
        item = CartItem.objects.get(id=cart_id)
        item.quantity = quantity
        item.save()
    except CartItem.DoesNotExist:
        return fail('购物车项不存在')
    
    return ok({'message': '更新成功'})


@csrf_exempt
@require_POST
def remove_from_cart(request):
    """从购物车移除"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误')
    
    cart_id = body.get('cart_id')
    if not cart_id:
        return fail('参数不完整')
    
    CartItem.objects.filter(id=cart_id).delete()
    return ok({'message': '删除成功'})


@csrf_exempt
@require_POST
def submit_order(request):
    """提交订单"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误')
    
    openid = body.get('openid')
    patient_id = body.get('patient_id')
    cart_ids = body.get('cart_ids', [])
    remark = body.get('remark', '')
    
    if not openid or not patient_id or not cart_ids:
        return fail('参数不完整')
    
    try:
        user = User.objects.get(openid=openid)
        patient = Patient.objects.get(id=patient_id, user=user)
    except (User.DoesNotExist, Patient.DoesNotExist):
        return fail('用户或就诊人不存在')
    
    # 获取购物车项
    cart_items = CartItem.objects.filter(id__in=cart_ids, user=user).select_related('product')
    if not cart_items.exists():
        return fail('购物车为空')
    
    # 计算总金额
    total_amount = sum(item.product.price * item.quantity for item in cart_items)
    
    # 生成订单号
    order_id = datetime.now().strftime('%Y%m%d%H%M%S') + uuid.uuid4().hex[:8].upper()
    
    # 创建订单
    order = Order.objects.create(
        id=order_id,
        user=user,
        patient=patient,
        total_amount=total_amount,
        remark=remark
    )
    
    # 创建订单明细
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            product_name=item.product.name,
            product_price=item.product.price,
            quantity=item.quantity
        )
        # 更新销量
        item.product.sales += item.quantity
        item.product.save()
    
    # 清空购物车
    cart_items.delete()
    
    return ok({'order_id': order_id, 'total_amount': float(total_amount)})


@require_GET
def get_orders(request):
    """获取我的订单列表"""
    openid = request.GET.get('openid')
    status = request.GET.get('status')
    
    if not openid:
        return fail('缺少 openid')
    
    try:
        user = User.objects.get(openid=openid)
    except User.DoesNotExist:
        return fail('用户不存在')
    
    orders = Order.objects.filter(user=user).order_by('-create_time')
    if status is not None:
        orders = orders.filter(status=int(status))
    
    data = []
    for order in orders:
        items = OrderItem.objects.filter(order=order)
        data.append({
            'id': order.id,
            'total_amount': float(order.total_amount),
            'status': order.status,
            'status_text': dict(Order.STATUS_CHOICES).get(order.status),
            'create_time': order.create_time.strftime('%Y-%m-%d %H:%M'),
            'item_count': items.count(),
            'first_item_name': items.first().product_name if items.exists() else ''
        })
    return ok(data)


@require_GET
def get_order_detail(request, order_id):
    """获取订单详情"""
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return fail('订单不存在')
    
    items = OrderItem.objects.filter(order=order).select_related('product')
    items_data = []
    for item in items:
        items_data.append({
            'product_id': item.product_id,
            'product_name': item.product_name,
            'product_price': float(item.product_price),
            'quantity': item.quantity,
            'cover_img': item.product.cover_img
        })
    
    data = {
        'id': order.id,
        'total_amount': float(order.total_amount),
        'status': order.status,
        'status_text': dict(Order.STATUS_CHOICES).get(order.status),
        'remark': order.remark,
        'create_time': order.create_time.strftime('%Y-%m-%d %H:%M:%S'),
        'patient_name': order.patient.name,
        'patient_phone': decrypt_text(order.patient.phone),
        'items': items_data
    }
    return ok(data)


@csrf_exempt
@require_POST
def cancel_order(request):
    """取消订单"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误')
    
    order_id = body.get('order_id')
    if not order_id:
        return fail('参数不完整')
    
    try:
        order = Order.objects.get(id=order_id)
        if order.status != 0:
            return fail('只能取消待付款订单')
        order.status = 3
        order.save()
    except Order.DoesNotExist:
        return fail('订单不存在')
    
    return ok({'message': '取消成功'})


@csrf_exempt
@require_POST
def admin_update_status(request):
    """管理员修改订单状态(测试用)"""
    try:
        body = json.loads(request.body)
    except:
        return fail('参数错误')
    
    order_id = body.get('order_id')
    status = body.get('status')
    
    if not order_id or status is None:
        return fail('参数不完整')
    
    try:
        order = Order.objects.get(id=order_id)
        order.status = int(status)
        order.save()
    except Order.DoesNotExist:
        return fail('订单不存在')
    
    return ok({'message': '状态更新成功'})
