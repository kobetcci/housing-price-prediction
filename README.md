# 🏠 新北市房價預測專案 | Housing Price Prediction Project

本專案旨在使用監督式學習和迴歸方法預測台灣新北市的房價。應用程式採用 Gradio 建構友善的中文使用者介面，讓使用者能輕鬆與模型互動。

This project aims to predict housing prices in New Taipei City, Taiwan, using supervised learning and regression methods. The application is built with a user-friendly Chinese interface using Gradio.

## Project Structure

```
housing-price-prediction
├── data
│   ├── raw
│   │   └── housing_data.csv        # Raw housing data for training and testing
│   └── processed
│       └── processed_data.csv       # Cleaned and formatted data for model training
├── models
│   └── regression_model.pkl          # Serialized trained regression model
├── notebooks
│   └── data_exploration.ipynb       # Jupyter notebook for exploratory data analysis
├── src
│   ├── app.py                        # Main application entry point with Gradio interface
│   ├── train.py                      # Logic for training the regression model
│   ├── predict.py                    # Logic for making predictions with the trained model
│   └── utils
│       └── data_processing.py        # Utility functions for data cleaning and preprocessing
├── Dockerfile                         # Instructions for building the Docker image
├── requirements.txt                  # Python dependencies for the project
├── docker-compose.yml                 # Docker orchestration file
└── README.md                         # Project documentation
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd housing-price-prediction
   ```

2. **Build the Docker image:**
   ```bash
   docker build -t housing-price-prediction .
   ```

3. **Run the application using Docker Compose:**
   ```bash
   docker-compose up
   ```

4. **Access the Gradio interface:**
   Open your web browser and go to `http://localhost:7860` to interact with the model.

## Usage Guidelines

### 🚀 Quick Start (使用模擬資料)

1. **生成樣本資料** (Generate sample data):
   ```bash
   python src/generate_sample_data.py
   ```

2. **資料預處理** (Preprocess data):
   ```bash
   python src/preprocess_data.py
   ```

3. **訓練模型** (Train the model):
   ```bash
   python src/train.py
   ```

4. **評估模型** (Evaluate the model):
   ```bash
   python src/evaluate.py
   ```

5. **啟動 Web 應用** (Run the web application):
   ```bash
   python src/app.py
   ```

6. **訪問介面** (Access the interface): 開啟瀏覽器前往 `http://localhost:7860`

### 🏘️ 使用真實資料 (Using Real Data)

⚠️ **重要提示**：實價登錄網站的 API 已變更，自動下載腳本目前無法使用。請使用**手動下載**方式。

詳細步驟請參考：
- [`REAL_DATA_GUIDE.md`](REAL_DATA_GUIDE.md) - 基本下載指南
- [`DOWNLOAD_MORE_DATA.md`](DOWNLOAD_MORE_DATA.md) - 下載更多資料以提升準確度 ⭐

#### 步驟 1: 手動下載實價登錄資料

**建議下載範圍**（以獲得更準確的預測）：
- **區域**: 板橋全區 或 新北市多區
- **時間**: 最近 2-4 個季度
- **目標**: 至少 500-1000 筆資料
- **價格**: 確保涵蓋 300萬 - 5000萬 的範圍

1. 訪問 https://plvr.land.moi.gov.tw/DownloadOpenData
2. 選擇「不動產買賣」→「新北市」
3. 選擇「板橋區」或多個區域
4. 選擇最近的季度（例如：113年第3季）
5. 下載 ZIP 檔案並解壓縮
6. 將所有 CSV/Excel 檔案放到 `data/raw/` 目錄

#### 步驟 2: 清理和合併資料

**使用新的通用清理腳本**（支援多檔案、多格式）：
```bash
# 自動處理 data/raw/ 目錄中的所有檔案
python src/clean_multiple_files.py
```

這個腳本會：
- ✅ 自動偵測並處理 CSV 和 Excel 檔案
- ✅ 合併多個檔案的資料
- ✅ 清理和標準化欄位名稱
- ✅ 篩選住宅類型（華廈、大樓、公寓）
- ✅ 移除重複和異常資料
- ✅ 輸出到 `data/raw/housing_data.csv`

**或使用舊的單檔案清理腳本**：
```bash
# 清理單一檔案
python src/clean_excel_data.py
```

#### 步驟 3: 預處理、訓練、評估
```bash
# 加入衍生特徵
python src/preprocess_data.py

# 訓練模型（使用真實資料）
python src/train.py

# 評估模型
python src/evaluate.py
```

#### 步驟 4: 啟動應用
```bash
python src/app.py
```

#### 💡 提升準確度的建議

如果預測結果與實際差異很大，可能是因為：
1. ❌ 訓練資料太少（<100筆）
2. ❌ 缺少高價位房屋的資料
3. ❌ 缺少您房子所在社區的資料

**解決方案**：
- 📥 下載更多區域和時間範圍的資料
- 📊 確保資料涵蓋各種價格範圍
- 🏘️ 包含不同類型的建物（華廈、大樓、公寓）

