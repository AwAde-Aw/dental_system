"""
测试数据填充脚本
"""
import os
import sys
import django
from datetime import date, timedelta
import json
from django.db import connection

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from api.models import Clinic, Department, Doctor, Schedule, User, Patient, Banner, Appointment


def populate():
    print("开始填充测试数据...")
    
    # 1. 门诊
    clinics_data = [
        {'name': '杭州钱塘牙科医院', 'address': '杭州市钱塘区某路123号', 'phone': '0571-88888888'},
        {'name': '杭州西湖口腔门诊', 'address': '杭州市西湖区某街456号', 'phone': '0571-66666666'},
        {'name': '杭州萧山分院', 'address': '杭州市萧山区某大道789号', 'phone': '0571-77777777'},
    ]
    for i, d in enumerate(clinics_data):
        Clinic.objects.get_or_create(name=d['name'], defaults={**d, 'order_num': i})
    print(f"  门诊: {len(clinics_data)} 条")

    # 2. 科室 (二级结构)
    # 一级分类
    adult_dept, _ = Department.objects.get_or_create(name='成人齿科', defaults={'parent_id': 0, 'order_num': 1})
    child_dept, _ = Department.objects.get_or_create(name='儿童齿科', defaults={'parent_id': 0, 'order_num': 2})
    
    # 二级分类 - 成人齿科
    sub_depts_adult = [
        {'name': '洁牙科', 'parent_id': adult_dept.id, 'order_num': 1},
        {'name': '综合全科', 'parent_id': adult_dept.id, 'order_num': 2},
        {'name': '成人正畸科', 'parent_id': adult_dept.id, 'order_num': 3},
        {'name': '种植科', 'parent_id': adult_dept.id, 'order_num': 4},
    ]
    # 二级分类 - 儿童齿科
    sub_depts_child = [
        {'name': '儿童综合科', 'parent_id': child_dept.id, 'order_num': 1},
        {'name': '儿童正畸科', 'parent_id': child_dept.id, 'order_num': 2},
    ]
    
    all_sub_depts = []
    for d in sub_depts_adult + sub_depts_child:
        dept, _ = Department.objects.get_or_create(name=d['name'], defaults=d)
        all_sub_depts.append(dept)
    print(f"  科室: 2个一级 + {len(all_sub_depts)}个二级")

    # 3. 医生 (每个二级科室2-3人)
    doctors_data = [
        # 洁牙科
        {'name': '程晓雪', 'title': '执业医师', 'dept': all_sub_depts[0], 'tags': '热情温柔,专业细致', 'price': 50},
        {'name': '阮棋隽', 'title': '执业医师', 'dept': all_sub_depts[0], 'tags': '耐心负责', 'price': 50},
        # 综合全科
        {'name': '吴美生', 'title': '副院长、主治医师', 'dept': all_sub_depts[1], 'tags': '经验丰富,微创治疗', 'price': 80, 'is_recommend': True},
        {'name': '赵晓艳', 'title': '主治医师', 'dept': all_sub_depts[1], 'tags': '细致耐心', 'price': 60},
        # 成人正畸科
        {'name': '章一帆', 'title': '副主任医师', 'dept': all_sub_depts[2], 'tags': '隐形矫正,舌侧矫正', 'price': 100, 'is_recommend': True},
        {'name': '陈志娟', 'title': '主治医师', 'dept': all_sub_depts[2], 'tags': '儿童早矫,青少年矫正', 'price': 80},
        # 种植科
        {'name': '吴刘茜', 'title': '主任医师', 'dept': all_sub_depts[3], 'tags': '微创种植,即刻种植', 'price': 150, 'is_recommend': True},
        {'name': '刘汉卿', 'title': '副主任医师', 'dept': all_sub_depts[3], 'tags': '复杂种植', 'price': 120},
        # 儿童综合科
        {'name': '王小敏', 'title': '主治医师', 'dept': all_sub_depts[4], 'tags': '儿童舒适化,无痛治疗', 'price': 60},
        {'name': '李芳芳', 'title': '执业医师', 'dept': all_sub_depts[4], 'tags': '亲和力强', 'price': 50},
        # 儿童正畸科
        {'name': '张明珠', 'title': '主治医师', 'dept': all_sub_depts[5], 'tags': '早期矫治,生长发育', 'price': 80},
        {'name': '周婷婷', 'title': '执业医师', 'dept': all_sub_depts[5], 'tags': 'MRC矫治', 'price': 70},
    ]
    docs = []
    for d in doctors_data:
        doc, _ = Doctor.objects.get_or_create(
            name=d['name'],
            defaults={
                'dept': d['dept'],
                'title': d['title'],
                'tags': d.get('tags', ''),
                'price': d['price'],
                'is_recommend': d.get('is_recommend', False),
                'good_at': f"擅长{d['dept'].name}相关诊疗",
                'avatar': '/static/images/doc_placeholder.png',
            }
        )
        docs.append(doc)
    print(f"  医生: {len(doctors_data)} 条")

    # 4. 排班 (按周模板，每位医生随机几天有班)
    import random
    count = 0
    for doc in docs:
        # 随机选择几天有班（3-5天）
        work_days = random.sample(range(1, 8), random.randint(3, 5))
        for weekday in work_days:
            for time_type in [1, 2]:  # 上午、下午
                Schedule.objects.get_or_create(
                    doctor=doc,
                    weekday=weekday,
                    time_type=time_type,
                    defaults={'total_count': 10, 'left_count': 10, 'status': 1}
                )
                count += 1
    print(f"  排班: {count} 条")


    # 5. 测试用户
    user, _ = User.objects.get_or_create(
        openid='test_user_001',
        defaults={'nickname': '测试用户', 'phone': '13800138000'}
    )
    print(f"  用户: 1 条")

    # 6. 测试就诊人
    clinic = Clinic.objects.first()
    Patient.objects.get_or_create(
        user=user,
        name='张三',
        defaults={
            'phone': '13800138000',
            'relation': '本人',
            'medical_id': 'L10001',
            'clinic': clinic,
            'is_default': True,
        }
    )
    Patient.objects.get_or_create(
        user=user,
        name='张小三',
        defaults={
            'phone': '13800138001',
            'relation': '子女',
            'medical_id': 'L10002',
            'clinic': clinic,
            'is_default': False,
        }
    )
    print(f"  就诊人: 2 条")

    # 7. 轮播图
    banners_data = [
        {'img_url': '/static/images/banners/banner1.png', 'order_num': 1},
        {'img_url': '/static/images/banners/banner2.png', 'order_num': 2},
        {'img_url': '/static/images/banners/banner3.png', 'order_num': 3},
    ]
    for d in banners_data:
        Banner.objects.get_or_create(img_url=d['img_url'], defaults=d)
    print(f"  轮播图: {len(banners_data)} 条")

    # 7.5 静态资源配置（首页近期动态 + 医院简介）
    resources_data = [
        {
            'scene': 'home_recent_video',
            'name': '首页近期动态视频',
            'resource_type': 'video',
            'resource_url': '/static/videos/intro.mp4',
            'poster_url': '/static/images/video_poster.jpg',
            'group_key': 'home',
            'sort_num': 1,
            'extra_json': {}
        },
        {
            'scene': 'intro_top_video',
            'name': '医院简介顶部视频',
            'resource_type': 'video',
            'resource_url': '/static/videos/intro.mp4',
            'poster_url': '/static/images/intro_poster.jpg',
            'group_key': 'intro_video',
            'sort_num': 1,
            'extra_json': {}
        },
        {
            'scene': 'intro_doctor_team',
            'name': '吴刘茜卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctor_card_1.jpg',
            'group_key': 'doctor_team',
            'sort_num': 1,
            'extra_json': {'detail_url': '/static/images/intro/doctor_detail_1.jpg'}
        },
        {
            'scene': 'intro_doctor_team',
            'name': '章一帆卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctor_card_2.jpg',
            'group_key': 'doctor_team',
            'sort_num': 2,
            'extra_json': {'detail_url': '/static/images/intro/doctor_detail_2.jpg'}
        },
        {
            'scene': 'intro_honor',
            'name': '医院荣誉图1',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/honor_1.jpg',
            'group_key': 'honor',
            'sort_num': 1,
            'extra_json': {}
        },
        {
            'scene': 'intro_honor',
            'name': '医院荣誉图2',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/honor_2.jpg',
            'group_key': 'honor',
            'sort_num': 2,
            'extra_json': {}
        },
        {
            'scene': 'intro_group',
            'name': '集团简介主图',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/group_intro.jpg',
            'group_key': 'group_intro',
            'sort_num': 1,
            'extra_json': {}
        },
    ]

    with connection.cursor() as cursor:
        for item in resources_data:
            cursor.execute(
                """
                SELECT id FROM site_resources
                WHERE scene=%s AND name=%s
                LIMIT 1
                """,
                [item['scene'], item['name']]
            )
            exists = cursor.fetchone()
            if exists:
                cursor.execute(
                    """
                    UPDATE site_resources
                    SET resource_type=%s, resource_url=%s, poster_url=%s,
                        group_key=%s, sort_num=%s, is_active=1, extra_json=%s
                    WHERE id=%s
                    """,
                    [
                        item['resource_type'],
                        item['resource_url'],
                        item.get('poster_url'),
                        item.get('group_key'),
                        item.get('sort_num', 0),
                        json.dumps(item.get('extra_json', {}), ensure_ascii=False),
                        exists[0]
                    ]
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO site_resources
                    (scene, name, resource_type, resource_url, poster_url, target_url,
                     group_key, sort_num, is_active, extra_json, create_time, update_time)
                    VALUES (%s, %s, %s, %s, %s, NULL, %s, %s, 1, %s, NOW(), NOW())
                    """,
                    [
                        item['scene'],
                        item['name'],
                        item['resource_type'],
                        item['resource_url'],
                        item.get('poster_url'),
                        item.get('group_key'),
                        item.get('sort_num', 0),
                        json.dumps(item.get('extra_json', {}), ensure_ascii=False),
                    ]
                )
    print(f"  静态资源配置: {len(resources_data)} 条")

    # 8. 商品分类
    from api.models import ProductCategory, Product
    
    # 一级分类
    cat_adult, _ = ProductCategory.objects.get_or_create(name='成人', defaults={'parent_id': 0, 'order_num': 1})
    cat_child, _ = ProductCategory.objects.get_or_create(name='儿童', defaults={'parent_id': 0, 'order_num': 2})
    cat_ortho, _ = ProductCategory.objects.get_or_create(name='矫正', defaults={'parent_id': 0, 'order_num': 3})
    cat_white, _ = ProductCategory.objects.get_or_create(name='美白', defaults={'parent_id': 0, 'order_num': 4})
    cat_implant, _ = ProductCategory.objects.get_or_create(name='种植牙', defaults={'parent_id': 0, 'order_num': 5})
    cat_veneer, _ = ProductCategory.objects.get_or_create(name='贴面', defaults={'parent_id': 0, 'order_num': 6})
    cat_comfort, _ = ProductCategory.objects.get_or_create(name='舒适化', defaults={'parent_id': 0, 'order_num': 7})
    print(f"  商品分类: 5 条一级分类")

    # 9. 预约订单 (样本数据)
    try:
        schedule = Schedule.objects.filter(total_count__gt=0).first()
        patient = Patient.objects.all().first()
        if schedule and patient:
            from datetime import date, timedelta
            appoint_date = date.today() + timedelta(days=1)
            Appointment.objects.get_or_create(
                id='SAMPLE_ORDER_001',
                defaults={
                    'user': user,
                    'patient': patient,
                    'schedule': schedule,
                    'appoint_date': appoint_date,
                    'patient_name': patient.name,
                    'patient_phone': patient.phone,
                    'desc': '牙齿有点痛，想检查一下',
                    'status': 0
                }
            )
            print(f"  预约订单: 1 条 (样本)")
    except Exception as e:
        print(f"  预约订单生成失败: {e}")

    print("\n✅ 测试数据填充完成!")

    print(f"  商品分类: 7 条一级分类")

    # 9. 商品
    # 二级分类
    # (1) 成人下
    sub_clean, _ = ProductCategory.objects.get_or_create(name='洁牙', parent_id=cat_adult.id, defaults={'order_num': 1})
    sub_check, _ = ProductCategory.objects.get_or_create(name='检查', parent_id=cat_adult.id, defaults={'order_num': 2})
    sub_extract, _ = ProductCategory.objects.get_or_create(name='拔牙', parent_id=cat_adult.id, defaults={'order_num': 3})
    sub_fill, _ = ProductCategory.objects.get_or_create(name='补牙', parent_id=cat_adult.id, defaults={'order_num': 4})
    
    # (2) 儿童下
    sub_check_child, _ = ProductCategory.objects.get_or_create(name='检查', parent_id=cat_child.id, defaults={'order_num': 1})
    sub_fill_child, _ = ProductCategory.objects.get_or_create(name='补牙', parent_id=cat_child.id, defaults={'order_num': 2})
    sub_extract_child, _ = ProductCategory.objects.get_or_create(name='拔牙', parent_id=cat_child.id, defaults={'order_num': 3})
    sub_fluoride_child, _ = ProductCategory.objects.get_or_create(name='涂氟', parent_id=cat_child.id, defaults={'order_num': 4})
    sub_sealant_child, _ = ProductCategory.objects.get_or_create(name='窝沟封闭', parent_id=cat_child.id, defaults={'order_num': 5})
    sub_clean_child, _ = ProductCategory.objects.get_or_create(name='清洁', parent_id=cat_child.id, defaults={'order_num': 6})

    # (3) 其他分类下
    ProductCategory.objects.get_or_create(name='正畸', parent_id=cat_ortho.id, defaults={'order_num': 1})
    ProductCategory.objects.get_or_create(name='冷光美白', parent_id=cat_white.id, defaults={'order_num': 1})
    ProductCategory.objects.get_or_create(name='全瓷贴面', parent_id=cat_veneer.id, defaults={'order_num': 1})
    ProductCategory.objects.get_or_create(name='笑氧', parent_id=cat_comfort.id, defaults={'order_num': 1})
    ProductCategory.objects.get_or_create(name='种植牙', parent_id=cat_implant.id, defaults={'order_num': 1})

    # 添加儿童套餐商品 (样本)
    Product.objects.get_or_create(
        name='儿童口腔基础检查套餐',
        defaults={
            'category': sub_check_child,
            'subtitle': '预防龋齿',
            'price': 9.9,
            'original_price': 60,
            'cover_img': '/static/images/products/child_check.jpg',
            'is_recommend': False
        }
    )

    print(f"  商品分类: 二级分类填充完成")

    # 9. 商品
    products_data = [
        {'category': sub_clean, 'name': '【节假日通用】成人超声波洁牙', 'subtitle': '洁牙+抛光', 'price': 154, 'original_price': 458, 'is_recommend': True, 'cover_img': '/static/images/products/clean1.jpg'},
        {'category': sub_clean, 'name': '【限工作日】超声波洁牙（首单专享）', 'subtitle': '洁牙+抛光', 'price': 113, 'original_price': 457.8, 'is_recommend': True, 'cover_img': '/static/images/products/clean2.jpg'},
        {'category': sub_clean, 'name': '【节假日通用】成人超声波洁牙+喷砂', 'subtitle': '深度护理', 'price': 398, 'original_price': 757.8, 'is_recommend': True, 'cover_img': '/static/images/products/clean3.jpg'},
        {'category': cat_child, 'name': '儿童窝沟封闭｜美国3M材料（4颗）', 'subtitle': '预防龋齿', 'price': 389, 'original_price': 600, 'is_recommend': True, 'cover_img': '/static/images/products/child1.jpg'},
        {'category': sub_check, 'name': '口腔全面检查', 'subtitle': '专业口腔检查', 'price': 9.9, 'original_price': 100, 'is_recommend': False, 'cover_img': '/static/images/products/check1.jpg'},
        {'category': sub_fill, 'name': '进口树脂补牙（单颗）', 'subtitle': '3M树脂材料', 'price': 280, 'original_price': 400, 'is_recommend': False, 'cover_img': '/static/images/products/fill1.jpg'},
        {'category': cat_ortho, 'name': '隐形矫正咨询+方案设计', 'subtitle': '专家一对一', 'price': 0, 'original_price': 500, 'is_recommend': False, 'cover_img': '/static/images/products/ortho1.jpg'},
        {'category': cat_white, 'name': '冷光美白', 'subtitle': '即刻亮白', 'price': 1280, 'original_price': 2000, 'is_recommend': False, 'cover_img': '/static/images/products/white1.jpg'},
    ]
    for p in products_data:
        Product.objects.get_or_create(
            name=p['name'],
            defaults={
                'category': p['category'],
                'subtitle': p['subtitle'],
                'price': p['price'],
                'original_price': p['original_price'],
                'is_recommend': p['is_recommend'],
                'cover_img': p['cover_img'],
                'is_active': True
            }
        )
    print(f"  商品: {len(products_data)} 条")

    print("\n✅ 测试数据填充完成!")


if __name__ == '__main__':
    populate()
