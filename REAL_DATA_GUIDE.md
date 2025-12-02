# 🏠 真實資料下載與整合指南

## ⚠️ 重要說明

實價登錄網站的 API 已經改變，自動下載腳本目前無法正常運作。請使用以下**手動下載**方式。

---

## 📥 方法 1：手動下載（推薦）

### 步驟 1：訪問實價登錄網站

前往：**https://plvr.land.moi.gov.tw/**

### 步驟 2：選擇下載選項

1. 點擊「**不動產買賣**」
2. 選擇「**新北市**」
3. 選擇時間範圍（建議選擇最近一年的資料）
4. 點擊「**下載**」按鈕

### 步驟 3：解壓縮檔案

下載的檔案是 ZIP 格式，解壓縮後會得到多個 CSV 檔案。

### 步驟 4：合併 CSV 檔案（如果有多個）

如果有多個 CSV 檔案，可以使用以下 Python 腳本合併：

```python
import pandas as pd
import glob

# 讀取所有 CSV 檔案
csv_files = glob.glob('下載目錄/*.csv')
dfs = []

for file in csv_files:
    df = pd.read_csv(file, encoding='big5')  # 實價登錄使用 Big5 編碼
    dfs.append(df)

# 合併
combined = pd.concat(dfs, ignore_index=True)

# 儲存
combined.to_csv('data/raw/real_estate_raw.csv', index=False, encoding='utf-8-sig')
print(f"合併完成！共 {len(combined)} 筆資料")
```

### 步驟 5：清理資料

使用我們提供的清理腳本：

```bash
python src/clean_real_data.py --input data/raw/real_estate_raw.csv
```

### 步驟 6：預處理、訓練、評估

```bash
# 加入衍生特徵
python src/preprocess_data.py

# 訓練模型
python src/train.py

# 評估模型
python src/evaluate.py

# 啟動 Web 應用
python src/app.py
```

---

## 📊 方法 2：使用政府開放資料平台

### 選項 A：內政部不動產成交案件實際資訊資料供應系統

網址：**https://plvr.land.moi.gov.tw/DownloadOpenData**

這裡提供 JSON 和 XML 格式的開放資料。

### 選項 B：政府資料開放平臺

網址：**https://data.gov.tw/**

搜尋「不動產買賣實價登錄」，可以找到各縣市的資料集。

---

## 🔄 方法 3：繼續使用模擬資料

如果暫時無法取得真實資料，可以繼續使用模擬資料：

```bash
# 生成模擬資料
python src/generate_sample_data.py

# 預處理
python src/preprocess_data.py

# 訓練
python src/train.py

# 評估
python src/evaluate.py

# 啟動應用
python src/app.py
```

**優點：**
- ✅ 快速測試系統功能
- ✅ 驗證整個 ML pipeline
- ✅ 展示專案架構

**缺點：**
- ⚠️ R² 過高（0.9983），不代表真實表現
- ⚠️ 缺少真實世界的複雜性

---

## 📝 真實資料的欄位說明

下載的實價登錄資料包含以下主要欄位：

| 欄位名稱 | 說明 | 範例 |
|---------|------|------|
| 鄉鎮市區 | 行政區 | 板橋區 |
| 交易標的 | 交易類型 | 房地(土地+建物) |
| 土地位置建物門牌 | 地址 | 新北市板橋區○○路○段○號 |
| 建物移轉總面積平方公尺 | 建物面積 | 50.5 |
| 建物現況格局-房 | 臥室數 | 3 |
| 建物現況格局-廳 | 客廳數 | 2 |
| 建物現況格局-衛 | 浴室數 | 2 |
| 總樓層數 | 建物總樓層 | 15 |
| 移轉層次 | 所在樓層 | 8 |
| 建物型態 | 建物類型 | 住宅大樓(11層含以上有電梯) |
| 建築完成年月 | 建築年份 | 1050101 (民國105年1月) |
| 總價元 | 交易總價 | 15000000 |
| 單價元平方公尺 | 每平方公尺單價 | 297029 |

---

## 🎯 清理後的資料格式

我們的清理腳本會將資料轉換為以下格式：

| 欄位 | 說明 | 單位 |
|------|------|------|
| bedrooms | 臥室數 | 間 |
| bathrooms | 浴室數 | 間 |
| area | 面積 | 平方英尺 (sqft) |
| price | 總價 | 新台幣 (NTD) |
| age | 屋齡（選填） | 年 |
| floor_num | 樓層（選填） | 樓 |
| total_floors_num | 總樓層（選填） | 樓 |
| district | 區域（選填） | 文字 |

---

## 📈 預期的模型性能

