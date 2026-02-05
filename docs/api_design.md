# API 接口设计文档 (API Design)

本部分定义了小程序端与后端交互的所有 HTTP 接口，内容已与当前后端实现保持一致。

* **基础URL**: `http://localhost:8000/api/`
* **通用返回格式**:
  ```json
  {
    "code": 200,
    "msg": "success",
    "data": { }
  }
  ```

**认证说明（当前实现）**
- `/user/login` 返回 `token`，但大多数接口尚未强制校验 `Authorization`。
- 商城相关接口目前使用 `openid` 作为用户标识参数。

---

## 1. 用户认证模块 (User)

### 1.1 微信登录
* **URL**: `/user/login`
* **Method**: `POST`
* **功能**: 接收微信 `code`，换取 `openid`，完成注册/登录。
* **Params (Body)**:
  * `code`: String (必填，微信临时登录凭证)
  * `userInfo`: Object (选填)
    * `nickName`
    * `avatarUrl`
    * `phone`
* **Response**:
  ```json
  {
    "code": 200,
    "msg": "登录成功",
    "data": {
      "token": "token_1_xxxxx",
      "user_id": 1,
      "nickname": "张三",
      "avatar_url": "..."
    }
  }
  ```

---

## 2. 首页与公共数据 (Common)

### 2.1 获取首页轮播图
* **URL**: `/common/banners`
* **Method**: `GET`
* **Response**:
  ```json
  {
    "code": 200,
    "data": [
      {"id": 1, "img_url": "/media/banner1.jpg", "link": ""}
    ]
  }
  ```

### 2.2 获取科室列表
* **URL**: `/common/depts`
* **Method**: `GET`
* **Response**:
  ```json
  {
    "code": 200,
    "data": [
      {"id": 1, "name": "正畸科", "icon": "/media/icon1.png", "parent_id": 0}
    ]
  }
  ```

---

## 3. 医生相关 (Doctor)

### 3.1 获取医生列表
* **URL**: `/doctor/list`
* **Method**: `GET`
* **Params (Query)**:
  * `dept_id`: Int (选填，科室ID)
* **Response**:
  ```json
  {
    "code": 200,
    "data": [
      {
        "id": 101,
        "name": "李医生",
        "title": "主任医师",
        "dept_name": "正畸科",
        "good_at": "隐形矫正",
        "avatar": "/media/doc1.jpg",
        "price": 50.0,
        "tags": "微创,耐心",
        "is_recommend": true
      }
    ]
  }
  ```

### 3.2 获取医生详情
* **URL**: `/doctor/detail`
* **Method**: `GET`
* **Params (Query)**:
  * `id`: Int (必填，医生ID)
* **Response**:
  ```json
  {
    "code": 200,
    "data": {
      "id": 101,
      "name": "李医生",
      "title": "主任医师",
      "dept_name": "正畸科",
      "good_at": "隐形矫正",
      "intro": "...",
      "avatar": "...",
      "price": 50.0,
      "tags": "微创,耐心"
    }
  }
  ```

### 3.3 获取医生排班（周模板）
* **URL**: `/doctor/schedule`
* **Method**: `GET`
* **Params (Query)**:
  * `doctor_id`: Int (必填)
* **Response**:
  ```json
  {
    "code": 200,
    "data": [
      {
        "id": 501,
        "weekday": 2,
        "weekday_text": "周二",
        "time_type": 1,
        "time_type_text": "上午",
        "total_count": 10,
        "left_count": 3,
        "status": 1
      }
    ]
  }
  ```

---

## 4. 预约业务 (Appointment)

### 4.1 提交预约
* **URL**: `/appointment/submit`
* **Method**: `POST`
* **Params (Body)**:
  * `schedule_id`: Int (必填)
  * `patient_id`: Int (必填)
  * `desc`: String (选填)
  * `work_date`: String (必填，前端传入具体日期字符串)
* **Response**:
  ```json
  {
    "code": 200,
    "msg": "预约成功",
    "data": { "order_id": "2025020110001" }
  }
  ```

### 4.2 我的预约列表
* **URL**: `/appointment/my_list`
* **Method**: `GET`
* **Params (Query)**:
  * `status`: Int (选填)
* **Response**:
  ```json
  {
    "code": 200,
    "data": [
      {
        "order_id": "...",
        "doctor_name": "李医生",
        "dept_name": "正畸科",
        "work_date": "2025-02-01",
        "time_info": "2025-02-01 上午",
        "patient_name": "张三",
        "status": 0,
        "status_text": "待就诊",
        "create_time": "2025-02-01 10:30"
      }
    ]
  }
  ```

