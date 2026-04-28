# 故障排除指南

## 常見問題與解決方案

### 1. 安裝與依賴問題

#### 問題: `ModuleNotFoundError: No module named 'linebot'`

**症狀:** 
```
ModuleNotFoundError: No module named 'linebot'
```

**原因:** 未安裝 Python 依賴

**解決方案:**
```bash
# 確保 Python 版本 >= 3.8
python --version

# 安裝依賴
pip install -r requirements.txt

# 驗證安裝
python -c "import linebot; print(linebot.__version__)"
```

---

#### 問題: `pip: command not found`

**症狀:** 
```
pip: command not found
```

**原因:** pip 未安裝或不在 PATH 中

**解決方案 (Windows):**
```bash
# 使用 python -m pip
python -m pip install -r requirements.txt
```

**解決方案 (Mac/Linux):**
```bash
# 使用 pip3
pip3 install -r requirements.txt
```

---

#### 問題: `Permission denied: 'setup.sh'`

**症狀:**
```
Permission denied: ./setup.sh
```

**原因:** 腳本沒有執行權限

**解決方案:**
```bash
chmod +x setup.sh
./setup.sh
```

---

### 2. 配置問題

#### 問題: `KeyError: 'LINE_CHANNEL_ACCESS_TOKEN'`

**症狀:**
```
KeyError: 'LINE_CHANNEL_ACCESS_TOKEN'
File "app.py", line XX, in <module>
    LINE_CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
```

**原因:** .env 文件不存在或未配置

**解決方案:**
```bash
# 1. 複製 .env 模板
cp .env.example .env

# 2. 編輯 .env，添加你的憑證
nano .env  # 或使用你喜歡的編輯器

# 3. 驗證配置
python check_config.py
```

---

#### 問題: `Invalid signature. Please check your channel access token/channel secret`

**症狀:**
```
Invalid signature. Please check your channel access token/channel secret
```

**原因:** LINE_CHANNEL_SECRET 不正確

**解決方案:**
1. 前往 LINE Developers Console
2. 進入你的 Messaging API Channel
3. 找到 "Basic settings" 
4. 複製 **Channel Secret**
5. 更新 .env 中的 LINE_CHANNEL_SECRET
6. 重啟應用

**驗證步驟:**
```bash
python check_config.py
# 檢查 "LINE_CHANNEL_SECRET configured" 是否顯示 ✅
```

---

#### 問題: `.env: No such file or directory`

**症狀:**
```
FileNotFoundError: [Errno 2] No such file or directory: '.env'
```

**原因:** .env 文件不存在

**解決方案:**
```bash
# 複製模板
cp .env.example .env

# 編輯文件
# 在 .env 中填入:
# LINE_CHANNEL_ACCESS_TOKEN=your_token
# LINE_CHANNEL_SECRET=your_secret
# GEMINI_API_KEY=your_key (或 OPENAI_API_KEY)
```

---

### 3. LINE Bot 連接問題

#### 問題: 機器人收不到訊息

**症狀:** 發送訊息後機器人沒有回應

**診斷步驟:**
```bash
# 1. 檢查伺服器是否運行
curl http://localhost:5001/health
# 應該返回: {"status":"healthy"}

# 2. 查看伺服器日誌
# 查看運行 `python app.py` 的終端

# 3. 檢查 Webhook URL
# 在 LINE Developers > Messaging API 中驗證
```

**常見原因:**

1. **Webhook URL 不正確**
   - 應該是: `https://你的域名/callback`
   - 不應該是: `http://localhost:5001/callback` (本地測試)
   - 本地測試需要使用 ngrok 或 localhost tunneling

2. **伺服器未運行**
   ```bash
   python app.py
   # 應該看到: Running on http://0.0.0.0:5001
   ```

3. **防火牆阻止連接**
   - 確保 5001 端口開放
   - 檢查防火牆設置

**解決方案:**

**對於本地開發 (使用 ngrok):**
```bash
# 1. 下載 ngrok (https://ngrok.com/)

# 2. 運行 ngrok
ngrok http 5001

# 3. 複製 URL (例如: https://abc123.ngrok.io)

# 4. 在 LINE Developers 中設置 Webhook URL
# https://abc123.ngrok.io/callback

# 5. 啟用 Webhook
# Messaging API > Webhook URL settings > Enable
```