### 使用模擬資料（目前）
- R² Score: **0.9983** ⚠️ 過高
- RMSE: **262,625 NTD**
- 原因：資料用簡單公式生成

### 使用真實資料（預期）
- R² Score: **0.70 - 0.85** ✅ 正常
- RMSE: **1,000,000 - 3,000,000 NTD** ✅ 正常
- 原因：真實世界有更多複雜因素

**這是正常的！** 不要期待真實資料也有 0.99 的 R²。

---

## 🛠️ 故障排除

### 問題 1：下載的檔案無法開啟
**解決方案：**
- 確認檔案是 ZIP 格式
- 使用 7-Zip 或 WinRAR 解壓縮
- 檢查檔案大小是否正常（應該有幾 MB）

### 問題 2：CSV 檔案編碼錯誤
**解決方案：**
```python
# 使用 Big5 編碼讀取
df = pd.read_csv('file.csv', encoding='big5')

# 或嘗試其他編碼
df = pd.read_csv('file.csv', encoding='cp950')
```

### 問題 3：資料欄位不符
**解決方案：**
- 檢查下載的資料格式
- 修改 `clean_real_data.py` 中的欄位對照表
- 確認是「不動產買賣」而非「租賃」資料

### 問題 4：清理後資料太少
**解決方案：**
- 放寬異常值的範圍
- 檢查缺失值處理邏輯
- 確認篩選條件是否太嚴格

---

## 💡 實用技巧

### 技巧 1：批次下載多個季度

手動下載多個季度的資料，然後使用腳本合併：

```python
import pandas as pd

# 讀取多個檔案
q1 = pd.read_csv('112S1.csv', encoding='big5')
q2 = pd.read_csv('112S2.csv', encoding='big5')
q3 = pd.read_csv('112S3.csv', encoding='big5')
q4 = pd.read_csv('112S4.csv', encoding='big5')

# 合併
all_data = pd.concat([q1, q2, q3, q4], ignore_index=True)
all_data.to_csv('data/raw/real_estate_raw.csv', index=False, encoding='utf-8-sig')
```

### 技巧 2：只下載特定區域

在網站上可以選擇特定的鄉鎮市區，例如只下載：
- 板橋區
- 新店區
- 中和區
- 永和區
- 三重區

這樣資料量較小，處理速度更快。

### 技巧 3：使用 Excel 預覽資料

下載後先用 Excel 開啟 CSV 檔案，確認：
- 資料格式正確
- 欄位名稱符合預期
- 有足夠的資料量

---

## 📚 相關資源

### 官方網站
- **內政部實價登錄**: https://plvr.land.moi.gov.tw/
- **開放資料下載**: https://plvr.land.moi.gov.tw/DownloadOpenData
- **政府資料開放平臺**: https://data.gov.tw/

### 文檔
- **使用說明**: https://plvr.land.moi.gov.tw/Help
- **資料欄位說明**: 網站上有詳細的欄位定義

### 相關法規
- **不動產成交案件實際資訊申報登錄及查詢收費辦法**
- **地政士法**

---

## ✅ 檢查清單

下載真實資料前，請確認：

- [ ] 已訪問實價登錄網站
- [ ] 選擇正確的資料類型（不動產買賣）
- [ ] 選擇正確的城市（新北市）
- [ ] 選擇適當的時間範圍（建議最近一年）
- [ ] 成功下載 ZIP 檔案
- [ ] 解壓縮得到 CSV 檔案
- [ ] CSV 檔案可以正常開啟
- [ ] 資料量足夠（建議至少 1000 筆）

清理資料前，請確認：

- [ ] CSV 檔案已放在 `data/raw/` 目錄
- [ ] 已安裝所有必要的 Python 套件
- [ ] 已閱讀 `clean_real_data.py` 的說明
- [ ] 了解清理流程和篩選條件

---

## 🎯 總結

### 目前狀況
- ❌ 自動下載腳本因 API 變更而無法使用
- ✅ 手動下載方式完全可行
- ✅ 清理腳本已準備就緒
- ✅ 模擬資料可供測試使用

### 建議做法
1. **短期**：繼續使用模擬資料測試系統
2. **中期**：手動下載真實資料並清理
3. **長期**：研究新的 API 或使用開放資料平台

### 需要協助？
如果在下載或清理資料時遇到問題，請：
1. 檢查本文檔的故障排除章節
2. 查看 `DATA_EXPLANATION.md` 了解資料說明
3. 參考 `clean_real_data.py` 的程式碼註解

---

**最後更新**: 2024-11-24  
**作者**: Roo AI Assistant  
**狀態**: ✅ 已驗證手動下載流程可行