# 数据库设计文档 (Database Design)

本部分详细定义了系统所需的数据库表结构。采用 MySQL 数据库。

## 1. 用户相关表

### (1) 用户表 (`users`)
存储小程序用户的基础信息。

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | ✅ | 主键，自增 |
| `openid` | Varchar(64) | ✅ | 微信唯一标识 (OpenID)，用于识别用户 |
| `nickname` | Varchar(32) | | 微信昵称 |
| `avatar_url` | Varchar(255) | | 头像地址 |
| `phone` | Varchar(11) | | 手机号 |
| `real_name` | Varchar(32) | | 真实姓名 |
| `register_time` | DateTime | ✅ | 注册时间 (自动生成) |

## 2. 医院资源表

### (2) 科室表 (`departments`)
医院的科室分类（支持二级）。

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | Int | ✅ | 主键，自增 |
| `name` | Varchar(32) | ✅ | 科室名称 (如：正畸科、种植科) |
| `parent_id` | Int | | 父分类ID，0表示一级分类 |
| `desc` | Text | | 科室简介 |
| `icon` | Varchar(255) | | 科室图标URL |
| `order_num` | Int | | 排序权重 (数字越小越靠前) |

### (3) 医生表 (`doctors`)
医生的详细信息。

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | Int | ✅ | 主键，自增 |
| `dept_id` | Int | ✅ | 外键 -> departments.id |
| `name` | Varchar(32) | ✅ | 医生姓名 |
| `title` | Varchar(32) | ✅ | 职称 |
| `avatar` | Varchar(255) | | 医生头像 |
| `tags` | Varchar(128) | | 标签 (逗号分隔) |
| `good_at` | Text | | 擅长领域 |
| `intro` | Text | | 个人简介 |
| `price` | Decimal(10,2) | ✅ | 挂号费 (元) |
| `is_recommend` | Boolean | | 是否推荐 |

### (4) 排班表 (`schedules`)
医生按“周模板”的排班信息。

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | ✅ | 主键，自增 |
| `doctor_id` | Int | ✅ | 外键 -> doctors.id |
| `weekday` | Int | ✅ | 星期 (1-7) |
| `time_type` | Int | ✅ | 时段类型 (1:上午 2:下午) |
| `start_time` | Time | | 开始时间 |
| `end_time` | Time | | 结束时间 |
| `total_count` | Int | ✅ | 总放号量 |
| `left_count` | Int | ✅ | 剩余号量 |
| `status` | Int | ✅ | 状态 (1:正常 0:停诊) |

## 3. 核心业务表

### (5) 预约订单表 (`appointments`)
记录用户的挂号预约。

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | Varchar(32) | ✅ | 订单号 |
| `user_id` | BigInt | ✅ | 外键 -> users.id |
| `patient_id` | BigInt | ✅ | 外键 -> patients.id |
| `schedule_id`| BigInt | ✅ | 外键 -> schedules.id |
| `patient_name`| Varchar(32)| ✅ | 就诊人姓名快照 |
| `patient_phone`| Varchar(11)| ✅ | 就诊人电话快照 |
| `desc` | Text | | 病情描述/备注 |
| `status` | Int | ✅ | 0=待就诊 1=已完成 2=已取消 3=已爽约 |
| `appoint_date` | Date | | 具体预约日期 |
| `create_time` | DateTime | ✅ | 预约时间 (自动生成) |
| `cancel_reason`| Varchar(255)| | 取消原因 |

### (6) 评价表 (`comments`)
用户就诊后的评价。

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | ✅ | 主键 |
| `user_id` | BigInt | ✅ | 外键 -> users.id |
| `doctor_id` | Int | ✅ | 外键 -> doctors.id |
| `order_id` | Varchar(32) | ✅ | 外键 -> appointments.id |
| `score` | Int | ✅ | 评分 (1-5) |
| `content` | Text | | 评价内容 |
| `create_time` | DateTime | ✅ | 评价时间 |

### (7) 在线咨询记录表 (`consultations`)
记录问诊内容。

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | ✅ | 主键 |
| `user_id` | BigInt | ✅ | 外键 -> users.id |
| `content` | Text | ✅ | 咨询内容 |
| `reply` | Text | | 医生回复内容 |
| `reply_time` | DateTime | | 回复时间 |

## 4. 就诊人管理

