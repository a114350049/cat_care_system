# 貓咪照顧管理系統 - API 設計與關聯圖

## 1. API 端點設計

### 1.1 用戶相關 API

#### POST /api/v1/users/register
**功能**：用戶註冊
```
請求體：
{
  "username": "string",
  "email": "string",
  "password": "string",
  "phone": "string (可選)"
}

響應：
{
  "user_id": "int",
  "username": "string",
  "email": "string",
  "message": "註冊成功"
}

HTTP 狀態碼：201 Created
```

#### POST /api/v1/users/login
**功能**：用戶登錄
```
請求體：
{
  "email": "string",
  "password": "string"
}

響應：
{
  "user_id": "int",
  "token": "jwt_token",
  "username": "string"
}

HTTP 狀態碼：200 OK
```

#### GET /api/v1/users/{user_id}
**功能**：獲取用戶信息
```
響應：
{
  "user_id": "int",
  "username": "string",
  "email": "string",
  "phone": "string",
  "created_at": "datetime"
}

HTTP 狀態碼：200 OK
```

#### PUT /api/v1/users/{user_id}
**功能**：更新用戶信息
```
請求體：
{
  "username": "string (可選)",
  "phone": "string (可選)"
}

HTTP 狀態碼：200 OK
```

---

### 1.2 貓咪管理 API

#### POST /api/v1/cats
**功能**：添加新貓咪
```
請求體：
{
  "name": "string",
  "breed": "string",
  "birth_date": "date",
  "weight": "float",
  "gender": "enum(M/F)",
  "color": "string (可選)",
  "health_conditions": "string (可選)"
}

響應：
{
  "cat_id": "int",
  "user_id": "int",
  "name": "string",
  "created_at": "datetime"
}

HTTP 狀態碼：201 Created
```

#### GET /api/v1/cats
**功能**：獲取用戶的所有貓咪
```
響應：
{
  "cats": [
    {
      "cat_id": "int",
      "name": "string",
      "breed": "string",
      "weight": "float",
      "age_years": "float"
    }
  ]
}

HTTP 狀態碼：200 OK
```

#### GET /api/v1/cats/{cat_id}
**功能**：獲取特定貓咪詳細信息
```
響應：
{
  "cat_id": "int",
  "name": "string",
  "breed": "string",
  "birth_date": "date",
  "weight": "float",
  "gender": "string",
  "color": "string",
  "health_conditions": "string",
  "age_years": "float"
}

HTTP 狀態碼：200 OK
```

#### PUT /api/v1/cats/{cat_id}
**功能**：更新貓咪信息
```
請求體：
{
  "weight": "float (可選)",
  "health_conditions": "string (可選)"
}

HTTP 狀態碼：200 OK
```

#### DELETE /api/v1/cats/{cat_id}
**功能**：刪除貓咪記錄
```
HTTP 狀態碼：204 No Content
```

---

### 1.3 進食記錄 API

#### POST /api/v1/feeding-records
**功能**：添加進食記錄
```
請求體：
{
  "cat_id": "int",
  "feeding_date": "date",
  "feeding_time": "time",
  "food_type": "enum(wet/dry/mixed/treat/other)",
  "amount_grams": "float",
  "food_brand": "string (可選)",
  "notes": "string (可選)"
}

響應：
{
  "record_id": "int",
  "cat_id": "int",
  "created_at": "datetime"
}

HTTP 狀態碼：201 Created
```

#### GET /api/v1/feeding-records/{cat_id}
**功能**：獲取貓咪的進食記錄
```
查詢參數：
- start_date: date (可選)
- end_date: date (可選)
- limit: int (默認30)
- offset: int (默認0)

響應：
{
  "total": "int",
  "records": [
    {
      "record_id": "int",
      "feeding_date": "date",
      "feeding_time": "time",
      "food_type": "string",
      "amount_grams": "float",
      "notes": "string"
    }
  ]
}

HTTP 狀態碼：200 OK
```

#### DELETE /api/v1/feeding-records/{record_id}
**功能**：刪除進食記錄
```
HTTP 狀態碼：204 No Content
```

---

### 1.4 健康指標 API

#### GET /api/v1/health-metrics/{cat_id}
**功能**：獲取貓咪的健康指標
```
查詢參數：
- days: int (默認7, 範圍: 7/30/90)

響應：
{
  "cat_id": "int",
  "period_days": "int",
  "metrics": [
    {
      "date": "date",
      "daily_intake_grams": "float",
      "feeding_frequency": "int",
      "regularity_score": "float (0-100)",
      "intake_variation": "float (%)"
    }
  ],
  "average_intake": "float",
  "average_frequency": "float",
  "average_regularity": "float"
}

HTTP 狀態碼：200 OK
```

#### GET /api/v1/health-metrics/{cat_id}/trend
**功能**：獲取健康指標趨勢
```
響應：
{
  "cat_id": "int",
  "trend_7days": {...},
  "trend_30days": {...},
  "trend_90days": {...}
}

HTTP 狀態碼：200 OK
```