### 4.3 取消预约
* **URL**: `/appointment/cancel`
* **Method**: `POST`
* **Params (Body)**:
  * `order_id`: String (必填)
  * `reason`: String (选填)
* **Response**:
  ```json
  { "code": 200, "msg": "取消成功" }
  ```

---

## 5. 就诊人管理 (Patient)

### 5.1 获取就诊人列表
* **URL**: `/patient/list`
* **Method**: `GET`
* **Response**:
  ```json
  {
    "code": 200,
    "data": [
      {
        "id": 1,
        "name": "测试",
        "phone": "138****8888",
        "relation": "本人",
        "medical_id": "L87073",
        "clinic_name": "杭州钱塘牙科医院",
        "is_default": true
      }
    ]
  }
  ```

### 5.2 创建就诊人
* **URL**: `/patient/create`
* **Method**: `POST`
* **Params (Body)**:
  * `name`: String (必填)
  * `phone`: String (必填，11位手机号)
  * `relation`: String (必填)
  * `clinic_id`: Int (选填)
* **Response**:
  ```json
  {
    "code": 200,
    "msg": "创建成功",
    "data": { "id": 1, "medical_id": "L87073" }
  }
  ```

### 5.3 删除就诊人
* **URL**: `/patient/delete`
* **Method**: `POST`
* **Params (Body)**:
  * `id`: Int (必填)
* **Response**:
  ```json
  { "code": 200, "msg": "删除成功" }
  ```

### 5.4 设置默认就诊人
* **URL**: `/patient/set_default`
* **Method**: `POST`
* **Params (Body)**:
  * `id`: Int (必填)
* **Response**:
  ```json
  { "code": 200, "msg": "设置成功" }
  ```

---

## 6. 门诊/诊所 (Clinic)

### 6.1 获取门诊列表
* **URL**: `/clinic/list`
* **Method**: `GET`
* **Response**:
  ```json
  {
    "code": 200,
    "data": [
      {"id": 2, "name": "杭州西湖口腔门诊", "address": "杭州市..."}
    ]
  }
  ```

---

## 7. 商城模块 (Shop)

### 7.1 获取商品分类
* **URL**: `/shop/categories`
* **Method**: `GET`
* **Response**:
  ```json
  { "code": 200, "data": [ { "id": 1, "name": "成人", "icon": "...", "parent_id": 0 } ] }
  ```

### 7.2 获取商品列表
* **URL**: `/shop/products`
* **Method**: `GET`
* **Params (Query)**:
  * `category_id`: Int (选填)
  * `keyword`: String (选填)
* **Response**:
  ```json
  { "code": 200, "data": [ { "id": 1, "name": "洗牙", "price": 100.0 } ] }
  ```

### 7.3 获取商品详情
* **URL**: `/shop/product/<id>`
* **Method**: `GET`
* **Response**:
  ```json
  { "code": 200, "data": { "id": 1, "name": "洗牙", "detail": "...", "images": [] } }
  ```

### 7.4 获取推荐商品
* **URL**: `/shop/recommend`
* **Method**: `GET`

### 7.5 购物车列表
* **URL**: `/shop/cart/list`
* **Method**: `GET`
* **Params (Query)**: `openid`

### 7.6 购物车添加
* **URL**: `/shop/cart/add`
* **Method**: `POST`
* **Params (Body)**: `openid`, `product_id`, `quantity`

### 7.7 购物车更新
* **URL**: `/shop/cart/update`
* **Method**: `POST`
* **Params (Body)**: `cart_id`, `quantity`

### 7.8 购物车移除
* **URL**: `/shop/cart/remove`
* **Method**: `POST`
* **Params (Body)**: `cart_id`

### 7.9 提交订单
* **URL**: `/shop/order/submit`
* **Method**: `POST`
* **Params (Body)**: `openid`, `patient_id`, `cart_ids` (Array), `remark`
* **Response**:
  ```json
  { "code": 200, "data": { "order_id": "2025020110001", "total_amount": 199.0 } }
  ```

### 7.10 订单列表
* **URL**: `/shop/order/list`
* **Method**: `GET`
* **Params (Query)**: `openid`, `status`(选填)

### 7.11 订单详情
* **URL**: `/shop/order/detail/<id>`
* **Method**: `GET`

### 7.12 取消订单
* **URL**: `/shop/order/cancel`
* **Method**: `POST`
* **Params (Body)**: `order_id`

### 7.13 管理员修改订单状态（测试用）
* **URL**: `/shop/order/admin_update_status`
* **Method**: `POST`
* **Params (Body)**: `order_id`, `status`