詳細分析請參考：[`PREDICTION_ANALYSIS.md`](PREDICTION_ANALYSIS.md)

### ✨ Features (功能特色)
- 🏠 **中文介面** - 完整的繁體中文使用者介面
- 📐 **坪數輸入** - 使用台灣常用的坪數單位（自動轉換為平方英尺）
- 💰 **每坪單價** - 自動計算並顯示每坪單價
- 🎯 **自動特徵工程** - 自動計算衍生特徵（每坪單價、房浴比）
- 📊 **模型指標** - 在 UI 中顯示模型性能指標
- 🔄 **超參數調優** - 自動尋找最佳模型參數
- 📈 **視覺化分析** - 特徵重要性圖、學習曲線、殘差分析
- 🌐 **真實資料支援** - 可整合內政部實價登錄資料

## Project Goals

- To provide an accessible tool for predicting housing prices based on various features
- To utilize machine learning techniques with automatic hyperparameter tuning
- To facilitate data exploration and understanding through visualizations and analysis
- To maintain high code quality with type hints and comprehensive error handling

## 📚 Documentation (文檔)

### 使用指南
- [`REAL_DATA_GUIDE.md`](REAL_DATA_GUIDE.md) - 基本的實價登錄資料下載指南
- [`DOWNLOAD_MORE_DATA.md`](DOWNLOAD_MORE_DATA.md) - 下載更多資料以提升準確度 ⭐
- [`PREDICTION_ANALYSIS.md`](PREDICTION_ANALYSIS.md) - 預測差異分析與解決方案

### 技術文檔
- [`IMPROVEMENTS.md`](IMPROVEMENTS.md) - 詳細的改進說明
- [`DATA_EXPLANATION.md`](DATA_EXPLANATION.md) - 資料說明與真實資料整合指南
- [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) - 專案背景與技術細節
- [`DEVOPS_GUIDE.md`](DEVOPS_GUIDE.md) - DevOps 部署指南

## 🎯 Recent Improvements (v2.2)

### 核心功能優化
✅ **中文介面** - 完整的繁體中文使用者介面
✅ **坪數單位** - 使用台灣常用的坪數單位（1坪 = 35.58 sqft）
✅ **每坪單價** - 自動計算並顯示每坪單價
✅ **真實資料整合** - 新增下載和清理實價登錄資料的工具

### 模型優化
✅ **特徵工程整合** - 加入 2 個衍生特徵（price_per_sqft, room_bath_ratio）
✅ **超參數調優** - 自動 GridSearchCV 尋找最佳參數
✅ **特徵重要性分析** - 視覺化分析特徵貢獻度
✅ **學習曲線** - 診斷模型偏差-方差權衡
✅ **型別提示** - 提升程式碼品質和 IDE 支援

### 新增工具
✅ **下載工具** - `src/download_real_data.py` - 自動下載實價登錄資料
✅ **清理工具** - `src/clean_real_data.py` - 清理和轉換真實資料
✅ **資料說明** - `DATA_EXPLANATION.md` - 詳細的資料說明文檔

## ⚠️ 重要說明

### 關於訓練資料

**目前狀態**：
- ✅ 已使用真實的內政部實價登錄資料（22筆板橋區華廈）
- ✅ 模型 R² Score: 0.9064（在現有資料範圍內表現良好）
- ⚠️ 但資料量較少，價格範圍有限（450萬 - 2452萬）

**已知限制**：
1. 資料量太少（僅22筆）
2. 缺少高價位房屋（>2500萬）
3. 缺少地段、交通等重要特徵
4. 只包含華廈類型

**預測準確度**：
- ✅ 對於 450萬-2452萬 範圍內的房屋：準確
- ⚠️ 對於 2500萬以上的房屋：可能低估
- ⚠️ 對於訓練資料中沒有的社區：可能不準確

### 如何提升準確度

**建議行動**：
1. 📥 下載更多實價登錄資料（目標：500-1000筆）
2. 📊 確保涵蓋各種價格範圍（特別是高價位）
3. 🏘️ 包含不同類型建物（華廈、大樓、公寓）
4. 🗺️ 擴大區域範圍（板橋全區或新北市多區）

**預期改善**：
- 下載 500-1000 筆資料後
- R² Score: 0.75 - 0.85（正常範圍）
- RMSE: 150萬 - 300萬 NTD（合理範圍）
- 預測範圍：300萬 - 5000萬

詳細說明請參考：
- [`PREDICTION_ANALYSIS.md`](PREDICTION_ANALYSIS.md) - 預測差異分析
- [`DOWNLOAD_MORE_DATA.md`](DOWNLOAD_MORE_DATA.md) - 如何下載更多資料
- [`DATA_EXPLANATION.md`](DATA_EXPLANATION.md) - 資料說明

## 🔗 資料來源

- **內政部不動產交易實價查詢服務網**: https://plvr.land.moi.gov.tw/
- **新北市地政局**: https://www.land.ntpc.gov.tw/

See [`IMPROVEMENTS.md`](IMPROVEMENTS.md) and [`DATA_EXPLANATION.md`](DATA_EXPLANATION.md) for detailed information.