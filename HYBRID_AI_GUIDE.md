# 🤖 Hybrid AI 混合式架構使用說明

## 📋 架構概述

本專案採用 **混合式 AI 架構 (Hybrid AI)**，結合：
- **傳統機器學習 (ML)**: Random Forest 回歸模型進行房價預測
- **大型語言模型 (LLM)**: AWS Bedrock Claude Sonnet 4 進行智能分析

### 🎯 為什麼選擇混合式架構？

| 功能 | 傳統 ML | LLM (Claude) | 混合式 |
|------|---------|--------------|--------|
| 數值預測 | ✅ 精確 | ❌ 不穩定 | ✅ 精確 |
| 市場洞察 | ❌ 無法提供 | ✅ 深入分析 | ✅ 深入分析 |
| 投資建議 | ❌ 無法提供 | ✅ 專業建議 | ✅ 專業建議 |
| 可解釋性 | ⚠️ 有限 | ✅ 詳細說明 | ✅ 詳細說明 |
| 執行速度 | ✅ 快速 | ⚠️ 較慢 | ⚠️ 較慢 |
| 成本 | ✅ 免費 | ⚠️ 收費 | ⚠️ 收費 |

## 🚀 快速開始

### 1. 安裝依賴

```bash
# 啟動虛擬環境
.\.venv\Scripts\Activate.ps1

# 安裝所有依賴（包含 AI 功能）
pip install -r requirements.txt
```

### 2. 配置 AWS Bedrock 憑證

#### 方法 A: 使用環境變數 (推薦)

```bash
# 複製範例配置檔
cp .env.example .env

# 編輯 .env 填入您的 AWS 憑證
# AWS_ACCESS_KEY_ID=your_key
# AWS_SECRET_ACCESS_KEY=your_secret
```

#### 方法 B: 使用 AWS CLI 配置

```bash
# 安裝 AWS CLI
pip install awscli

# 配置憑證
aws configure
```

### 3. 啟動應用

#### 選項 1: 完整 AI 功能（需要 AWS 憑證）

```bash
python src/app.py
```

#### 選項 2: 快速分析模式（不需要 AWS 憑證）

```bash
# 在 .env 中設定
AI_ENABLED=false

# 或使用環境變數
$env:AI_ENABLED="false"
python src/app.py
```

### 4. 開啟瀏覽器

```
http://127.0.0.1:7860
```

## 🎨 功能展示

### 基本預測功能（傳統 ML）

```
輸入:
- 臥室: 3 間
- 浴室: 2 間
- 坪數: 30 坪

輸出:
💰 預測房價：NT$ 15,000,000
📐 每坪單價：NT$ 500,000
🏠 總坪數：30 坪 (1,067.40 平方英尺)

📊 使用模型：Random Forest Regressor
🎯 模型 R² 分數：0.6834
📉 模型 RMSE：NT$ 5,083,700
📏 模型 MAE：NT$ 4,192,085
```

### AI 智能分析報告（LLM）

啟用 AI 分析後，將額外獲得：

#### 1. 💡 價格定位分析
- 評估預測價格在新北市場的定位
- 推測可能的區域與物件類型
- 分析每坪單價的市場競爭力

#### 2. 🎯 模型預測可信度說明
- 解釋 R² 分數的含義
- 說明預測誤差範圍
- 提供預測價格的可能波動區間

#### 3. 📊 房型市場分析
- 分析房型在新北市的市場需求
- 說明坪數對應的目標客群
- 評估市場流動性

#### 4. 🏠 物件優劣勢評估
- 優勢分析（3-4 點）
- 劣勢分析（2-3 點）
- 潛在風險（1-2 點）

#### 5. 💼 投資建議
- 投資價值評分（X/10 分）
- 適合投資類型（自住/收租/短期/長期）
- 建議操作策略
- 預期投資報酬
- 風險提醒

#### 6. 🔍 進一步調查建議
- 區域位置與交通條件
- 建物屋齡與管理狀況
- 周邊生活機能

## 🔧 配置選項

### config.py 配置

```python
# AI Analysis configuration
AI_ENABLED = True  # 啟用 AI 分析
AWS_REGION = "us-west-2"  # AWS 區域
ANTHROPIC_MODEL = "us.anthropic.claude-sonnet-4-20250514-v1:0"  # Claude 模型
INCLUDE_INVESTMENT_ADVICE = True  # 包含投資建議
```

### 環境變數配置

| 變數 | 預設值 | 說明 |
|------|--------|------|
| `AI_ENABLED` | `true` | 啟用/停用 AI 分析 |
| `AWS_REGION` | `us-west-2` | AWS Bedrock 區域 |
| `AWS_ACCESS_KEY_ID` | - | AWS 存取金鑰 |
| `AWS_SECRET_ACCESS_KEY` | - | AWS 秘密金鑰 |
| `ANTHROPIC_MODEL` | `claude-sonnet-4` | Claude 模型版本 |
| `INCLUDE_INVESTMENT_ADVICE` | `true` | 包含投資建議 |

## 📊 模式比較

### 完整 AI 模式
- ✅ 精確房價預測（Random Forest）
- ✅ 深度市場分析（Claude Sonnet 4）
- ✅ 專業投資建議
- ✅ 風險評估與洞察
- ⚠️ 需要 AWS 憑證
- ⚠️ 分析需時 5-10 秒
- ⚠️ AWS Bedrock 計費