### (8) 就诊人表 (`patients`)

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | BigInt | ✅ | 主键，自增 |
| `user_id` | BigInt | ✅ | 外键 -> users.id |
| `name` | Varchar(32) | ✅ | 就诊人姓名 |
| `phone` | Varchar(11) | ✅ | 就诊人手机号 |
| `relation` | Varchar(16) | ✅ | 与用户关系 |
| `medical_id` | Varchar(32) | | 病历号 |
| `clinic_id` | Int | | 外键 -> clinics.id |
| `is_default` | Boolean | | 是否默认就诊人 |
| `create_time` | DateTime | ✅ | 创建时间 |

### (9) 门诊/诊所表 (`clinics`)

| 字段名 (Field) | 类型 (Type) | 必填 | 说明 (Note) |
| :--- | :--- | :--- | :--- |
| `id` | Int | ✅ | 主键，自增 |
| `name` | Varchar(64) | ✅ | 门诊名称 |
| `address` | Varchar(255) | | 详细地址 |
| `phone` | Varchar(20) | | 联系电话 |
| `order_num` | Int | | 排序权重 |

## 5. 商城模块 (Shop)

### (10) 商品分类表 (`product_categories`)

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | Int | 主键 |
| `name` | Varchar(32) | 分类名称 |
| `parent_id` | Int | 父分类ID (0为一级) |
| `icon` | Varchar(255) | 图标 |
| `order_num` | Int | 排序权重 |
| `is_active` | Boolean | 是否启用 |

### (11) 商品表 (`products`)

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | Int | 主键 |
| `category_id` | Int | 分类ID |
| `name` | Varchar(128) | 商品名称 |
| `subtitle` | Varchar(255) | 副标题 |
| `cover_img` | Varchar(255) | 封面图 |
| `images` | Text | 详情图列表 (JSON) |
| `price` | Decimal(10,2) | 现价 |
| `original_price` | Decimal(10,2) | 原价 |
| `sales` | Int | 销量 |
| `stock` | Int | 库存 |
| `detail` | Text | 商品详情 |
| `is_recommend` | Boolean | 是否推荐 |
| `is_active` | Boolean | 是否启用 |
| `create_time` | DateTime | 创建时间 |

### (12) 购物车表 (`cart_items`)

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | BigInt | 主键 |
| `user_id` | BigInt | 用户ID |
| `product_id` | Int | 商品ID |
| `quantity` | Int | 数量 |
| `create_time` | DateTime | 创建时间 |

### (13) 订单表 (`orders`)

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | Varchar(32) | 订单号 |
| `user_id` | BigInt | 用户ID |
| `patient_id` | BigInt | 就诊人ID |
| `total_amount` | Decimal(10,2) | 总金额 |
| `status` | Int | 0:待付款 1:待核销 2:已完成 3:已取消 4:售后 |
| `remark` | Varchar(255) | 备注 |
| `create_time` | DateTime | 创建时间 |
| `pay_time` | DateTime | 付款时间 |

### (14) 订单明细表 (`order_items`)

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | BigInt | 主键 |
| `order_id` | Varchar(32) | 订单号 |
| `product_id` | Int | 商品ID |
| `product_name` | Varchar(128) | 商品名称快照 |
| `product_price` | Decimal(10,2) | 商品单价快照 |
| `quantity` | Int | 数量 |

## 6. 公共资源表

### (15) 轮播图表 (`banners`)

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | Int | 主键 |
| `img_url` | Varchar(255) | 图片地址 |
| `link` | Varchar(255) | 跳转链接 |
| `order_num` | Int | 排序权重 |
| `is_active` | Boolean | 是否启用 |

### (16) 静态资源配置表 (`site_resources`)

用于配置首页近期动态、医院简介等可运营内容（视频/图片），实现后端可修改、前端动态渲染。

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | BigInt | 主键，自增 |
| `scene` | Varchar(64) | 场景标识（如 `home_recent_video`、`intro_doctor_team`） |
| `name` | Varchar(128) | 资源名称（便于后台识别） |
| `resource_type` | Varchar(16) | 资源类型：`image` / `video` |
| `resource_url` | Varchar(255) | 资源地址 |
| `poster_url` | Varchar(255) | 封面地址（视频可用） |
| `target_url` | Varchar(255) | 可选跳转地址 |
| `group_key` | Varchar(64) | 分组键（如 `doctor_team`、`honor`） |
| `sort_num` | Int | 排序权重 |
| `is_active` | Boolean | 是否启用 |
| `extra_json` | Text | 扩展字段（JSON，如医师详情图地址） |
| `create_time` | DateTime | 创建时间 |
| `update_time` | DateTime | 更新时间 |
