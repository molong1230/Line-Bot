# 開發指南

## 項目結構

```
line bot/
├── app.py                    # 主 Flask 應用，包含 webhook 處理和 API 端點
├── ai_service.py             # AI 服務抽象層，支持 Gemini 和 OpenAI
├── database.py               # 資料庫服務，處理對話存儲
├── check_config.py           # 配置驗證工具
├── test_api.py               # API 測試腳本
├── requirements.txt          # Python 依賴列表
├── .env.example              # 環境變數模板
├── .env                      # 環境變數 (本地，不提交)
├── .gitignore                # Git 忽略規則
├── README.md                 # 完整文檔
├── QUICKSTART.md             # 快速開始指南
├── DEVELOPMENT.md            # 本文件
├── REPORT_TEMPLATE.md        # 報告模板
├── Procfile                  # Heroku 部署配置
├── Postman_Collection.json   # Postman API 集合
├── setup.bat                 # Windows 安裝腳本
├── setup.sh                  # Linux/Mac 安裝腳本
└── data/
    └── conversations.json    # 對話歷史存儲
```

## 核心模塊說明

### 1. app.py - 主應用程序

**責任:**
- Flask 伺服器初始化
- LINE Webhook 處理
- API 路由定義
- 錯誤處理

**主要函數:**
- `callback()` - LINE Webhook 端點
- `handle_message()` - 訊息事件處理
- `get_history()` - GET API
- `delete_history()` - DELETE API

### 2. ai_service.py - AI 服務層

**責任:**
- 自動檢測可用的 AI 提供商
- 統一的 AI 接口
- 上下文管理

**主要類:**
- `AIService` - 主服務類
  - `detect_provider()` - 自動檢測 Gemini/OpenAI
  - `get_response()` - 獲取 AI 回應
  - `_get_gemini_response()` - Gemini 實現
  - `_get_openai_response()` - OpenAI 實現
  - `_get_mock_response()` - Mock 回應 (無 API Key 時)

### 3. database.py - 資料庫服務

**責任:**
- 對話歷史存儲
- 查詢和刪除操作
- 資料持久化

**主要類:**
- `Database` - JSON 文件存儲實現
  - `save_conversation()` - 保存對話
  - `get_conversation_history()` - 查詢歷史
  - `delete_conversation_history()` - 刪除歷史
- `MongoDBDatabase` - MongoDB 實現 (可選)

## 開發工作流

### 添加新功能

1. **在 app.py 中添加新路由:**
```python
@app.route("/new-endpoint", methods=['POST'])
def new_endpoint():
    # 實現邏輯
    pass
```

2. **在 ai_service.py 中擴展 AI 功能:**
```python
def new_ai_feature(self, param):
    # 新的 AI 功能
    pass
```

3. **在 database.py 中添加資料庫操作:**
```python
def new_database_operation(self, data):
    # 新的資料庫操作
    pass
```

4. **在 test_api.py 中添加測試:**
```python
def test_new_feature():
    # 測試新功能
    pass
```

### 測試流程

```bash
# 1. 運行配置檢查
python check_config.py

# 2. 運行 API 測試
python test_api.py

# 3. 本地測試
python app.py
# 在另一個終端: curl http://localhost:5001/health
```

## 常見開發任務

### 任務 1: 支持新的 AI 提供商

**步驟:**
1. 在 `ai_service.py` 中的 `detect_provider()` 中添加檢查
2. 在 `initialize_client()` 中添加初始化邏輯
3. 實現 `_get_<provider>_response()` 方法
4. 在 `get_response()` 中添加分支

### 任務 2: 更改資料儲存方式

**從 JSON 切換到 MongoDB:**
1. 編輯 `app.py` 中的 `from database import Database`
2. 改為 `from database import MongoDBDatabase as Database`
3. 確保 MONGODB_URI 在 .env 中配置

### 任務 3: 添加用戶認證

