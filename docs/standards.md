# 开发规范文档 (v1.0)

## 1. 核心原则
*   **DRY (Don't Repeat Yourself)**: 不要写重复的代码。如果一段代码在两个地方都用到了，就把它单独提出来写成一个函数。
*   **KISS (Keep It Simple, Stupid)**: 保持代码简单，能跑就行。

## 2. 命名规范
*   **变量名**: 全部小写，用下划线隔开（如 `user_name`）。
*   **函数名**: 动词+名词（如 `get_doctor_list`）。
*   **表名**: 复数形式，小写（如 `users`）。

## 3. 注释规范
*   **风格**: 简单直白，只说明功能。
*   **要求**: 不要写太长，不要写无关内容。
*   **示例**:
    ```python
    # 检查是否登录
    if not request.user.is_authenticated:
        return error("请登录")
    
    # 计算总价
    total_price = price * count
    ```

## 4. 目录规划
*   `wechat/`: 小程序/Uniapp代码
*   `server/`: Django后端代码
*   `docs/`: 项目文档
