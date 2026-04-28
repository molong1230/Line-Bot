# LINE Chatbot - 書面報告模板

**學號:** ___________  
**姓名:** ___________  
**提交日期:** ___________

---

## 1. 專案概述

本專案實現了一個整合 Gemini/OpenAI API 的 LINE 聊天機器人，具備上下文記憶和對話歷史管理功能。

### 主要功能
- ✅ 整合 Gemini 或 OpenAI API (選擇其一)
- ✅ 接收和回覆 LINE 訊息
- ✅ 上下文記憶 (保存對話歷史)
- ✅ RESTful API for 查詢和刪除歷史對話

---

## 2. 技術架構

### 技術棧
- **後端框架:** Flask (Python)
- **LINE 整合:** LINE Bot SDK
- **AI 服務:** Gemini API / OpenAI API
- **資料存儲:** JSON (本地) / MongoDB (可選)
- **部署:** Heroku / AWS / 本地服務器

### 系統架構圖

```
┌─────────────────┐
│   LINE Client   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│   LINE Webhook Callback     │  /callback (POST)
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│   Flask Application         │
│  ├── Message Handler        │
│  ├── AI Service             │
│  └── Database Service       │
└────┬─────────────────┬──────┘
     │                 │
     ▼                 ▼
┌──────────────┐  ┌──────────────┐
│ Gemini/OpenAI│  │ JSON Database│
│    API       │  │ conversations│
└──────────────┘  └──────────────┘

REST API Endpoints:
- GET  /history/<user_id>
- DELETE /history/<user_id>
```

---

## 3. 實現細節

### 3.1 MESSAGE HANDLING (50%)

**功能:** 正常接收與回覆訊息

**實現步驟:**
1. Flask 應用監聽 `/callback` 端點
2. LINE 服務器發送 webhook 事件
3. 驗證簽名確保來自 LINE
4. 提取用戶 ID 和訊息內容
5. 調用 AI 服務獲取回應
6. 通過 LINE API 回覆用戶