---

### 1.5 健康評估 API

#### GET /api/v1/health-assessments/{cat_id}
**功能**：獲取貓咪的最新健康評估
```
響應：
{
  "assessment_id": "int",
  "cat_id": "int",
  "assessment_date": "date",
  "physical_score": "int (0-100)",
  "psychological_score": "int (0-100)",
  "overall_health_score": "int (0-100)",
  "risk_level": "enum(normal/caution/warning/critical)",
  "risk_factors": "string",
  "recommendations": "string"
}

HTTP 狀態碼：200 OK
```

#### GET /api/v1/health-assessments/{cat_id}/history
**功能**：獲取健康評估歷史
```
查詢參數：
- limit: int (默認12)

響應：
{
  "assessments": [
    {
      "assessment_id": "int",
      "assessment_date": "date",
      "overall_health_score": "int",
      "risk_level": "string"
    }
  ]
}

HTTP 狀態碼：200 OK
```

#### POST /api/v1/health-assessments/{cat_id}/regenerate
**功能**：重新生成健康評估
```
響應：
{
  "message": "評估已生成",
  "assessment": {...}
}

HTTP 狀態碼：201 Created
```

---

### 1.6 通知 API

#### GET /api/v1/notifications/{cat_id}
**功能**：獲取貓咪的通知
```
查詢參數：
- unread_only: boolean (默認false)
- limit: int (默認20)

響應：
{
  "total": "int",
  "unread_count": "int",
  "notifications": [
    {
      "notif_id": "int",
      "type": "string",
      "title": "string",
      "message": "string",
      "severity": "string",
      "is_read": "boolean",
      "created_at": "datetime"
    }
  ]
}

HTTP 狀態碼：200 OK
```

#### PUT /api/v1/notifications/{notif_id}/read
**功能**：標記通知為已讀
```
HTTP 狀態碼：200 OK
```

#### DELETE /api/v1/notifications/{notif_id}
**功能**：刪除通知
```
HTTP 狀態碼：204 No Content
```

---

## 2. API 關聯圖

```
┌─────────────────────────────────────────────────────────────┐
│                  用戶認證層                                 │
│  POST /users/register  |  POST /users/login                 │
└─────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────┐
│                  用戶管理層                                 │
│  GET /users/{id}  |  PUT /users/{id}                        │
└─────────────────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────────┐
│                  貓咪管理層                                 │
│  POST /cats  |  GET /cats  |  PUT /cats/{id}               │
└─────────────────────────────────────────────────────────────┘
         │              │              │
         ▼              ▼              ▼
    ┌─────────┐   ┌──────────┐   ┌──────────────┐
    │進食記錄  │   │健康指標  │   │健康評估      │
    │API      │   │API       │   │API           │
    └─────────┘   └──────────┘   └──────────────┘
         │              │              │
         └──────────────┼──────────────┘
                        ▼
              ┌──────────────────┐
              │    通知 API       │
              │ 風險預警與提醒   │
              └──────────────────┘
```

---

## 3. API 流程交互圖

### 3.1 進食記錄流程
```
用戶提交進食記錄
        │
        ▼
POST /feeding-records
        │
        ▼
數據驗證 ─── 失敗 ──→ 返回 400 Bad Request
        │
        │ 成功
        ▼
保存到 feeding_records 表
        │
        ▼
觸發健康指標計算
        │
        ▼
PUT /health-metrics (更新)
        │
        ▼
觸發健康評估引擎
        │
        ▼
POST /health-assessments (生成新評估)
        │
        ▼
檢查是否有風險
   ├─ 是 → 生成通知
   │       POST /notifications
   │
   └─ 否 → 返回 201 Created
```

### 3.2 健康評估流程
```
定期（每日/每周）觸發或用戶手動觸發
        │
        ▼
GET /health-metrics/{cat_id}
        │
        ▼
計算健康指標
  ├─ 進食量評估
  ├─ 進食規律評估
  ├─ 進食習慣變化評估
        │
        ▼
評估身體健康
  ├─ 進食量正常性
  ├─ 體重變化
  ├─ 進食頻率
        │
        ▼
評估心理健康
  ├─ 進食規律性
  ├─ 進食習慣穩定性
  ├─ 異常行為檢測
        │
        ▼
計算綜合健康評分
        │
        ▼
確定風險等級
        │
        ▼
POST /health-assessments (保存)
        │
        ▼
返回 201 Created
```

---

## 4. 錯誤響應格式

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": "string (可選)"
  }
}
```

**常見錯誤碼**：
- `400 Bad Request` - 請求格式錯誤
- `401 Unauthorized` - 未授權
- `403 Forbidden` - 禁止訪問
- `404 Not Found` - 資源不存在
- `409 Conflict` - 衝突（如重複的用戶名）
- `500 Internal Server Error` - 服務器錯誤

---

## 下一步
- [x] 系統架構設計
- [x] 數據庫設計 (類別圖)
- [x] API 設計 (關聯圖)
- [ ] 業務流程設計 (流程圖)
