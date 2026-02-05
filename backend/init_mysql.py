"""
MySQL 数据库初始化脚本
严格按照 database_design.md 设计 + architecture.md 架构

技术栈: Python 3.9 + Django 4.x + MySQL 5.7/8.0

使用方法:
    1. 确保 MySQL 服务已启动
    2. 修改下方的 MYSQL_CONFIG 配置
    3. 运行: python init_mysql.py
"""

import sys
from datetime import datetime

# ============================================================
# MySQL 配置 (请根据实际情况修改)
# ============================================================

MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '',      # ⚠️ 请修改为你的 MySQL 密码
    'database': 'dental_appointment',
    'charset': 'utf8mb4'
}

# ============================================================
# SQL 建表语句 (严格按照 database_design.md)
# 共 16 张表，按依赖顺序创建
# ============================================================

SQL_CREATE_DATABASE = f"""
CREATE DATABASE IF NOT EXISTS `{MYSQL_CONFIG['database']}`
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
"""

SQL_CREATE_TABLES = [
    # ========== 1. 用户相关表 ==========
    
    # (1) 用户表 users
    """
    CREATE TABLE IF NOT EXISTS `users` (
        `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `openid` VARCHAR(64) NOT NULL COMMENT '微信唯一标识 (OpenID)',
        `nickname` VARCHAR(32) DEFAULT NULL COMMENT '微信昵称',
        `avatar_url` VARCHAR(255) DEFAULT NULL COMMENT '头像地址',
        `phone` VARCHAR(11) DEFAULT NULL COMMENT '手机号',
        `real_name` VARCHAR(32) DEFAULT NULL COMMENT '真实姓名',
        `register_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
        PRIMARY KEY (`id`),
        UNIQUE KEY `uk_openid` (`openid`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
    """,
    
    # ========== 2. 医院资源表 ==========
    
    # (2) 科室表 departments
    """
    CREATE TABLE IF NOT EXISTS `departments` (
        `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `name` VARCHAR(32) NOT NULL COMMENT '科室名称',
        `parent_id` INT DEFAULT 0 COMMENT '父分类ID，0表示一级分类',
        `desc` TEXT DEFAULT NULL COMMENT '科室简介',
        `icon` VARCHAR(255) DEFAULT NULL COMMENT '科室图标URL',
        `order_num` INT DEFAULT 0 COMMENT '排序权重',
        PRIMARY KEY (`id`),
        KEY `idx_parent_id` (`parent_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='科室表';
    """,
    
    # (3) 医生表 doctors
    """
    CREATE TABLE IF NOT EXISTS `doctors` (
        `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `dept_id` INT NOT NULL COMMENT '外键 -> departments.id',
        `name` VARCHAR(32) NOT NULL COMMENT '医生姓名',
        `title` VARCHAR(32) NOT NULL COMMENT '职称',
        `avatar` VARCHAR(255) DEFAULT NULL COMMENT '医生头像照片',
        `tags` VARCHAR(128) DEFAULT NULL COMMENT '标签 (逗号分隔)',
        `good_at` TEXT DEFAULT NULL COMMENT '擅长领域',
        `intro` TEXT DEFAULT NULL COMMENT '个人详细简介',
        `price` DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT '挂号费 (元)',
        `is_recommend` TINYINT(1) DEFAULT 0 COMMENT '是否推荐',
        PRIMARY KEY (`id`),
        KEY `idx_dept_id` (`dept_id`),
        CONSTRAINT `fk_doctors_dept` FOREIGN KEY (`dept_id`) REFERENCES `departments` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='医生表';
    """,
    
    # (4) 排班表 schedules (按周模板)
    """
    CREATE TABLE IF NOT EXISTS `schedules` (
        `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `doctor_id` INT NOT NULL COMMENT '外键 -> doctors.id',
        `weekday` INT NOT NULL COMMENT '星期几 (1:周一 2:周二 ... 7:周日)',
        `time_type` INT NOT NULL COMMENT '时段类型 (1:上午 2:下午)',
        `start_time` TIME DEFAULT NULL COMMENT '开始时间',
        `end_time` TIME DEFAULT NULL COMMENT '结束时间',
        `total_count` INT NOT NULL DEFAULT 10 COMMENT '总放号量',
        `left_count` INT NOT NULL DEFAULT 10 COMMENT '剩余号量',
        `status` INT NOT NULL DEFAULT 1 COMMENT '状态 (1:正常 0:停诊)',
        PRIMARY KEY (`id`),
        KEY `idx_doctor_id` (`doctor_id`),
        KEY `idx_weekday` (`weekday`),
        UNIQUE KEY `uk_doctor_weekday_time` (`doctor_id`, `weekday`, `time_type`),
        CONSTRAINT `fk_schedules_doctor` FOREIGN KEY (`doctor_id`) REFERENCES `doctors` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='排班表(周模板)';
    """,
    
    # ========== 4. 就诊人管理 (提前创建，被 appointments 依赖) ==========
    
    # (9) 门诊表 clinics
    """
    CREATE TABLE IF NOT EXISTS `clinics` (
        `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `name` VARCHAR(64) NOT NULL COMMENT '门诊名称',
        `address` VARCHAR(255) DEFAULT NULL COMMENT '详细地址',
        `phone` VARCHAR(20) DEFAULT NULL COMMENT '联系电话',
        `order_num` INT DEFAULT 0 COMMENT '排序权重',
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='门诊表';
    """,
    
    # (8) 就诊人表 patients
    """
    CREATE TABLE IF NOT EXISTS `patients` (
        `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `user_id` BIGINT NOT NULL COMMENT '外键 -> users.id',
        `name` VARCHAR(32) NOT NULL COMMENT '就诊人姓名',
        `phone` VARCHAR(11) NOT NULL COMMENT '就诊人手机号',
        `relation` VARCHAR(16) NOT NULL COMMENT '与用户关系',
        `medical_id` VARCHAR(32) DEFAULT NULL COMMENT '病历号',
        `clinic_id` INT DEFAULT NULL COMMENT '外键 -> clinics.id',
        `is_default` TINYINT(1) DEFAULT 0 COMMENT '是否为默认就诊人',
        `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        PRIMARY KEY (`id`),
        KEY `idx_user_id` (`user_id`),
        CONSTRAINT `fk_patients_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_patients_clinic` FOREIGN KEY (`clinic_id`) REFERENCES `clinics` (`id`) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='就诊人表';
    """,
    
    # ========== 3. 核心业务表 ==========
    
    # (5) 预约订单表 appointments
    """
    CREATE TABLE IF NOT EXISTS `appointments` (
        `id` VARCHAR(32) NOT NULL COMMENT '订单号 (唯一)',
        `user_id` BIGINT NOT NULL COMMENT '外键 -> users.id',
        `patient_id` BIGINT NOT NULL COMMENT '外键 -> patients.id',
        `schedule_id` BIGINT NOT NULL COMMENT '外键 -> schedules.id',
        `patient_name` VARCHAR(32) NOT NULL COMMENT '就诊人姓名 (快照)',
        `patient_phone` VARCHAR(11) NOT NULL COMMENT '就诊人电话 (快照)',
        `desc` TEXT DEFAULT NULL COMMENT '病情描述/备注',
        `status` INT NOT NULL DEFAULT 0 COMMENT '状态: 0=待就诊, 1=已完成, 2=已取消, 3=已爽约',
        `appoint_date` DATE DEFAULT NULL COMMENT '具体预约日期',
        `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '预约时间',
        `cancel_reason` VARCHAR(255) DEFAULT NULL COMMENT '取消原因',
        PRIMARY KEY (`id`),
        KEY `idx_user_id` (`user_id`),
        KEY `idx_patient_id` (`patient_id`),
        KEY `idx_schedule_id` (`schedule_id`),
        CONSTRAINT `fk_appointments_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_appointments_patient` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_appointments_schedule` FOREIGN KEY (`schedule_id`) REFERENCES `schedules` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='预约订单表';
    """,
    
    # (6) 评价表 comments
    """
    CREATE TABLE IF NOT EXISTS `comments` (
        `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `user_id` BIGINT NOT NULL COMMENT '外键 -> users.id',
        `doctor_id` INT NOT NULL COMMENT '外键 -> doctors.id',
        `order_id` VARCHAR(32) NOT NULL COMMENT '外键 -> appointments.id',
        `score` INT NOT NULL DEFAULT 5 COMMENT '评分 (1-5星)',
        `content` TEXT DEFAULT NULL COMMENT '评价内容',
        `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '评价时间',
        PRIMARY KEY (`id`),
        KEY `idx_user_id` (`user_id`),
        KEY `idx_doctor_id` (`doctor_id`),
        KEY `idx_order_id` (`order_id`),
        CONSTRAINT `fk_comments_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_comments_doctor` FOREIGN KEY (`doctor_id`) REFERENCES `doctors` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_comments_order` FOREIGN KEY (`order_id`) REFERENCES `appointments` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='评价表';
    """,
    
    # (7) 在线咨询记录表 consultations
    """
    CREATE TABLE IF NOT EXISTS `consultations` (
        `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `user_id` BIGINT NOT NULL COMMENT '外键 -> users.id',
        `content` TEXT NOT NULL COMMENT '咨询内容',
        `reply` TEXT DEFAULT NULL COMMENT '医生回复内容',
        `reply_time` DATETIME DEFAULT NULL COMMENT '回复时间',
        PRIMARY KEY (`id`),
        KEY `idx_user_id` (`user_id`),
        CONSTRAINT `fk_consultations_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='在线咨询记录表';
    """,
    
    # (10) 轮播图表 banners
    """
    CREATE TABLE IF NOT EXISTS `banners` (
        `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `img_url` VARCHAR(255) NOT NULL COMMENT '图片地址',
        `link` VARCHAR(255) DEFAULT '' COMMENT '点击跳转链接',
        `order_num` INT DEFAULT 0 COMMENT '排序权重 (越小越靠前)',
        `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用 (1:是 0:否)',
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='轮播图表';
    """,

    # (16) 静态资源配置表 site_resources
    """
    CREATE TABLE IF NOT EXISTS `site_resources` (
        `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `scene` VARCHAR(64) NOT NULL COMMENT '场景标识',
        `name` VARCHAR(128) NOT NULL COMMENT '资源名称',
        `resource_type` VARCHAR(16) NOT NULL COMMENT '资源类型 image/video',
        `resource_url` VARCHAR(255) NOT NULL COMMENT '资源地址',
        `poster_url` VARCHAR(255) DEFAULT NULL COMMENT '封面地址(视频可用)',
        `target_url` VARCHAR(255) DEFAULT NULL COMMENT '跳转地址',
        `group_key` VARCHAR(64) DEFAULT NULL COMMENT '分组键',
        `sort_num` INT DEFAULT 0 COMMENT '排序权重',
        `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
        `extra_json` TEXT DEFAULT NULL COMMENT '扩展字段(JSON)',
        `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        PRIMARY KEY (`id`),
        KEY `idx_scene` (`scene`),
        KEY `idx_group_key` (`group_key`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='静态资源配置表';
    """,
    
    # ========== 5. 商城模块 ==========
    
    # (11) 商品分类表 product_categories
    """
    CREATE TABLE IF NOT EXISTS `product_categories` (
        `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `name` VARCHAR(32) NOT NULL COMMENT '分类名称',
        `parent_id` INT DEFAULT 0 COMMENT '父分类ID (0为一级分类)',
        `icon` VARCHAR(255) DEFAULT NULL COMMENT '分类图标',
        `order_num` INT DEFAULT 0 COMMENT '排序权重',
        `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
        PRIMARY KEY (`id`),
        KEY `idx_parent_id` (`parent_id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品分类表';
    """,
    
    # (12) 商品表 products
    """
    CREATE TABLE IF NOT EXISTS `products` (
        `id` INT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `category_id` INT NOT NULL COMMENT '外键 -> product_categories.id',
        `name` VARCHAR(128) NOT NULL COMMENT '商品名称',
        `subtitle` VARCHAR(255) DEFAULT NULL COMMENT '副标题/简介',
        `cover_img` VARCHAR(255) DEFAULT NULL COMMENT '封面图',
        `images` TEXT DEFAULT NULL COMMENT '商品图片 (JSON数组)',
        `price` DECIMAL(10,2) NOT NULL COMMENT '现价',
        `original_price` DECIMAL(10,2) DEFAULT NULL COMMENT '原价',
        `sales` INT DEFAULT 0 COMMENT '销量',
        `stock` INT DEFAULT 999 COMMENT '库存',
        `detail` TEXT DEFAULT NULL COMMENT '商品详情 (富文本)',
        `is_recommend` TINYINT(1) DEFAULT 0 COMMENT '是否推荐',
        `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否上架',
        `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        PRIMARY KEY (`id`),
        KEY `idx_category_id` (`category_id`),
        CONSTRAINT `fk_products_category` FOREIGN KEY (`category_id`) REFERENCES `product_categories` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品表';
    """,
    
    # (13) 购物车表 cart_items
    """
    CREATE TABLE IF NOT EXISTS `cart_items` (
        `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `user_id` BIGINT NOT NULL COMMENT '外键 -> users.id',
        `product_id` INT NOT NULL COMMENT '外键 -> products.id',
        `quantity` INT NOT NULL DEFAULT 1 COMMENT '数量',
        `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '添加时间',
        PRIMARY KEY (`id`),
        KEY `idx_user_id` (`user_id`),
        CONSTRAINT `fk_cart_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_cart_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='购物车表';
    """,
    
    # (14) 订单表 orders
    """
    CREATE TABLE IF NOT EXISTS `orders` (
        `id` VARCHAR(32) NOT NULL COMMENT '订单号',
        `user_id` BIGINT NOT NULL COMMENT '外键 -> users.id',
        `patient_id` BIGINT NOT NULL COMMENT '外键 -> patients.id (就诊人)',
        `total_amount` DECIMAL(10,2) NOT NULL COMMENT '订单总金额',
        `status` INT NOT NULL DEFAULT 0 COMMENT '状态: 0=待付款, 1=待核销, 2=已完成, 3=已取消, 4=退款/售后',
        `remark` VARCHAR(255) DEFAULT NULL COMMENT '备注',
        `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '下单时间',
        `pay_time` DATETIME DEFAULT NULL COMMENT '付款时间',
        PRIMARY KEY (`id`),
        KEY `idx_user_id` (`user_id`),
        KEY `idx_patient_id` (`patient_id`),
        CONSTRAINT `fk_orders_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_orders_patient` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='订单表';
    """,
    
    # (15) 订单明细表 order_items
    """
    CREATE TABLE IF NOT EXISTS `order_items` (
        `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '主键',
        `order_id` VARCHAR(32) NOT NULL COMMENT '外键 -> orders.id',
        `product_id` INT NOT NULL COMMENT '外键 -> products.id',
        `product_name` VARCHAR(128) NOT NULL COMMENT '商品名称 (快照)',
        `product_price` DECIMAL(10,2) NOT NULL COMMENT '商品单价 (快照)',
        `quantity` INT NOT NULL COMMENT '数量',
        PRIMARY KEY (`id`),
        KEY `idx_order_id` (`order_id`),
        CONSTRAINT `fk_order_items_order` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_order_items_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='订单明细表';
    """
]