---

#### 問題: Webhook 返回 401 錯誤

**症狀:** LINE 返回 401 Unauthorized

**原因:** 
- LINE_CHANNEL_ACCESS_TOKEN 不正確
- 簽名驗證失敗

**解決方案:**
```bash
# 1. 驗證 Token
python check_config.py

# 2. 重新生成 Token
# LINE Developers > Messaging API > Issue new channel access token
# 複製新的 token 到 .env

# 3. 重啟應用
```

---

### 4. AI API 問題

#### 問題: `InvalidAPIKeyError` 或 `AuthenticationError`

**症狀:**
```
google.auth.exceptions.DefaultCredentialsError
或
openai.error.AuthenticationError
```

**原因:** API Key 無效或過期

**Gemini API 解決方案:**
```bash
# 1. 前往 https://makersuite.google.com/app/apikey
# 2. 點擊 "Regenerate"
# 3. 複製新的 API Key
# 4. 更新 .env 中的 GEMINI_API_KEY
# 5. 重啟應用
```

**OpenAI API 解決方案:**
```bash
# 1. 前往 https://platform.openai.com/account/api-keys
# 2. 點擊 "Create new secret key"
# 3. 複製新的 API Key
# 4. 更新 .env 中的 OPENAI_API_KEY
# 5. 確認 API 有配額 (查看 Billing)
# 6. 重啟應用
```

---

#### 問題: `No valid AI provider configured`

**症狀:** 機器人只返回 mock 回應

**原因:** 沒有配置有效的 AI API Key

**解決方案:**
1. 檢查 .env 中是否有 GEMINI_API_KEY 或 OPENAI_API_KEY
2. 確認 API Key 不是 `your_key_here` (模板值)
3. 驗證 API Key 是有效的
4. 運行: `python check_config.py`
5. 查看輸出中的 "Gemini API initialized" 或 "OpenAI API initialized"

---

### 5. 資料庫問題

#### 問題: `data/conversations.json: Permission denied`

**症狀:**
```
PermissionError: [Errno 13] Permission denied: 'data/conversations.json'
```

**原因:** 沒有寫入權限

**解決方案:**
```bash
# Linux/Mac
chmod 755 data/
chmod 644 data/conversations.json

# Windows
# 右鍵點擊文件 > 屬性 > 安全 > 編輯 > 允許完全控制
```

---

#### 問題: `json.decoder.JSONDecodeError`

**症狀:**
```
json.decoder.JSONDecodeError: Expecting value
```

**原因:** conversations.json 文件損壞

**解決方案:**
```bash
# 1. 備份文件
cp data/conversations.json data/conversations.json.bak

# 2. 重置文件
cat > data/conversations.json << 'EOF'
{}
EOF

# 3. 重啟應用
```

---

### 6. API 端點問題

#### 問題: `GET /history/<user_id>` 返回 404

**症狀:**
```
{
  "error": "Endpoint not found"
}
```

**原因:**
1. user_id 不存在（無對話記錄）
2. URL 不正確

**解決方案:**
```bash
# 1. 確認 user_id 正確
# 你可以通過以下方式獲取:
# - 查看 data/conversations.json
# - 發送訊息到機器人，機器人會自動保存

# 2. 檢查 URL 格式
# 正確: GET http://localhost:5001/history/Ucf6c6d0a9f...
# 錯誤: GET http://localhost:5001/history/user_id (不帶真實 ID)

# 3. 確認用戶已發送訊息
# 需要至少發送一條訊息到機器人，對話才會被保存
```

---

#### 問題: `DELETE /history/<user_id>` 返回 500 錯誤

**症狀:**
```
{
  "error": "Internal server error"
}
```

**原因:** 伺服器異常

**解決方案:**
```bash
# 1. 查看伺服器日誌
# 查看運行 `python app.py` 的終端，查找 "Error" 信息

# 2. 檢查文件權限
python -c "import os; print(os.access('data/conversations.json', os.W_OK))"
# 應該返回 True

# 3. 檢查 JSON 文件完整性
python -c "import json; json.load(open('data/conversations.json'))"
# 不應該拋出異常
```

---

### 7. Postman 問題

#### 問題: Postman 無法連接到 `localhost:5001`

**症狀:**
```
Error: connect ECONNREFUSED 127.0.0.1:5001
```

