# 口腔预约系统 - Django后端

## 快速开始

```bash
# 1. 进入backend目录
cd backend

# 2. 安装依赖 (建议先创建虚拟环境)
pip install django django-cors-headers

# 3. 迁移数据库
python manage.py migrate

# 4. 创建管理员账户
python manage.py createsuperuser

# 5. 运行开发服务器
python manage.py runserver
```

## 目录结构

```
backend/
├── manage.py           # Django管理脚本
├── config/             # 项目配置
│   ├── settings.py     # 主配置
│   ├── urls.py         # 主路由
│   └── wsgi.py
└── api/                # API应用
    ├── models.py       # 数据模型
    ├── views.py        # 视图函数
    ├── urls.py         # API路由
    └── admin.py        # 后台管理
```

## 测试接口

启动后访问:
- 后台管理: http://localhost:8000/admin/
- 科室列表: http://localhost:8000/api/common/depts
- 医生列表: http://localhost:8000/api/doctor/list
