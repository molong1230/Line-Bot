# 快速開始指南

## 5 分鐘快速設置

### 步驟 1: 安裝依賴
```bash
# Windows
setup.bat

# Mac/Linux
bash setup.sh

# 或手動安裝
pip install -r requirements.txt
```

### 步驟 2: 準備 API Keys

#### 方案 A: 使用 Gemini API (推薦快速測試)
1. 訪問 https://makersuite.google.com/app/apikey
2. 點擊 "Create API key"
3. 複製生成的 API Key

#### 方案 B: 使用 OpenAI API
1. 訪問 https://platform.openai.com/account/api-keys
2. 點擊 "Create new secret key"
3. 複製生成的 API Key

### 步驟 3: 配置環境變數
```bash
# 複製模板
cp .env.example .env

# 編輯 .env 並填入：
# LINE_CHANNEL_ACCESS_TOKEN=你的token
# LINE_CHANNEL_SECRET=你的secret
# GEMINI_API_KEY=你的key (或 OPENAI_API_KEY)
```

### 步驟 4: 驗證配置
```bash
python check_config.py
```

### 步驟 5: 啟動應用
```bash
python app.py
```

應用將在 `http://localhost:5001` 運行

---

## LINE Bot 設置

### 1. 創建 LINE Bot

1. 前往 https://developers.line.biz/zh-hant/
2. 用 LINE 帳號登錄
3. 點擊 "Create a provider"
4. 點擊 "Create a channel" → "Messaging API"
5. 填入基本資訊：
   - Channel name: `你的聊天機器人名稱` (必須包含學號或姓名)
   - Channel description: 描述
   - Category: Bot
   - Subcategory: Chatbot

### 2. 獲取 Credentials

1. 進入 "Messaging API" 設定
2. 複製 **Channel Access Token** (長期)
3. 複製 **Channel Secret**

### 3. 設定 Webhook URL

1. 在 LINE Developers 中找到 "Webhook URL" 設定
2. 填入: `https://你的域名/callback`
3. 啟用 Webhook

### 4. 加入機器人為好友

1. 掃描 Messaging API 設定中的 QR Code
2. 或點擊 "Bot basic ID" 複製 ID，在 LINE 中搜尋

---

## 測試

### 本地測試

```bash
# 終端 1: 啟動應用
python app.py

# 終端 2: 運行測試
python test_api.py
```

### Postman 測試

1. 打開 Postman
2. 導入 `Postman_Collection.json`
3. 將請求中的 user_id 替換為你的 LINE User ID
4. 發送請求測試

要取得你的 LINE User ID:
- 發送任何消息到你的機器人
- 查看伺服器日誌或檢查 `data/conversations.json`

### 手動 cURL 測試

```bash
# 獲取歷史對話
curl http://localhost:5001/history/your_user_id

# 刪除歷史對話
curl -X DELETE http://localhost:5001/history/your_user_id
```

---

## 常見問題解決

### 問題: `ModuleNotFoundError: No module named 'linebot'`
**解決:** 運行 `pip install -r requirements.txt`

### 問題: 機器人無法回應
**檢查清單:**
- [ ] .env 文件已配置
- [ ] LINE_CHANNEL_ACCESS_TOKEN 正確
- [ ] LINE_CHANNEL_SECRET 正確
- [ ] Webhook URL 正確配置
- [ ] 伺服器在運行 (`python app.py`)
- [ ] AI API Key 有效

### 問題: Webhook 返回 401 錯誤
**解決:**
1. 檢查 Channel Access Token 是否正確
2. 檢查 Channel Secret 是否正確
3. 重新生成 Token (Channel Access Token)

### 問題: GET/DELETE 請求返回 404
**解決:**
- 確保 user_id 正確
- 確認用戶已發送過消息
- 檢查 `data/conversations.json` 文件

---

## 結構說明

```
line bot/
├── app.py                    # 主應用 (Flask)
├── ai_service.py             # AI 集成 (Gemini/OpenAI)
├── database.py               # 對話存儲
├── check_config.py           # 配置檢查工具
├── test_api.py               # API 測試腳本
├── Postman_Collection.json   # Postman 導入集合
├── requirements.txt          # Python 依賴
├── .env.example              # 環境變數模板
├── .gitignore                # Git 忽略文件
├── README.md                 # 完整文檔
├── QUICKSTART.md             # 本文件
├── data/
│   └── conversations.json    # 對話歷史
└── setup.{bat|sh}            # 安裝腳本
```

---

## 下一步

完成設置後：

1. ✅ 向機器人發送消息測試
2. ✅ 使用 Postman 測試 GET/DELETE API
3. ✅ 檢查 `data/conversations.json` 查看存儲的對話
4. ✅ 部署到生產環境 (Heroku, AWS, 等)

---

## 部署到 Heroku (可選)

```bash
# 登錄 Heroku
heroku login

# 創建應用
heroku create your-app-name

# 設置環境變數
heroku config:set LINE_CHANNEL_ACCESS_TOKEN=...
heroku config:set LINE_CHANNEL_SECRET=...
heroku config:set GEMINI_API_KEY=...

# 部署
git push heroku main

# 設置 Webhook URL 為: https://your-app-name.herokuapp.com/callback
```

---

## 需要幫助？

- 查看 `README.md` 了解更多詳情
- 檢查伺服器日誌 (運行 `python app.py` 的終端)
- 驗證 `.env` 配置: `python check_config.py`

祝你使用愉快! 🎉