**原因:** 伺服器未運行

**解決方案:**
```bash
# 1. 啟動伺服器
python app.py

# 2. 驗證伺服器是否運行
curl http://localhost:5001/health

# 3. 在 Postman 中測試
# GET http://localhost:5001/health
# 應該返回 {"status":"healthy"}
```

---

#### 問題: Postman 導入集合失敗

**症狀:**
```
Failed to import collection
```

**原因:** JSON 格式不正確

**解決方案:**
```bash
# 1. 驗證 JSON 文件
python -c "import json; json.load(open('Postman_Collection.json'))"

# 2. 手動在 Postman 中創建請求
# 而不是導入集合

# 3. 或重新下載 Postman_Collection.json
```

---

### 8. 部署問題

#### 問題: Heroku 部署失敗

**症狀:**
```
remote: -----> Build failed
```

**解決方案:**
```bash
# 1. 查看完整日誌
git push heroku main --verbose

# 2. 確保 Procfile 存在
cat Procfile
# 應該包含: web: gunicorn -w 4 -b 0.0.0.0:$PORT app:app

# 3. 確保 requirements.txt 完整
# 應該包含 gunicorn

# 4. 查看 Heroku 日誌
heroku logs --tail
```

---

#### 問題: 部署後機器人不工作

**症狀:** 在 Heroku 上無法回應訊息

**原因:** 環境變數未設置

**解決方案:**
```bash
# 1. 設置環境變數
heroku config:set LINE_CHANNEL_ACCESS_TOKEN=your_token
heroku config:set LINE_CHANNEL_SECRET=your_secret
heroku config:set GEMINI_API_KEY=your_key

# 2. 驗證設置
heroku config

# 3. 更新 Webhook URL
# 在 LINE Developers 中設置為: https://your-app.herokuapp.com/callback

# 4. 查看日誌
heroku logs --tail
```

---

### 9. 測試問題

#### 問題: `test_api.py` 無法連接伺服器

**症狀:**
```
ConnectionError: Connection refused
```

**原因:** 伺服器未運行

**解決方案:**
```bash
# 終端 1: 運行伺服器
python app.py

# 終端 2: 運行測試
python test_api.py
```

---

### 10. 其他常見問題

#### 問題: 中文訊息無法正確顯示

**症狀:** 看到亂碼或問號

**原因:** 字符編碼問題

**解決方案:**
1. 確保文件用 UTF-8 編碼保存
2. 在代碼中添加: `# -*- coding: utf-8 -*-`
3. 使用 `ensure_ascii=False` 在 JSON 操作中

```python
json.dumps(data, ensure_ascii=False, indent=2)
```

---

#### 問題: 機器人太慢

**原因:** AI API 響應慢或伺服器資源不足

**解決方案:**
1. 使用異步處理
2. 實現回應緩存
3. 使用更快的 AI 模型
4. 增加伺服器資源

---

## 快速診斷清單

運行此清單來快速診斷問題:

```bash
# 1. 檢查 Python 版本
python --version  # 應該 >= 3.8

# 2. 檢查依賴
python -m pip list | grep -E "Flask|linebot|google|openai"

# 3. 檢查配置
python check_config.py

# 4. 檢查伺服器
curl http://localhost:5001/health

# 5. 檢查資料庫
python -c "import json; print(json.load(open('data/conversations.json')))"

# 6. 檢查 LINE 連接
# 手動發送訊息到機器人，檢查是否收到回應
```

---

## 需要更多幫助?

1. 查看伺服器日誌 (運行 `python app.py` 的終端)
2. 執行 `python check_config.py` 驗證配置
3. 查看 README.md 和 QUICKSTART.md
4. 查看相關文檔:
   - [LINE Bot SDK](https://line-bot-sdk-python.readthedocs.io/)
   - [Flask](https://flask.palletsprojects.com/)
   - [Gemini API](https://ai.google.dev/)
   - [OpenAI API](https://platform.openai.com/docs/)

---

## 報告問題

如果你找不到解決方案，請記錄以下信息:

1. **完整的錯誤訊息**
2. **運行的命令**
3. **環境信息:**
   - Python 版本: `python --version`
   - 操作系統
   - 安裝的包: `pip list`
4. **最近的改動**
5. **伺服器日誌輸出**

祝你解決問題! 💪
