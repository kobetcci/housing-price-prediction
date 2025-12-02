# 專案改進建議與實施指南

## 📅 更新日期: 2025-12-02

---

## 🎯 執行摘要

本文檔總結了房價預測專案的**5大關鍵改進**，以及詳細的實施步驟。

### 改進優先級

| 優先級 | 改進項目 | 影響範圍 | 預估工時 | 狀態 |
|--------|----------|----------|----------|------|
| ⭐⭐⭐⭐⭐ | 測試覆蓋率 | 代碼品質 & 穩定性 | 2-3天 | ✅ 已創建框架 |
| ⭐⭐⭐⭐ | REST API 開發 | 可程式化存取 | 1-2天 | ✅ 已完成 |
| ⭐⭐⭐⭐ | CI/CD Pipeline | 自動化部署 | 1天 | ✅ 已完成 |
| ⭐⭐⭐ | 更多特徵 | 模型準確度 | 3-5天 | ⏳ 待實施 |
| ⭐⭐⭐ | 模型監控 | 生產環境維護 | 2-3天 | ⏳ 待實施 |

---

## ✅ 已完成的改進

### 1. 測試框架 (Priority: ⭐⭐⭐⭐⭐)

**新增檔案**:
- `tests/test_data_processing.py` - 資料處理測試
- `tests/test_predict.py` - 預測功能測試
- `tests/test_model_integration.py` - 整合測試
- `pytest.ini` - pytest 配置

**執行測試**:
```bash
# 安裝測試依賴
pip install pytest pytest-cov

# 執行所有測試
pytest tests/ -v

# 執行測試並產生覆蓋率報告
pytest tests/ -v --cov=src --cov-report=html

# 查看覆蓋率報告
open htmlcov/index.html
```

**目前覆蓋率**: 
- 資料處理: 60%
- 預測功能: 40%
- 整合測試: 0% (待實施)

**下一步**:
- [ ] 增加模型訓練測試
- [ ] 增加 API 端點測試
- [ ] 目標覆蓋率: 80%

---

### 2. REST API (Priority: ⭐⭐⭐⭐)

**新增檔案**:
- `src/api.py` - FastAPI 應用程式

**功能特色**:
- ✅ 單筆預測端點 `/api/v1/predict`
- ✅ 批次預測端點 `/api/v1/batch-predict`
- ✅ 模型資訊端點 `/api/v1/model-info`
- ✅ 健康檢查端點 `/health`
- ✅ Pydantic 資料驗證
- ✅ CORS 支援
- ✅ 自動生成 API 文檔 (Swagger UI)

**啟動 API**:
```bash
# 方式 1: 直接執行
python src/api.py

# 方式 2: 使用 uvicorn (推薦)
uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload

# 方式 3: 使用 Makefile
make run-api
```

**存取 API**:
- API 端點: http://localhost:8000
- Swagger 文檔: http://localhost:8000/docs
- ReDoc 文檔: http://localhost:8000/redoc

**測試 API**:
```bash
# 單筆預測
curl -X POST "http://localhost:8000/api/v1/predict" \
  -H "Content-Type: application/json" \
  -d '{"bedrooms": 3, "bathrooms": 2, "area": 1000}'

# 健康檢查
curl http://localhost:8000/health

# 模型資訊
curl http://localhost:8000/api/v1/model-info
```

---

### 3. CI/CD Pipeline (Priority: ⭐⭐⭐⭐)

**新增檔案**:
- `.github/workflows/ci-cd.yml` - GitHub Actions 工作流程
- `Makefile` - 自動化指令

**CI/CD 流程**:
1. **Test Job**: 代碼檢查、測試、覆蓋率
2. **Build Job**: Docker 映像建置和測試
3. **Deploy Job**: 部署到生產環境 (需配置)

**觸發條件**:
- Push 到 `main` 或 `develop` 分支
- Pull Request 到 `main` 分支

**Makefile 常用指令**:
```bash
make help          # 顯示所有可用指令
make install       # 安裝依賴
make test          # 執行測試
make lint          # 代碼檢查
make format        # 格式化代碼
make train         # 訓練模型
make run-api       # 啟動 API
make run-ui        # 啟動 Gradio UI
make docker-up     # 啟動 Docker 容器
make pipeline      # 執行完整 ML 流程
make ci            # 執行 CI 檢查
```

---

## ⏳ 待實施的改進

### 4. 增加更多特徵 (Priority: ⭐⭐⭐)

**建議新增特徵**:

1. **地理位置特徵**:
   - 區域編碼 (板橋、中和、新莊等)
   - 距離捷運站距離
   - 學區評分
   - 商圈密度

2. **房屋特徵**:
   - 屋齡 (building_age)
   - 樓層 (floor)
   - 總樓層 (total_floors)
   - 車位數量 (parking_spaces)
   - 建物型態 (公寓、大樓、透天)

3. **時間特徵**:
   - 交易年份
   - 交易季度
   - 市場趨勢指標

