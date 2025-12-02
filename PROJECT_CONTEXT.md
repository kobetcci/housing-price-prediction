# 專案上下文記憶

## 專案基本資訊
- **專案名稱**: Housing Price Prediction
- **專案目標**: 新北市房價預測系統
- **建立日期**: 2025-11-02
- **最後優化**: 2025-11-02
- **技術棧**: Python, Gradio, Scikit-learn, Docker, Joblib
- **部署方式**: Docker Compose
- **服務埠號**: 7860

## 專案結構
```
housing-price-prediction/
├── data/
│   ├── raw/                    # 原始數據
│   └── processed/              # 處理後的數據
├── models/
│   └── regression_model.pkl    # 訓練好的迴歸模型 (新格式: 含 scaler)
├── notebooks/
│   └── data_exploration.ipynb  # 數據探索分析
├── src/
│   ├── app.py                  # Gradio Web 應用 [✅ 已優化]
│   ├── train.py                # 模型訓練邏輯 [✅ 已優化]
│   ├── predict.py              # 預測邏輯
│   ├── evaluate.py             # 模型評估 [✅ 已優化]
│   ├── model_info.py           # 模型資訊查詢 [🆕 新增]
│   ├── config.py               # 配置管理
│   └── utils/
│       └── data_processing.py  # 數據處理工具
├── Dockerfile                  # Docker 映像檔
├── docker-compose.yml          # Docker 編排配置
├── requirements.txt            # Python 依賴套件
├── README.md                   # 專案文檔
├── PROJECT_CONTEXT.md          # 專案上下文記憶 (本檔案)
└── DEVOPS_GUIDE.md            # DevOps 指南
```

## 模型資訊
- **模型類型**: 迴歸模型 (Regression Model)
- **支援演算法**: Linear Regression, Random Forest, Gradient Boosting
- **自動選擇**: 訓練時自動選擇最佳模型
- **特徵縮放**: ✅ 使用 StandardScaler
- **輸入特徵**:
  - `bedrooms`: 臥室數量 (1-10)
  - `bathrooms`: 浴室數量 (1-10)
  - `area`: 面積 (100-5000 平方英尺)
- **輸出**: 預測房價 (新台幣 NTD)
- **模型檔案格式**: 新格式 (含 model, scaler, feature_names, metrics)

## 重要決策記錄
- **[2025-11-02]** 選擇 Gradio 作為 Web UI 框架，提供互動式介面
- **[2025-11-02]** 使用 Joblib 序列化模型，便於載入和部署
- **[2025-11-02]** Docker 化部署，監聽 0.0.0.0:7860 支援容器環境
- **[2025-11-02]** 提供 3 組範例數據便於快速測試
- **[2025-11-02]** ✅ 優化：app.py 支援新格式模型載入和 scaler
- **[2025-11-02]** ✅ 優化：添加輸入驗證機制 (範圍檢查)
- **[2025-11-02]** ✅ 優化：UI 顯示模型性能指標 (R², RMSE, MAE)
- **[2025-11-02]** ✅ 優化：evaluate.py 支援新格式模型和 scaler
- **[2025-11-02]** ✅ 優化：增加日誌記錄和錯誤處理
- **[2025-11-02]** ✅ 新增：model_info.py 用於查詢模型資訊

## 常用指令

### Docker 相關
```bash
# 建立 Docker 映像檔
docker build -t housing-price-prediction .

# 啟動服務
docker-compose up

# 背景啟動
docker-compose up -d

# 停止服務
docker-compose down

# 查看日誌
docker-compose logs -f
```

### Python 相關
```bash
# 建立虛擬環境
python -m venv .venv

# 啟動虛擬環境 (Windows)
.venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt

# 訓練模型
python src/train.py

# 查看模型資訊
python src/model_info.py

# 評估模型
python src/evaluate.py

# 啟動應用
python src/app.py
```

### 數據處理
```bash
# 數據探索 (Jupyter Notebook)
jupyter notebook notebooks/data_exploration.ipynb
```

## 應用程式配置

### Gradio 介面設定
- **Server Name**: 0.0.0.0 (接受所有網路連線)
- **Server Port**: 7860
- **範例數據**:
  1. 3 臥室, 2 浴室, 1000 平方英尺
  2. 4 臥室, 3 浴室, 1500 平方英尺
  3. 2 臥室, 1 浴室, 800 平方英尺

### 存取方式
- **本地**: http://localhost:7860
- **容器內**: http://0.0.0.0:7860

## 待辦事項
- [x] 修正 app.py 使用新格式模型載入
- [x] 添加輸入驗證機制
- [x] UI 顯示模型性能指標
- [x] 修正 evaluate.py 支援 scaler
- [x] 增加日誌記錄和錯誤處理
- [x] 新增 model_info.py 工具
- [ ] 增加更多特徵變數（例如：地段、屋齡、樓層）
- [ ] 模型超參數調優
- [ ] 增加模型評估圖表在 Web UI
- [ ] 實作 CI/CD 自動化部署
- [ ] 增加數據版本控制
- [ ] 建立 REST API 版本
- [ ] 增加模型 A/B 測試功能

## 已知問題
- 無

## 開發規範
- Python 版本: 3.9+
- 程式碼風格: PEP 8
- 使用絕對路徑載入模型檔案
- 所有預測輸入必須轉換為 DataFrame 格式
- 預測結果返回 float 類型
- **模型格式**: 必須使用新格式 (dict 包含 model, scaler, feature_names, metrics)
- **輸入驗證**: 所有用戶輸入必須經過範圍驗證
- **日誌記錄**: 使用 logging 模組記錄重要操作
- **錯誤處理**: 提供友善的錯誤訊息給用戶

## 環境變數
- 目前無需特殊環境變數配置

## 相關文檔連結
- [Gradio 官方文檔](https://gradio.app/docs/)
- [Scikit-learn 文檔](https://scikit-learn.org/)
- [Docker 文檔](https://docs.docker.com/)

## 團隊協作備註
- 所有程式碼變更請更新此文檔
- 重要決策請記錄日期和原因
- 待辦事項完成後請標記 [x]

---
**最後更新**: 2025-11-02 14:46 UTC
**優化版本**: v2.0 - 完整支援新格式模型和特徵縮放