**步驟:**
1. 在 app.py 中添加認證中間件
2. 檢查 API 請求的認證頭
3. 返回 401 如果未認證

**例子:**
```python
from flask import request
from functools import wraps

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization')
        if not auth:
            return jsonify({'error': 'Missing auth'}), 401
        return f(*args, **kwargs)
    return decorated

@app.route("/protected")
@require_auth
def protected():
    return "Protected data"
```

## 環境配置

### 開發環境

```env
PORT=5001
DEBUG=True
```

### 生產環境

```env
PORT=5001
DEBUG=False
```

### CI/CD (如使用 GitHub Actions)

創建 `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Heroku
on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Heroku
        uses: AkhileshNS/heroku-deploy@v3.12.12
        with:
          heroku_api_key: ${{ secrets.HEROKU_API_KEY }}
          heroku_app_name: ${{ secrets.HEROKU_APP_NAME }}
          heroku_email: ${{ secrets.HEROKU_EMAIL }}
```

## 性能優化建議

### 1. 對話歷史分頁

```python
def get_history_paginated(self, user_id, page=1, per_page=10):
    all_history = self.get_conversation_history(user_id)
    start = (page - 1) * per_page
    end = start + per_page
    return all_history[start:end]
```

### 2. 緩存常見回應

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_cached_response(self, message):
    # 緩存相同的查詢
    pass
```

### 3. 異步 API 調用

```python
from flask import Flask
from flask_async import AsyncHandler

async_handler = AsyncHandler(app)

@async_handler.task
def get_ai_response_async(message):
    # 異步獲取回應
    pass
```

## 日誌記錄

### 設置日誌

```python
import logging

logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
logger.info("Application started")
```

### 日誌級別

- `DEBUG` - 詳細的調試信息
- `INFO` - 一般信息
- `WARNING` - 警告信息
- `ERROR` - 錯誤信息
- `CRITICAL` - 嚴重錯誤

## 安全最佳實踐

1. **不要提交敏感信息**
   - `.env` 文件
   - API Keys
   - 密碼

2. **驗證 Webhook 簽名**
   - app.py 已實現 (line 28-31)
   - 總是驗證 `X-Line-Signature` 頭

3. **使用 HTTPS**
   - 在生產環境中必須使用 HTTPS
   - 設置 Webhook URL 時使用 HTTPS

4. **限制 API 訪問**
   - 實現速率限制
   - 添加認證頭驗證

## 故障排除

### Debug 模式

啟用 Flask Debug 模式:
```bash
export FLASK_ENV=development
export FLASK_DEBUG=1
python app.py
```

### 查看詳細日誌

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 檢查 Webhook 事件

使用 LINE Bot SDK 的日誌:
```python
import logging
logging.getLogger('linebot').setLevel(logging.DEBUG)
```

## 相關資源

- [Flask 文檔](https://flask.palletsprojects.com/)
- [LINE Bot SDK](https://line-bot-sdk-python.readthedocs.io/)
- [Gemini API](https://ai.google.dev/)
- [OpenAI API](https://platform.openai.com/docs/)

## 代碼風格指南

遵循 PEP 8:
- 變數和函數名使用 snake_case
- 類名使用 PascalCase
- 常數使用 UPPER_CASE
- 使用 4 空格縮進
- 限制行長 79 個字符 (或 99 個)

## 版本控制

提交信息格式:
```
feat: 添加新功能
fix: 修復 bug
docs: 更新文檔
test: 添加測試
style: 代碼風格調整
refactor: 代碼重構
chore: 配置更新
```

例子:
```
feat: 添加對話歷史的分頁功能
fix: 修復 Webhook 簽名驗證錯誤
docs: 更新快速開始指南
```

---

## 下一步

1. 了解 LINE Messaging API
2. 學習 Flask 框架的高級特性
3. 探索 MongoDB 的使用
4. 實現更高級的 NLP 功能

祝你開發愉快! 🚀
