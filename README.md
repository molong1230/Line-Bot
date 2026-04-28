# LINE Chatbot with Generative AI

一個整合 Gemini 或 OpenAI API 的 LINE 聊天機器人，具備上下文記憶和對話歷史管理功能。

## 功能特性

✅ **整合 Gemini 或 OpenAI API** - 選擇你偏好的 AI 服務  
✅ **上下文記憶** - 機器人能記住對話歷史並給出相關回應  
✅ **訊息收發** - 正常接收和回覆 LINE 訊息  
✅ **對話歷史管理** - 儲存、查詢和刪除對話記錄  
✅ **RESTful API** - 提供 GET 和 DELETE API 端點  

## 系統需求

- Python 3.8 或更高版本
- LINE Bot 帳戶和 Channel credentials
- Gemini API Key 或 OpenAI API Key

## 安裝步驟

### 1. 複製項目和安裝依賴

```bash
cd line\ bot
pip install -r requirements.txt
```

### 2. 設置 LINE Bot

a) 登錄 [LINE Developers Console](https://developers.line.biz/zh-hant/)  
b) 創建新的 Messaging API Channel  
c) 獲取 Channel Access Token 和 Channel Secret  
d) 設置 Webhook URL (例如: `https://your-domain.com/callback`)  

### 3. 獲取 AI API Key

#### 選項 A: 使用 Gemini API
1. 前往 [Google AI Studio](https://makersuite.google.com/app/apikey)
2. 創建新的 API Key
3. 複製 API Key

#### 選項 B: 使用 OpenAI API
1. 前往 [OpenAI Platform](https://platform.openai.com/account/api-keys)
2. 創建新的 API Key
3. 複製 API Key

### 4. 配置環境變數

複製 `.env.example` 為 `.env`：
```bash
cp .env.example .env
```

編輯 `.env` 文件，填入你的憑證：
```env
# LINE Bot Configuration
LINE_CHANNEL_ACCESS_TOKEN=your_channel_access_token_here
LINE_CHANNEL_SECRET=your_channel_secret_here

# 選擇一個 AI Provider
# Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# 或 OpenAI API
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

# Server Configuration
PORT=5001
DEBUG=True
```

## 運行應用

### 本地開發

```bash
python app.py
```

應用將運行在 `http://localhost:5001`

### 生產部署

```bash
gunicorn -w 4 -b 0.0.0.0:5001 app.py
```

## API 端點

### 1. Webhook 端點 (LINE 使用)
- **POST** `/callback` - LINE 訊息 webhook

### 2. 健康檢查
- **GET** `/health` - 檢查伺服器狀態

### 3. 對話歷史 - 查詢
- **GET** `/history/<user_id>` - 獲取指定用戶的對話歷史

**例子:**
```bash
curl -X GET http://localhost:5001/history/Ucf6c6d0a9fdf0402140213388cb6eb75b8c24
```

**回應:**
```json
{
  "user_id": "Ucf6c6d0a9fdf0402140213388cb6eb75b8c24",
  "history": [
    {
      "id": "uuid-string",
      "user_message": "你好",
      "ai_response": "你好！很高興認識你。",
      "timestamp": "2024-04-27T10:30:45.123456"
    }
  ]
}
```

### 4. 對話歷史 - 刪除
- **DELETE** `/history/<user_id>` - 刪除指定用戶的對話歷史

**例子:**
```bash
curl -X DELETE http://localhost:5001/history/Ucf6c6d0a9fdf0402140213388cb6eb75b8c24
```

**回應:**
```json
{
  "message": "History deleted successfully.",
  "user_id": "Ucf6c6d0a9fdf0402140213388cb6eb75b8c24"
}
```

## 使用 Postman 測試

1. 打開 Postman
2. 創建新的 GET 請求
3. 輸入 URL: `http://localhost:5001/history/<user_id>`
4. 點擊 Send

對於 DELETE 請求，改變方法為 DELETE，其他步驟相同。

## 項目結構

```
line bot/
├── app.py                 # 主要 Flask 應用程序
├── ai_service.py          # AI 服務 (Gemini/OpenAI)
├── database.py            # 數據庫服務
├── requirements.txt       # Python 依賴
├── .env.example          # 環境變數模板
├── .env                  # 環境變數 (不要提交)
├── data/
│   └── conversations.json # 對話歷史存儲
└── README.md             # 本文件
```

## 常見問題

### Q: 如何選擇 Gemini 或 OpenAI？
**A:** 只需在 `.env` 中設置相應的 API Key。應用會自動檢測並使用配置的服務。

### Q: 機器人無法回應訊息？
**A:** 
- 檢查 LINE_CHANNEL_ACCESS_TOKEN 和 LINE_CHANNEL_SECRET 是否正確
- 檢查 Webhook URL 是否正確配置
- 檢查伺服器是否能從 LINE 伺服器訪問

### Q: API 返回 404 錯誤？
**A:** 確保 user_id 是正確的。你可以從 LINE 應用程式中獲取。

## 安全提示

⚠️ **重要:**
- 不要在版本控制中提交 `.env` 文件
- 不要分享你的 API Keys
- 在生產環境中使用強密碼和 HTTPS

## 開發者

此專案用於 HW3 作業。

## 許可證

MIT License
