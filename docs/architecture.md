# 系统架构设计文档

## 1. 技术选型
*   **前端**: 微信开发者工具 - 最终发布为微信小程序。

*   **后端**: Python 3.9 + Django 4.x
    *   *理由*: Python开发简单快，Django自带管理后台（Admin），非常适合毕设这种需要快速出后台管理系统的项目。
*   **数据库**: MySQL 5.7 或 8.0
    *   *理由*: 关系型数据库标准选择，稳定。

## 2. 系统拓扑图
```mermaid
graph LR
    User[患者 (微信小程序)] -->|HTTPS 请求| API[Django 后端 API]
    Admin[管理员 (Web后台)] -->|浏览器访问| API
    API -->|读写数据| DB[(MySQL 数据库)]
```

## 3. 部署架构 (开发环境)
*   因为是毕设，主要在**本地 (Localhost)** 运行。
*   **前端运行**: HBuilderX 或 VSCode 运行到微信开发者工具。
*   **后端运行**: `python manage.py runserver 0.0.0.0:8000`。
*   **数据库**: 本地安装 MySQL 或使用云数据库。
