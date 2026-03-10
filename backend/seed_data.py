"""
测试数据填充脚本
"""
import os
import sys
import django
import json
from django.db import connection

# 数据库连接配置：按需修改这里即可，不必再改 config/env.py
DB_CONFIG = {
    'MYSQL_HOST': '127.0.0.1',
    'MYSQL_PORT': 3306,
    'MYSQL_USER': 'root',
    'MYSQL_PASSWORD': '',
    'MYSQL_DATABASE': 'dental_appointment',
}


def setup_django():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_dir)
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

    # 在 Django 加载 settings 前，覆盖项目默认数据库配置
    from config import env as env_config
    env_config.MYSQL_HOST = os.getenv('SEED_MYSQL_HOST', DB_CONFIG['MYSQL_HOST'])
    env_config.MYSQL_PORT = int(os.getenv('SEED_MYSQL_PORT', str(DB_CONFIG['MYSQL_PORT'])))
    env_config.MYSQL_USER = os.getenv('SEED_MYSQL_USER', DB_CONFIG['MYSQL_USER'])
    env_config.MYSQL_PASSWORD = os.getenv('SEED_MYSQL_PASSWORD', DB_CONFIG['MYSQL_PASSWORD'])
    env_config.MYSQL_DATABASE = os.getenv('SEED_MYSQL_DATABASE', DB_CONFIG['MYSQL_DATABASE'])

    django.setup()


setup_django()

