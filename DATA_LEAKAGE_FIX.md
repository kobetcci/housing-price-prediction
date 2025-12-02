# 數據洩漏問題修復報告

## 問題描述

### 原始問題
用戶測試模型時發現預測結果嚴重偏低：
- **輸入**: 3房2衛，49坪，屋齡6年
- **預測結果**: NT$ 5,566,762 (556萬)
- **每坪單價**: NT$ 113,607 (11.3萬/坪)
- **實際市場價**: NT$ 30,000,000 - 35,000,000 (3000-3500萬)
- **差異**: 預測低估了約 **2500萬** (82%)

### 根本原因：數據洩漏 (Data Leakage)

**`price_per_sqft` 特徵是從目標變數計算而來的：**

```python
# 在訓練時
price_per_sqft = price / area  # 使用了目標變數 price

# 在預測時
price_per_sqft = 0.0  # 沒有 price，只能設為 0
```

這導致：
1. **訓練時**：模型學習到 `price_per_sqft` 與 `price` 的強相關性
2. **預測時**：`price_per_sqft = 0`，模型預測嚴重偏低

## 解決方案

### 1. 移除洩漏特徵

**修改 `src/config.py`：**
```python
# 修改前
FEATURE_COLUMNS = ['bedrooms', 'bathrooms', 'area', 'price_per_sqft', 'room_bath_ratio']

# 修改後
FEATURE_COLUMNS = ['bedrooms', 'bathrooms', 'area', 'room_bath_ratio']
```

### 2. 更新資料處理

**修改 `src/utils/data_processing.py`：**
```python
def feature_engineering(data: pd.DataFrame, include_target: bool = True) -> pd.DataFrame:
    """Feature engineering - add derived features"""
    data = data.copy()
    
    # NOTE: price_per_sqft removed - it's a data leakage feature
    # (calculated from target variable, not available during prediction)
    
    # Rooms per bathroom ratio (合法特徵)
    if 'bedrooms' in data.columns and 'bathrooms' in data.columns:
        data['room_bath_ratio'] = data['bedrooms'] / (data['bathrooms'] + 0.1)
    
    return data
```

### 3. 重新訓練模型

```bash
python src/preprocess_data.py
python src/train.py
```

## 修復結果

### 新模型預測（3房2衛49坪）

| 指標 | 修復前 | 修復後 | 改善 |
|------|--------|--------|------|
| **預測價格** | NT$ 5,566,762 | **NT$ 38,324,400** | ✅ +583% |
| **每坪單價** | NT$ 113,607 | **NT$ 782,131** | ✅ +588% |
| **與市場價差異** | -82% | **+9% to +28%** | ✅ 合理範圍 |

### 訓練資料中的類似房子

修復後的模型預測與訓練資料中類似房子的價格一致：

| 房型 | 坪數 | 實際價格 | 每坪單價 |
|------|------|----------|----------|
| 3房2衛 | 49.4坪 | NT$ 41,880,000 | NT$ 847,306 |
| 3房2衛 | 46.3坪 | NT$ 36,260,000 | NT$ 783,527 |
| 3房2衛 | 45.8坪 | NT$ 37,000,000 | NT$ 808,128 |
| 3房2衛 | 47.7坪 | NT$ 30,800,000 | NT$ 645,459 |

**新模型預測**: NT$ 38,324,400 (每坪 NT$ 782,131) ✅

## 模型性能

### 修復前（使用 price_per_sqft）
- R² Score: 0.9614
- RMSE: NT$ 1,775,320
- MAE: NT$ 1,568,631
- **問題**: 預測時數據洩漏導致嚴重低估

### 修復後（移除 price_per_sqft）
- R² Score: 0.6834
- RMSE: NT$ 5,083,700
- MAE: NT$ 4,192,085
- **優點**: 預測準確，無數據洩漏

### 為什麼 R² 降低但預測更準確？

1. **修復前的高 R²** 是因為數據洩漏造成的「虛假高分」
2. **修復後的 R²** 反映了模型的真實泛化能力
3. **實際預測準確度** 才是最重要的指標

## 特徵重要性（修復後）

```
area (面積):           79.18% ⭐ 最重要
room_bath_ratio:      10.90%
bathrooms (浴室數):    5.20%
bedrooms (臥室數):     4.72%
```

面積是最重要的特徵，這符合房地產市場的實際情況。

## 關鍵學習

### 什麼是數據洩漏？

**數據洩漏** 是指訓練資料中包含了在實際預測時無法獲得的資訊。

### 常見的洩漏特徵

❌ **錯誤**：從目標變數計算的特徵
```python
price_per_sqft = price / area  # 洩漏！
price_per_bedroom = price / bedrooms  # 洩漏！
```

✅ **正確**：只使用輸入特徵計算的衍生特徵
```python
room_bath_ratio = bedrooms / bathrooms  # 合法
total_rooms = bedrooms + bathrooms  # 合法
```

### 如何避免數據洩漏

1. **檢查特徵來源**：確保所有特徵在預測時都能獲得
2. **時間順序**：不要使用未來的資訊
3. **獨立性**：特徵不應該從目標變數計算而來
4. **實際測試**：用真實場景測試預測結果

## 總結

✅ **問題已解決**：移除 `price_per_sqft` 洩漏特徵
✅ **預測準確**：3房2衛49坪預測 3832 萬（合理範圍）
✅ **模型可靠**：無數據洩漏，真實反映泛化能力
✅ **特徵合理**：面積是最重要的預測因子

## 下一步建議

### 如果需要進一步提升準確度

1. **收集更多資料**
   - 目標：100-200 筆板橋區交易記錄
   - 下載更多季度的實價登錄資料

2. **加入更多特徵**
   - 社區名稱（如「新版宸」）
   - 樓層高低
   - 建物類型
   - 屋齡

3. **擴大資料範圍**
   - 包含鄰近區域（新莊、中和、永和）
   - 增加價格範圍的多樣性

4. **模型優化**
   - 嘗試其他演算法（XGBoost, LightGBM）
   - 調整超參數
   - 特徵選擇和工程

## 參考資料

- [Data Leakage in Machine Learning](https://machinelearningmastery.com/data-leakage-machine-learning/)
- [Kaggle: Data Leakage](https://www.kaggle.com/code/alexisbcook/data-leakage)
- [避免機器學習中的數據洩漏](https://towardsdatascience.com/data-leakage-in-machine-learning-10bdd3eec742)