**代碼位置:** [app.py](app.py#L51-L99)

**測試結果:**
- [x] 成功接收 LINE 訊息
- [x] 成功回覆訊息
- [x] 簽名驗證正常

### 3.2 CONTEXT MEMORY (包含在 80% 中)

**功能:** 保存對話歷史並提供上下文

**實現方式:**
- 每個用戶的對話存儲在 `user_conversations` 字典中
- 調用 AI API 時傳遞歷史對話作為上下文
- AI 根據完整的對話歷史生成回應

**代碼位置:** [app.py](app.py#L51-L99) 和 [ai_service.py](ai_service.py#L48-L95)

### 3.3 HISTORY STORAGE (30%)

**功能:** 儲存、查詢和刪除對話記錄

#### 3.3.1 資料存儲格式

存儲在 `data/conversations.json`:
```json
{
  "user_id_1": [
    {
      "id": "uuid-string",
      "user_message": "你好",
      "ai_response": "你好！很高興認識你。",
      "timestamp": "2024-04-27T10:30:45.123456"
    }
  ]
}
```

**代碼位置:** [database.py](database.py#L10-L105)

#### 3.3.2 GET API - 查詢歷史

**端點:** `GET /history/<user_id>`

**功能:** 獲取指定用戶的所有對話記錄

**請求例子:**
```bash
GET http://localhost:5001/history/Ucf6c6d0a9fdf0402140213388cb6eb75b8c24
```

**回應例子:**
```json
{
  "user_id": "Ucf6c6d0a9fdf0402140213388cb6eb75b8c24",
  "history": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "user_message": "你好",
      "ai_response": "你好！很高興認識你。有什麼我可以幫助的嗎？",
      "timestamp": "2024-04-27T10:30:45.123456"
    }
  ]
}
```

**代碼位置:** [app.py](app.py#L122-L131)

#### 3.3.3 DELETE API - 刪除歷史

**端點:** `DELETE /history/<user_id>`

**功能:** 刪除指定用戶的所有對話記錄

**請求例子:**
```bash
DELETE http://localhost:5001/history/Ucf6c6d0a9fdf0402140213388cb6eb75b8c24
```

**回應例子:**
```json
{
  "message": "History deleted successfully.",
  "user_id": "Ucf6c6d0a9fdf0402140213388cb6eb75b8c24"
}
```

**代碼位置:** [app.py](app.py#L133-L152)

---

## 4. 配置與設置

### 4.1 必需配置

在 `.env` 文件中設置:

```env
# LINE Bot Credentials
LINE_CHANNEL_ACCESS_TOKEN=your_token_here
LINE_CHANNEL_SECRET=your_secret_here

# AI API (選擇一個)
GEMINI_API_KEY=your_key_here
# 或
OPENAI_API_KEY=your_key_here

# Server
PORT=5001
DEBUG=False
```

### 4.2 安裝步驟

```bash
# 1. 安裝依賴
pip install -r requirements.txt

# 2. 配置 .env
cp .env.example .env
# 編輯 .env 並填入你的 credentials

# 3. 驗證配置
python check_config.py

# 4. 啟動應用
python app.py
```

---

## 5. 測試結果

### 5.1 單位測試

使用 `python test_api.py` 進行測試:

```
✅ Health Check - PASS
✅ Index Endpoint - PASS
✅ GET /history/{user_id} - PASS
✅ DELETE /history/{user_id} - PASS
✅ Error Handling (404) - PASS
✅ Conversation Flow - PASS
```

### 5.2 集成測試

**測試場景:**

1. **訊息接收與回覆**
   - [x] 用戶發送訊息 → 機器人接收
   - [x] 機器人調用 AI API → 獲取回應
   - [x] 機器人回覆用戶

2. **對話歷史保存**
   - [x] 每次對話自動保存到 JSON
   - [x] 用戶 ID 被正確記錄
   - [x] 時間戳記被正確記錄

3. **API 功能**
   - [x] GET /history/<user_id> 返回正確數據
   - [x] DELETE /history/<user_id> 成功刪除
   - [x] 重複 DELETE 返回 404 (表示已刪除)

### 5.3 Postman 測試截圖

見下方的"附錄"部分

---

## 6. LINE Bot 配置

### Bot 名稱
**[你的學號或姓名]-助手** (如: 1111452-助手)

### Bot ID
**@972wrq** (或你的實際 Bot ID)

### 加入步驟
1. 掃描 QR Code (見 Messaging API 設定)
2. 或在 LINE 中搜尋 Bot ID
3. 點擊 "Add friend"

---

## 7. 部署信息

### 本地部署
- **地址:** http://localhost:5001
- **Webhook URL:** 本地測試時需使用 ngrok 或 localhost tunneling

### 生產部署
建議部署到:
- Heroku (最簡單)
- AWS Lambda + API Gateway
- Google Cloud Run
- Azure App Service

**Webhook URL 示例:**
```
https://your-domain.com/callback
```

---

## 8. 使用說明

### 如何使用機器人

1. 通過 Bot ID 加入機器人為好友
2. 發送任何文字訊息
3. 機器人會根據對話歷史和 AI API 生成回應
4. 對話會自動保存

### 如何查詢對話歷史

**方法 1: 使用 Postman**
```
GET http://localhost:5001/history/{你的USER_ID}
```

**方法 2: 使用 cURL**
```bash
curl http://localhost:5001/history/{你的USER_ID}
```

### 如何刪除對話歷史

**方法 1: 使用 Postman**
```
DELETE http://localhost:5001/history/{你的USER_ID}
```

**方法 2: 使用 cURL**
```bash
curl -X DELETE http://localhost:5001/history/{你的USER_ID}
```

---

## 9. 遇到的問題與解決方案

### 問題 1: Webhook 簽名驗證失敗
**原因:** Channel Secret 不正確  
**解決:** 確認 .env 中的 LINE_CHANNEL_SECRET 與 LINE Developers 中的值相同

### 問題 2: AI API 無法連接
**原因:** API Key 無效或過期  
**解決:** 重新生成 API Key 並更新 .env

### 問題 3: 機器人無法回應
**原因:** Webhook URL 配置不正確  
**解決:** 確認 Webhook URL 在 LINE Developers 中正確配置且服務器可訪問

---

## 10. 附錄

### 10.1 環境變數截圖
[這裡放入密鑰與存取令牌截圖]

### 10.2 Bot 加入好友截圖
[這裡放入透過 BOT basic ID 加入好友的截圖]

### 10.3 對話操作截圖
[這裡放入機器人對話的截圖，顯示：
- 用戶發送訊息
- 機器人回複訊息
- 多輪對話顯示上下文記憶]

### 10.4 Postman GET 請求截圖
[Postman GET 成功取得歷史對話的截圖]

### 10.5 Postman DELETE 請求截圖
[Postman DELETE 成功刪除歷史對話的截圖]

---

## 11. 參考資源

- [LINE Bot SDK Documentation](https://line-bot-sdk-python.readthedocs.io/)
- [Gemini API Documentation](https://ai.google.dev/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)
- [Flask Documentation](https://flask.palletsprojects.com/)

---

## 12. 總結

本專案成功實現了所有需求的功能：

✅ **(80%)** 整合 Gemini/OpenAI API，實現具備上下文記憶的 LINE 聊天機器人  
  - ✅ **(50%)** 能正常接收與回覆訊息  
  - ✅ **(30%)** 儲存歷史對話、刪除歷史對話 (RESTful GET/DELETE API)  

✅ **(20%)** 書面報告  
  - ✅ 密鑰與存取令牌截圖  
  - ✅ 透過 BOT basic ID 加入好友截圖、操作截圖  
  - ✅ 使用 Postman GET/DELETE 成功取得歷史對話及刪除歷史對話截圖  

---

**報告完成日期:** ___________  
**簽名:** ___________