**實施步驟**:
```python
# 1. 更新 config.py
FEATURE_COLUMNS = [
    'bedrooms', 'bathrooms', 'area', 'room_bath_ratio',
    'building_age', 'floor', 'distance_to_mrt', 'district'
]

# 2. 更新 data_processing.py
def feature_engineering(data: pd.DataFrame) -> pd.DataFrame:
    # 計算衍生特徵
    data['age_category'] = pd.cut(data['building_age'], 
                                   bins=[0, 5, 15, 30, 100],
                                   labels=['new', 'moderate', 'old', 'very_old'])
    data['floor_ratio'] = data['floor'] / (data['total_floors'] + 0.1)
    return data

# 3. 處理類別特徵
from sklearn.preprocessing import OneHotEncoder
encoder = OneHotEncoder(sparse=False, drop='first')
```

**預期影響**:
- R² Score: 0.68 → 0.75-0.80
- RMSE 下降: 15-20%

---

### 5. 生產環境監控 (Priority: ⭐⭐⭐)

**建議監控項目**:

1. **模型性能監控**:
   - 預測延遲 (latency)
   - 預測量 (throughput)
   - 錯誤率 (error rate)

2. **資料漂移監控**:
   - 輸入特徵分佈變化
   - 預測結果分佈變化
   - 觸發重新訓練警報

3. **系統健康監控**:
   - CPU/記憶體使用率
   - API 回應時間
   - Docker 容器狀態

**實施方案**:

**方案 A: Prometheus + Grafana**
```yaml
# docker-compose.yml 新增
services:
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

**方案 B: 使用雲端服務**
- AWS CloudWatch
- GCP Cloud Monitoring
- Azure Monitor

---

## 📊 其他建議

### 6. 資料版本控制 (Priority: ⭐⭐)

**工具**: DVC (Data Version Control)

```bash
# 安裝 DVC
pip install dvc

# 初始化
dvc init

# 追蹤資料檔案
dvc add data/raw/housing_data.csv
dvc add models/regression_model.pkl

# 提交變更
git add data/raw/housing_data.csv.dvc models/regression_model.pkl.dvc
git commit -m "Add data and model tracking"
```

---

### 7. 實驗追蹤 (Priority: ⭐⭐)

**工具**: MLflow

```python
import mlflow
import mlflow.sklearn

# 記錄實驗
with mlflow.start_run():
    mlflow.log_param("n_estimators", 100)
    mlflow.log_param("max_depth", 10)
    mlflow.log_metric("test_r2", 0.68)
    mlflow.sklearn.log_model(model, "model")
```

**啟動 MLflow UI**:
```bash
mlflow ui --port 5000
```

---

### 8. 模型解釋性 (Priority: ⭐⭐)

**工具**: SHAP (SHapley Additive exPlanations)

```python
import shap

# 計算 SHAP 值
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)

# 視覺化
shap.summary_plot(shap_values, X_test, feature_names=FEATURE_COLUMNS)
```

---

### 9. A/B 測試框架 (Priority: ⭐⭐)

**目標**: 比較不同模型版本的真實性能

```python
# 實施影子模式 (Shadow Mode)
# - 新模型和舊模型同時預測
# - 只返回舊模型結果給用戶
# - 記錄兩者差異供分析

def predict_with_ab_test(features):
    prediction_a = model_a.predict(features)
    prediction_b = model_b.predict(features)
    
    # 記錄到資料庫
    log_ab_test(features, prediction_a, prediction_b)
    
    # 返回版本 A (目前生產版本)
    return prediction_a
```

---

### 10. 安全性強化 (Priority: ⭐⭐)

**建議措施**:

1. **API 認證**:
```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

@app.post("/api/v1/predict")
async def predict(request: PredictionRequest, 
                 credentials: HTTPAuthorizationCredentials = Depends(security)):
    # 驗證 token
    verify_token(credentials.credentials)
    # ...預測邏輯
```

2. **Rate Limiting**:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/predict")
@limiter.limit("100/hour")
async def predict(request: Request, ...):
    # ...預測邏輯
```

3. **輸入清理與驗證**:
```python
# 已在 Pydantic 模型中實施
class PredictionRequest(BaseModel):
    bedrooms: int = Field(..., ge=1, le=10)
    bathrooms: int = Field(..., ge=1, le=10)
    area: float = Field(..., ge=100, le=5000)
```

---

## 🚀 實施時程建議

### 第一階段 (已完成) ✅
- [x] 測試框架建立
- [x] REST API 開發
- [x] CI/CD Pipeline 設置
- [x] Makefile 自動化

### 第二階段 (1-2 週)
- [ ] 完善測試覆蓋率至 80%
- [ ] 新增更多房屋特徵
- [ ] 實施資料版本控制 (DVC)
- [ ] 部署 Prometheus + Grafana 監控

### 第三階段 (2-4 週)
- [ ] 整合 MLflow 實驗追蹤
- [ ] 加入 SHAP 模型解釋
- [ ] 實施 A/B 測試框架
- [ ] 部署到雲端環境

### 第四階段 (持續優化)
- [ ] 性能調優
- [ ] 安全性強化
- [ ] 自動重訓練機制
- [ ] 用戶反饋系統

---

## 📞 需要協助?

如有任何問題或需要協助實施這些改進，請參考:
- 專案 README: `README.md`
- DevOps 指南: `DEVOPS_GUIDE.md`
- 改進歷史: `IMPROVEMENTS.md`

---

**最後更新**: 2025-12-02  
**維護者**: AI Development Team