from api.models import Clinic, Department, Doctor, Schedule, Banner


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

    # 3. 医生（从你提供的17位中选12位）
    doctors_data = [
        # 洁牙科
        {'name': '程晓雪', 'title': '执业医师', 'dept': all_sub_depts[0], 'tags': '综合科,细致沟通', 'price': 50},
        {'name': '阮棋隽', 'title': '执业医师', 'dept': all_sub_depts[0], 'tags': '综合科,耐心负责', 'price': 50},
        # 综合全科
        {'name': '吴美生', 'title': '主治医师', 'dept': all_sub_depts[1], 'tags': '学术副院长,综合科', 'price': 80, 'is_recommend': True},
        {'name': '刘智', 'title': '主治医师', 'dept': all_sub_depts[1], 'tags': '综合科,临床经验', 'price': 70},
        # 成人正畸科
        {'name': '章一帆', 'title': '执业医师', 'dept': all_sub_depts[2], 'tags': '正畸科,运营院长', 'price': 100, 'is_recommend': True},
        {'name': '洪金琦', 'title': '主治医师', 'dept': all_sub_depts[2], 'tags': '正畸科,方案设计', 'price': 90},
        # 种植科
        {'name': '刘汉卿', 'title': '主治医师', 'dept': all_sub_depts[3], 'tags': '种植科主任,种植修复', 'price': 130, 'is_recommend': True},
        {'name': '周益锋', 'title': '主治医师', 'dept': all_sub_depts[3], 'tags': '种植科,微创种植', 'price': 120},
        # 儿童综合科
        {'name': '陈志娟', 'title': '主治医师', 'dept': all_sub_depts[4], 'tags': '副院长,儿童口腔科主任', 'price': 90, 'is_recommend': True},
        {'name': '赵晓艳', 'title': '主治医师', 'dept': all_sub_depts[4], 'tags': '综合科,细致耐心', 'price': 70},
        # 儿童正畸科
        {'name': '吴刘茜', 'title': '主治医师', 'dept': all_sub_depts[5], 'tags': '院长,儿童口腔院区院长', 'price': 150, 'is_recommend': True},
        {'name': '邢生伟', 'title': '执业医师', 'dept': all_sub_depts[5], 'tags': '综合科,规范诊疗', 'price': 60},
    ]
    docs = []
    for d in doctors_data:
        doc, _ = Doctor.objects.update_or_create(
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


    # 5. 轮播图
    banners_data = [
        {'img_url': '/static/images/banners/banner1.png', 'order_num': 1},
        {'img_url': '/static/images/banners/banner2.png', 'order_num': 2},
        {'img_url': '/static/images/banners/banner3.png', 'order_num': 3},
    ]
    for d in banners_data:
        Banner.objects.get_or_create(img_url=d['img_url'], defaults=d)
    print(f"  轮播图: {len(banners_data)} 条")

    # 6. 静态资源配置（首页近期动态 + 医院简介）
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
            'resource_url': '/static/images/intro/doctors/wu_liuqian.jpg',
            'group_key': 'doctor_team',
            'sort_num': 1,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/wu_liuqian.jpg',
                'poster_url': '/static/images/intro/doctors/wu_liuqian_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '章一帆卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/zhang_yifan.jpg',
            'group_key': 'doctor_team',
            'sort_num': 2,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/zhang_yifan.jpg',
                'poster_url': '/static/images/intro/doctors/zhang_yifan_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '陈志娟卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/chen_zhijuan.jpg',
            'group_key': 'doctor_team',
            'sort_num': 3,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/chen_zhijuan.jpg',
                'poster_url': '/static/images/intro/doctors/chen_zhijuan_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '吴美生卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/wu_meisheng.jpg',
            'group_key': 'doctor_team',
            'sort_num': 4,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/wu_meisheng.jpg',
                'poster_url': '/static/images/intro/doctors/wu_meisheng_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '洪金琦卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/hong_jinqi.jpg',
            'group_key': 'doctor_team',
            'sort_num': 5,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/hong_jinqi.jpg',
                'poster_url': '/static/images/intro/doctors/hong_jinqi_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '刘智卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/liu_zhi.jpg',
            'group_key': 'doctor_team',
            'sort_num': 6,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/liu_zhi.jpg',
                'poster_url': '/static/images/intro/doctors/liu_zhi_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '刘汉卿卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/liu_hanqing.jpg',
            'group_key': 'doctor_team',
            'sort_num': 7,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/liu_hanqing.jpg',
                'poster_url': '/static/images/intro/doctors/liu_hanqing_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '周益锋卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/zhou_yifeng.jpg',
            'group_key': 'doctor_team',
            'sort_num': 8,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/zhou_yifeng.jpg',
                'poster_url': '/static/images/intro/doctors/zhou_yifeng_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '赵晓艳卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/zhao_xiaoyan.jpg',
            'group_key': 'doctor_team',
            'sort_num': 9,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/zhao_xiaoyan.jpg',
                'poster_url': '/static/images/intro/doctors/zhao_xiaoyan_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '邢生伟卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/xing_shengwei.jpg',
            'group_key': 'doctor_team',
            'sort_num': 10,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/xing_shengwei.jpg',
                'poster_url': '/static/images/intro/doctors/xing_shengwei_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '阮棋隽卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/ruan_qijun.jpg',
            'group_key': 'doctor_team',
            'sort_num': 11,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/ruan_qijun.jpg',
                'poster_url': '/static/images/intro/doctors/ruan_qijun_poster.jpg'
            }
        },
        {
            'scene': 'intro_doctor_team',
            'name': '程晓雪卡片',
            'resource_type': 'image',
            'resource_url': '/static/images/intro/doctors/cheng_xiaoxue.jpg',
            'group_key': 'doctor_team',
            'sort_num': 12,
            'extra_json': {
                'detail_url': '/static/images/intro/doctors/cheng_xiaoxue.jpg',
                'poster_url': '/static/images/intro/doctors/cheng_xiaoxue_poster.jpg'
            }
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

    # 7. 商品分类
    from api.models import ProductCategory, Product

    def ensure_category(name, parent_id, order_num):
        category = ProductCategory.objects.filter(
            name=name,
            parent_id=parent_id
        ).order_by('id').first()
        if category:
            update_fields = []
            if category.order_num != order_num:
                category.order_num = order_num
                update_fields.append('order_num')
            if not category.is_active:
                category.is_active = True
                update_fields.append('is_active')
            if update_fields:
                category.save(update_fields=update_fields)
            return category
        return ProductCategory.objects.create(
            name=name,
            parent_id=parent_id,
            order_num=order_num,
            is_active=True
        )
    
    # 一级分类
    cat_adult = ensure_category('成人', 0, 1)
    cat_child = ensure_category('儿童', 0, 2)
    cat_ortho = ensure_category('矫正', 0, 3)
    cat_white = ensure_category('美白', 0, 4)
    cat_implant = ensure_category('种植牙', 0, 5)
    cat_veneer = ensure_category('贴面', 0, 6)
    cat_comfort = ensure_category('舒适化', 0, 7)
    print(f"  商品分类: 7 条一级分类")

    # 8. 商品
    # 二级分类
    # (1) 成人下
    sub_clean = ensure_category('洁牙', cat_adult.id, 1)
    sub_check = ensure_category('检查', cat_adult.id, 2)
    sub_extract = ensure_category('拔牙', cat_adult.id, 3)
    sub_fill = ensure_category('补牙', cat_adult.id, 4)
    
    # (2) 儿童下
    sub_check_child = ensure_category('检查', cat_child.id, 1)
    sub_fill_child = ensure_category('补牙', cat_child.id, 2)
    sub_extract_child = ensure_category('拔牙', cat_child.id, 3)
    sub_fluoride_child = ensure_category('涂氟', cat_child.id, 4)
    sub_sealant_child = ensure_category('窝沟封闭', cat_child.id, 5)
    sub_clean_child = ensure_category('清洁', cat_child.id, 6)

    # (3) 其他分类下
    sub_ortho = ensure_category('正畸', cat_ortho.id, 1)
    sub_white = ensure_category('冷光美白', cat_white.id, 1)
    sub_veneer = ensure_category('全瓷贴面', cat_veneer.id, 1)
    sub_comfort = ensure_category('笑氧', cat_comfort.id, 1)
    sub_implant = ensure_category('种植牙', cat_implant.id, 1)

    print(f"  商品分类: 二级分类填充完成")

    # 8. 商品
    products_data = [
        # 成人 - 洁牙
        {'category': sub_clean, 'name': '【限工作日】超声波洁牙（首单专享）', 'subtitle': '洁牙', 'price': 113, 'original_price': 457.8, 'is_recommend': True, 'cover_img': '/static/images/products/clean1.jpg'},
        {'category': sub_clean, 'name': '【节假日通用】成人超声波洁牙+喷砂', 'subtitle': '洁牙+喷砂', 'price': 398, 'original_price': 757.8, 'is_recommend': True, 'cover_img': '/static/images/products/clean2.jpg'},
        {'category': sub_clean, 'name': '【限工作日】洁牙丨成人超声波洁牙（不含验血）', 'subtitle': '成人洁牙', 'price': 76, 'original_price': 360, 'is_recommend': False, 'cover_img': '/static/images/products/clean3.jpg'},
        {'category': sub_clean, 'name': '【节假日通用】成人超声波洁牙', 'subtitle': '洁牙', 'price': 154, 'original_price': 457.8, 'is_recommend': True, 'cover_img': '/static/images/products/clean4.jpg'},

        # 成人 - 检查
        {'category': sub_check, 'name': '验血【血常规+传染病四项+凝血功能】', 'subtitle': '术前检查', 'price': 108, 'original_price': 160.3, 'is_recommend': False, 'cover_img': '/static/images/products/check1.jpg'},
        {'category': sub_check, 'name': '智齿肿胀牙痛消炎套餐丨检查+拍片+治疗', 'subtitle': '检查+拍片+治疗', 'price': 45, 'original_price': 70, 'is_recommend': True, 'cover_img': '/static/images/products/check2.jpg'},
        {'category': sub_check, 'name': '成人口腔检查套餐', 'subtitle': '口腔全面检查', 'price': 9.9, 'original_price': 60, 'is_recommend': True, 'cover_img': '/static/images/products/check3.jpg'},

        # 成人 - 拔牙
        {'category': sub_extract, 'name': '舒适化睡眠看牙丨上颌正位萌出智齿拔牙', 'subtitle': '舒适化拔牙', 'price': 1150.1, 'original_price': 4532.6, 'is_recommend': False, 'cover_img': '/static/images/products/extract1.jpg'},
        {'category': sub_extract, 'name': '拔牙丨上颌正位萌出智齿拔牙', 'subtitle': '上颌智齿拔牙', 'price': 269, 'original_price': 591.5, 'is_recommend': True, 'cover_img': '/static/images/products/extract2.jpg'},
        {'category': sub_extract, 'name': '拔牙丨下颌正位萌出智齿拔牙', 'subtitle': '下颌智齿拔牙', 'price': 372, 'original_price': 691.5, 'is_recommend': True, 'cover_img': '/static/images/products/extract3.jpg'},
        {'category': sub_extract, 'name': '拔牙丨成人松动牙拔除（单颗）', 'subtitle': '松动牙拔除', 'price': 79, 'original_price': 133.9, 'is_recommend': False, 'cover_img': '/static/images/products/extract4.jpg'},

        # 成人 - 补牙
        {'category': sub_fill, 'name': '补牙丨嵌体丨龋齿、牙疼、牙齿损伤', 'subtitle': '嵌体修复', 'price': 1970, 'original_price': 3550, 'is_recommend': False, 'cover_img': '/static/images/products/fill1.jpg'},
        {'category': sub_fill, 'name': '补牙丨美国3M纳米树脂丨首颗特惠', 'subtitle': '3M树脂', 'price': 193, 'original_price': 430, 'is_recommend': True, 'cover_img': '/static/images/products/fill2.jpg'},
        {'category': sub_fill, 'name': '舒适化睡眠看牙丨前牙根管治疗', 'subtitle': '前牙根管', 'price': 1671.1, 'original_price': 4908.6, 'is_recommend': False, 'cover_img': '/static/images/products/fill3.jpg'},
        {'category': sub_fill, 'name': '成人补牙丨前牙（限购2颗）', 'subtitle': '前牙补牙', 'price': 658, 'original_price': 910, 'is_recommend': True, 'cover_img': '/static/images/products/fill4.jpg'},
        {'category': sub_fill, 'name': '补牙丨美国3M纳米树脂', 'subtitle': '3M树脂', 'price': 370, 'original_price': 430, 'is_recommend': False, 'cover_img': '/static/images/products/fill5.jpg'},
        {'category': sub_fill, 'name': '成人补牙丨后牙（1颗）', 'subtitle': '后牙补牙', 'price': 530, 'original_price': 590, 'is_recommend': True, 'cover_img': '/static/images/products/fill6.jpg'},

        # 儿童 - 检查
        {'category': sub_check_child, 'name': '儿童口腔基础检查套餐', 'subtitle': '儿童口腔检查', 'price': 9.9, 'original_price': 60, 'is_recommend': True, 'cover_img': '/static/images/products/child_check1.jpg'},

        # 儿童 - 补牙
        {'category': sub_fill_child, 'name': '儿童补牙丨美国3M纳米树脂（首颗）', 'subtitle': '儿童补牙', 'price': 340, 'original_price': 430, 'is_recommend': True, 'cover_img': '/static/images/products/child_fill1.jpg'},
        {'category': sub_fill_child, 'name': '儿童补牙丨美国3M纳米树脂', 'subtitle': '儿童补牙', 'price': 370, 'original_price': 430, 'is_recommend': False, 'cover_img': '/static/images/products/child_fill2.jpg'},

        # 儿童 - 拔牙
        {'category': sub_extract_child, 'name': '儿童拔牙丨乳牙（单颗）', 'subtitle': '儿童拔牙', 'price': 9.9, 'original_price': 40, 'is_recommend': True, 'cover_img': '/static/images/products/child_extract1.jpg'},

        # 儿童 - 涂氟
        {'category': sub_fluoride_child, 'name': '儿童全口涂氟丨进口3M材料（首次特惠）', 'subtitle': '全口涂氟', 'price': 55, 'original_price': 270, 'is_recommend': True, 'cover_img': '/static/images/products/child_fluoride1.jpg'},
        {'category': sub_fluoride_child, 'name': '儿童全口涂氟丨进口3M材料', 'subtitle': '全口涂氟', 'price': 79, 'original_price': 270, 'is_recommend': False, 'cover_img': '/static/images/products/child_fluoride2.jpg'},
        {'category': sub_fluoride_child, 'name': '儿童涂氟年卡', 'subtitle': '儿童涂氟', 'price': 399, 'original_price': 920, 'is_recommend': True, 'cover_img': '/static/images/products/child_fluoride3.jpg'},

        # 儿童 - 窝沟封闭
        {'category': sub_sealant_child, 'name': '儿童窝沟封闭丨美国3M材料（3颗）', 'subtitle': '窝沟封闭', 'price': 318, 'original_price': 460, 'is_recommend': True, 'cover_img': '/static/images/products/child_sealant1.jpg'},
        {'category': sub_sealant_child, 'name': '儿童窝沟封闭丨美国3M材料（2颗）', 'subtitle': '窝沟封闭', 'price': 212, 'original_price': 310, 'is_recommend': False, 'cover_img': '/static/images/products/child_sealant2.jpg'},
        {'category': sub_sealant_child, 'name': '儿童窝沟封闭丨美国3M材料（4颗）', 'subtitle': '窝沟封闭', 'price': 389, 'original_price': 610, 'is_recommend': True, 'cover_img': '/static/images/products/child_sealant3.jpg'},
        {'category': sub_sealant_child, 'name': '儿童窝沟封闭丨美国3M材料（首颗）', 'subtitle': '窝沟封闭', 'price': 79, 'original_price': 160, 'is_recommend': False, 'cover_img': '/static/images/products/child_sealant4.jpg'},

        # 儿童 - 清洁
        {'category': sub_clean_child, 'name': '儿童｜洁牙+色素清洁', 'subtitle': '儿童洁牙', 'price': 456, 'original_price': 610, 'is_recommend': True, 'cover_img': '/static/images/products/child_clean1.jpg'},
        {'category': sub_clean_child, 'name': '儿童｜洁牙', 'subtitle': '儿童洁牙', 'price': 176, 'original_price': 310, 'is_recommend': False, 'cover_img': '/static/images/products/child_clean2.jpg'},

        # 矫正
        {'category': sub_ortho, 'name': '隐适美隐形矫正素装成人版', 'subtitle': '隐形矫正', 'price': 38790, 'original_price': 38800, 'is_recommend': True, 'cover_img': '/static/images/products/ortho1.jpg'},
        {'category': sub_ortho, 'name': '矫正｜进口金属自锁矫正', 'subtitle': '金属自锁', 'price': 22790, 'original_price': 22800, 'is_recommend': True, 'cover_img': '/static/images/products/ortho2.jpg'},
        {'category': sub_ortho, 'name': '矫正｜国产金属自锁矫正', 'subtitle': '金属自锁', 'price': 19790, 'original_price': 19800, 'is_recommend': False, 'cover_img': '/static/images/products/ortho3.jpg'},
        {'category': sub_ortho, 'name': '牙齿矫正方案设计', 'subtitle': '矫正方案', 'price': 9.9, 'original_price': 220, 'is_recommend': True, 'cover_img': '/static/images/products/ortho4.jpg'},

        # 美白
        {'category': sub_white, 'name': '冷光美白｜飞利浦（加强版）', 'subtitle': '冷光美白', 'price': 2970, 'original_price': 3600, 'is_recommend': True, 'cover_img': '/static/images/products/white1.jpg'},
        {'category': sub_white, 'name': '冷光美白｜新普（加强版）送洁牙一次', 'subtitle': '冷光美白', 'price': 1289, 'original_price': 1307, 'is_recommend': True, 'cover_img': '/static/images/products/white2.jpg'},
        {'category': sub_white, 'name': '冷光美白｜新普（单次）', 'subtitle': '冷光美白', 'price': 689, 'original_price': 806, 'is_recommend': False, 'cover_img': '/static/images/products/white3.jpg'},

        # 贴面
        {'category': sub_veneer, 'name': '全瓷贴面｜牙齿美白（限购两颗）', 'subtitle': '全瓷贴面', 'price': 1910, 'original_price': 3550, 'is_recommend': True, 'cover_img': '/static/images/products/veneer1.jpg'},

        # 舒适化
        {'category': sub_comfort, 'name': '舒适化治疗体验｜适用于：看牙恐惧敏感（成人）', 'subtitle': '舒适化治疗', 'price': 348, 'original_price': 765.8, 'is_recommend': True, 'cover_img': '/static/images/products/comfort1.jpg'},

        # 种植牙
        {'category': sub_implant, 'name': '士卓曼纯钛种植牙｜年轻人首选', 'subtitle': '种植牙', 'price': 5490, 'original_price': 5752.5, 'is_recommend': True, 'cover_img': '/static/images/products/implant1.jpg'},
        {'category': sub_implant, 'name': '韩国登腾Super Line种植牙｜全包一口价', 'subtitle': '种植牙', 'price': 2670, 'original_price': 4665.8, 'is_recommend': True, 'cover_img': '/static/images/products/implant2.jpg'},
        {'category': sub_implant, 'name': '种植牙检查+方案设计', 'subtitle': '种植方案', 'price': 9.9, 'original_price': 139, 'is_recommend': False, 'cover_img': '/static/images/products/implant3.jpg'},
        {'category': sub_implant, 'name': '种植体术后维护', 'subtitle': '术后维护', 'price': 126, 'original_price': 1210, 'is_recommend': False, 'cover_img': '/static/images/products/implant4.jpg'},
    ]

    # 让成人与儿童子分类数据与脚本保持一致，清理历史残留
    sync_category_ids = [
        sub_clean.id, sub_check.id, sub_extract.id, sub_fill.id,
        sub_check_child.id, sub_fill_child.id, sub_extract_child.id,
        sub_fluoride_child.id, sub_sealant_child.id, sub_clean_child.id,
        sub_ortho.id, sub_white.id, sub_veneer.id, sub_comfort.id, sub_implant.id
    ]
    sync_product_names = [
        p['name'] for p in products_data
        if p['category'].id in sync_category_ids
    ]
    Product.objects.filter(category_id__in=sync_category_ids).exclude(name__in=sync_product_names).delete()

    for p in products_data:
        Product.objects.update_or_create(
            name=p['name'],
            category=p['category'],
            defaults={
                'subtitle': p['subtitle'],
                'price': p['price'],
                'original_price': p['original_price'],
                'is_recommend': p['is_recommend'],
                'cover_img': p['cover_img'],
                'is_active': True
            }
        )
    print(f"  商品: {len(products_data)} 条")

    print("\n测试数据填充完成!")


if __name__ == '__main__':
    populate()
