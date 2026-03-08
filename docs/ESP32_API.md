# ESP32 与云端 API 对接说明

## 1. 基础信息

- **Base URL**：部署后的服务器地址，例如 `http://你的公网IP:8000` 或 `https://你的域名`
- **设备标识**：每个 ESP32 使用固定 `device_id`（如 MAC 或自定义字符串），用于区分用户

## 2. 推荐流程（与方案对应）

1. **上电/首次使用**：`GET /api/user/check?device_id=xxx`  
   - 若返回 `exists: false` → 调用 `POST /api/user` 创建用户  
   - 若返回 `need_asr_input: true` → 引导用户语音录入体脂，再调用 `POST /api/user/body-fat`
2. **可选**：设置饮食计划 `PUT /api/diet?device_id=xxx`（若未设置则默认 2000 kcal/日）
3. **每次拍照**：`POST /api/infer/upload` 上传图片 + `device_id`
4. 根据返回的 `should_buzz` 控制蜂鸣器；若需下一餐建议则调 `POST /api/suggest/next-meal`

---

## 3. 接口说明（ESP32 侧）

### 3.1 上传图片并获取识别与超标结果

**请求**

- 方法：`POST`
- URL：`{BaseURL}/api/infer/upload?device_id=你的设备ID`
- Content-Type：`multipart/form-data`
- Body：表单字段名为 `image`，值为图片文件（JPEG 推荐）

**示例（Arduino/ESP32 思路）**

- 使用 `HTTPClient` 或 `WiFiClient` + `HTTPClient`
- 构建 multipart：先写 boundary，再写 `Content-Disposition: form-data; name="image"; filename="photo.jpg"` 及图片二进制，最后写 boundary 结束

**响应示例**

```json
{
  "foods": [
    {"name": "米饭", "calorie_kcal": 130, "protein_g": 2.7, "carb_g": 28, "fat_g": 0.3},
    {"name": "炒青菜", "calorie_kcal": 45, "protein_g": 2, "carb_g": 5, "fat_g": 2}
  ],
  "total_calorie_kcal": 175,
  "total_protein_g": 4.7,
  "total_carb_g": 33,
  "total_fat_g": 2.3,
  "over_single_limit": false,
  "over_daily_limit": false,
  "should_buzz": false
}
```

**蜂鸣器逻辑**

- `should_buzz == true` → 本次单餐或当日热量超标（或营养失衡扩展逻辑），触发蜂鸣器告警
- 建议：短鸣 1–3 声或间歇鸣叫，避免长鸣

---

### 3.2 用户校验

- **GET** `{BaseURL}/api/user/check?device_id=xxx`
- 响应：`exists`、`has_body_fat`、`need_asr_input`、`user_id`（存在时）

---

### 3.3 创建用户

- **POST** `{BaseURL}/api/user`  
- Body（JSON）：`{"device_id": "xxx"}`
- 响应中有 `id`（即 `user_id`），后续体脂录入和饮食计划会用到

---

### 3.4 体脂录入（ASR 后落库）

- **POST** `{BaseURL}/api/user/body-fat?user_id=用户ID`  
- Body（JSON）：`{"body_fat_rate": 22.5, "weight_kg": 70, "height_cm": 175, "source": "asr"}`
- 至少填 `body_fat_rate`，其余可选

---

### 3.5 饮食计划（可选）

- 设置：**PUT** `{BaseURL}/api/diet?device_id=xxx`  
  Body：`{"daily_calorie_kcal": 2000, "protein_ratio": 0.25, "carb_ratio": 0.5, "fat_ratio": 0.25, "single_meal_calorie_limit": 700}`
- 查询：**GET** `{BaseURL}/api/diet?device_id=xxx`

---

### 3.6 下一餐建议（超标后可选）

- **POST** `{BaseURL}/api/suggest/next-meal?device_id=xxx&current_meal_calorie_kcal=900&food_names_eaten=米饭,炒青菜`
- 可选 Query：`preferences=不要辣`
- 响应：`ingredients`（食材列表）、`suggestion_text`、`suggested_calorie_range`

ESP32 可解析后通过屏幕或语音播报给用户。

---

## 4. 错误处理

- HTTP 4xx/5xx：检查返回 JSON 中的 `detail` 或 body 文本
- 网络超时：建议上传超时 15–30s，根据图片大小和网络调整
- 若 `POST /api/infer/upload` 返回 422：检查是否带 `device_id`、是否使用 `multipart/form-data` 且字段名为 `image`

---

## 5. 小结

| 功能           | 接口 | 蜂鸣器/行为 |
|----------------|------|-------------|
| 拍照识别+超标  | `POST /api/infer/upload` | 看 `should_buzz` |
| 用户/体脂      | `/api/user/check`、`/api/user`、`/api/user/body-fat` | 无 |
| 下一餐建议     | `POST /api/suggest/next-meal` | 可屏幕/语音展示 |