### 快速分析模式
- ✅ 精確房價預測（Random Forest）
- ✅ 基礎價格等級判斷
- ✅ 簡單議價建議
- ❌ 無深度分析
- ✅ 不需要 AWS 憑證
- ✅ 即時響應
- ✅ 完全免費

## 💰 成本估算

### AWS Bedrock Claude Sonnet 4 定價

- **輸入**: $3.00 / 百萬 tokens
- **輸出**: $15.00 / 百萬 tokens

### 單次分析成本估算

- **輸入 tokens**: ~1,500 tokens（房屋資訊 + 提示詞）
- **輸出 tokens**: ~2,500 tokens（AI 分析報告）
- **單次成本**: ~$0.04 USD（約 NT$ 1.2）

### 每月使用估算

| 使用量 | 成本（USD） | 成本（TWD） |
|--------|-------------|-------------|
| 100 次 | $4 | NT$ 120 |
| 500 次 | $20 | NT$ 600 |
| 1,000 次 | $40 | NT$ 1,200 |

## 🔐 安全建議

### 1. 保護 AWS 憑證

```bash
# 確保 .env 在 .gitignore 中
echo ".env" >> .gitignore

# 使用 IAM 角色（生產環境）
# 避免在程式碼中硬編碼憑證
```

### 2. 限制 IAM 權限

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": "arn:aws:bedrock:us-west-2::foundation-model/anthropic.claude-sonnet-4*"
    }
  ]
}
```

### 3. 監控使用量

```bash
# AWS CLI 查詢使用量
aws ce get-cost-and-usage \
  --time-period Start=2025-12-01,End=2025-12-31 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --filter file://bedrock-filter.json
```

## 🧪 測試 AI 功能

### 方法 1: 直接測試 AI 分析器

```bash
python src/services/ai_analyzer.py
```

### 方法 2: Gradio UI 測試

1. 啟動應用：`python src/app.py`
2. 開啟瀏覽器：http://127.0.0.1:7860
3. 輸入測試數據
4. 勾選「啟用 AI 智能分析」
5. 點擊「Submit」

### 方法 3: API 測試

```powershell
# 啟動 API
uvicorn src.api:app --host 127.0.0.1 --port 8080 --reload

# 測試預測（含 AI 分析）
Invoke-RestMethod -Uri "http://127.0.0.1:8080/api/v1/predict" `
  -Method Post `
  -ContentType "application/json" `
  -Body (@{
    bedrooms=3;
    bathrooms=2;
    area=1000;
    enable_ai_analysis=$true
  } | ConvertTo-Json)
```

## 🐛 故障排除

### 問題 1: AI 分析失敗

```
⚠️ AI 分析暫時無法使用
```

**解決方案**:
1. 檢查 AWS 憑證是否正確
2. 確認 AWS 區域支援 Bedrock
3. 檢查 IAM 權限
4. 查看日誌：`logger.error` 訊息

### 問題 2: 憑證錯誤

```
❌ AWS Bedrock API 錯誤 [InvalidSignatureException]
```

**解決方案**:
1. 重新生成 AWS 存取金鑰
2. 檢查金鑰是否過期
3. 確認 `.env` 檔案格式正確

### 問題 3: 模型無法使用

```
❌ Model not found
```

**解決方案**:
1. 確認 AWS 區域支援 Claude Sonnet 4
2. 檢查 `ANTHROPIC_MODEL` 設定
3. 嘗試使用其他模型版本

## 📚 API 文檔

### REST API 端點

詳見 Swagger UI: http://127.0.0.1:8080/docs

#### POST /api/v1/predict

```json
{
  "bedrooms": 3,
  "bathrooms": 2,
  "area": 1000,
  "enable_ai_analysis": true
}
```

**回應**:

```json
{
  "predicted_price": 15000000,
  "price_per_sqft": 15000,
  "area_sqft": 1000,
  "model_name": "Random Forest Regressor",
  "metrics": {
    "test_r2": 0.6834,
    "test_rmse": 5083700,
    "test_mae": 4192085
  },
  "ai_analysis": "## 💡 價格定位分析\n\n..."
}
```

## 🚀 部署建議

### 開發環境
- 使用 `.env` 檔案配置
- 啟用詳細日誌
- 使用快速分析模式測試

### 生產環境
- 使用 AWS IAM Role（ECS/Lambda）
- 配置 CloudWatch 監控
- 實施成本警報
- 使用 API Gateway 限流

## 📖 延伸閱讀

- [AWS Bedrock 文檔](https://docs.aws.amazon.com/bedrock/)
- [Claude API 指南](https://docs.anthropic.com/claude/reference/getting-started-with-the-api)
- [Langchain AWS 整合](https://python.langchain.com/docs/integrations/platforms/aws)
- [Random Forest 回歸](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html)

## 🤝 貢獻指南

歡迎提交 Issue 和 Pull Request！

## 📝 變更日誌

### v1.0 (2025-12-02)
- ✨ 實現混合式 AI 架構
- ✨ 整合 AWS Bedrock Claude Sonnet 4
- ✨ 新增 AI 智能分析功能
- ✨ 新增快速分析模式
- 📚 完整的文檔與範例

## 📄 授權

MIT License