# ============================================================
# 主执行逻辑
# ============================================================

def main():
    """主函数：初始化 MySQL 数据库"""
    
    print("\n" + "=" * 60)
    print("🦷 口腔预约小程序 - MySQL 数据库初始化")
    print("=" * 60)
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"配置: {MYSQL_CONFIG['user']}@{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}")
    print(f"数据库: {MYSQL_CONFIG['database']}")
    print("-" * 60)
    
    # 检查 pymysql 是否安装
    try:
        import pymysql
    except ImportError:
        print("\n❌ 错误: 未安装 pymysql")
        print("   请运行: pip install pymysql")
        sys.exit(1)
    
    # 连接 MySQL 服务器
    try:
        conn = pymysql.connect(
            host=MYSQL_CONFIG['host'],
            port=MYSQL_CONFIG['port'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            charset=MYSQL_CONFIG['charset']
        )
        cursor = conn.cursor()
        print("✓ 连接 MySQL 成功")
    except Exception as e:
        print(f"\n❌ 连接 MySQL 失败: {e}")
        print("   请检查:")
        print("   1. MySQL 服务是否启动")
        print("   2. 用户名密码是否正确")
        print("   3. 端口是否正确 (默认 3306)")
        sys.exit(1)
    
    # 检查数据库是否存在
    cursor.execute("SHOW DATABASES LIKE %s", (MYSQL_CONFIG['database'],))
    db_exists = cursor.fetchone() is not None
    
    drop_and_recreate = False
    if db_exists:
        print(f"\n⚠️  数据库 '{MYSQL_CONFIG['database']}' 已存在!")
        print("-" * 60)
        print("请选择操作:")
        print("  [1] 删除并重建 (推荐: 表结构有变动时)")
        print("  [2] 保留数据，仅更新表结构 (增量更新)")
        print("  [3] 取消操作")
        print("-" * 60)
        
        choice = input("请输入选项 (1/2/3): ").strip()
        
        if choice == '1':
            drop_and_recreate = True
            print(f"\n正在删除数据库 {MYSQL_CONFIG['database']}...")
            cursor.execute(f"DROP DATABASE `{MYSQL_CONFIG['database']}`")
            print("  ✓ 数据库已删除")
        elif choice == '2':
            drop_and_recreate = False
            print("\n将保留现有数据，仅更新表结构...")
        elif choice == '3':
            print("\n操作已取消。")
            cursor.close()
            conn.close()
            sys.exit(0)
        else:
            print("\n❌ 无效选项，操作已取消。")
            cursor.close()
            conn.close()
            sys.exit(1)
    
    # 创建数据库
    print(f"\n[1/2] 创建数据库 {MYSQL_CONFIG['database']}...")
    try:
        cursor.execute(SQL_CREATE_DATABASE)
        cursor.execute(f"USE `{MYSQL_CONFIG['database']}`")
        print(f"  ✓ 数据库创建成功")
    except Exception as e:
        print(f"  ✗ 创建数据库失败: {e}")
        sys.exit(1)
    
    # 创建表
    print(f"\n[2/2] 创建数据表 (共 16 张)...")
    table_names = [
        "users", "departments", "doctors", "schedules",
        "clinics", "patients", "appointments", "comments", "consultations", "banners", "site_resources",
        "product_categories", "products", "cart_items", "orders", "order_items"
    ]
    
    for i, sql in enumerate(SQL_CREATE_TABLES):
        try:
            cursor.execute(sql)
            print(f"  ✓ ({i+1}/16) {table_names[i]}")
        except Exception as e:
            print(f"  ✗ ({i+1}/16) {table_names[i]} - 失败: {e}")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    # 显示结果
    print("\n" + "=" * 60)
    print("✅ 数据库初始化完成!")
    print("=" * 60)
    print(f"""
数据库结构:
  ┌───────────────────────────────────────────────────────┐
  │  dental_appointment                                   │
  ├───────────────────────────────────────────────────────┤
  │  1. users          用户表                             │
  │  2. departments    科室表                             │
  │  3. doctors        医生表           (FK -> 2)         │
  │  4. schedules      排班表           (FK -> 3)         │
  │  5. clinics        门诊表                             │
  │  6. patients       就诊人表         (FK -> 1, 5)      │
  │  7. appointments   预约订单表       (FK -> 1, 4, 6)   │
  │  8. comments       评价表           (FK -> 1, 3, 7)   │
  │  9. consultations  在线咨询表       (FK -> 1)         │
  │ 10. banners        轮播图表                             │
  │ 11. site_resources 静态资源配置表                       │
  │ 12~16. shop相关表  分类/商品/购物车/订单/明细          │
  └───────────────────────────────────────────────────────┘

下一步:
  1. 运行 python seed_data.py 填充测试数据
  2. 或在 Django 中配置 settings.py 连接此数据库
""")


if __name__ == '__main__':
    main()
