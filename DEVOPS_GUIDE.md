# DevOps 專家建議 - Housing Price Prediction 專案

## 📋 專案 DevOps 現狀分析

### 當前配置
- **容器化**: Docker + Docker Compose ✅
- **Python 版本**: 3.9-slim
- **服務埠號**: 7860 (Gradio), 8888 (Jupyter)
- **Volume 掛載**: data, models, src 目錄

---

## 🚀 CI/CD 流程改進方案

### GitHub Actions 工作流程建議

創建 `.github/workflows/ci-cd.yml`:

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov flake8
      
      - name: Lint with flake8
        run: |
          flake8 src --max-line-length=120 --exclude=__pycache__
      
      - name: Run tests
        run: |
          pytest tests/ --cov=src --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Build Docker image
        run: docker build -t housing-prediction:${{ github.sha }} .
      
      - name: Test Docker image
        run: |
          docker run -d -p 7860:7860 housing-prediction:${{ github.sha }}
          sleep 10
          curl -f http://localhost:7860 || exit 1

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - name: Deploy to production
        run: echo "Deploy to your target environment"
```

---

## 🐳 Docker 優化建議

### 優化後的 Dockerfile

```dockerfile
# 多階段構建，減小映像檔大小
FROM python:3.9-slim as builder

WORKDIR /app

# 安裝編譯依賴
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ && \
    rm -rf /var/lib/apt/lists/*

# 安裝 Python 依賴
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# 最終階段
FROM python:3.9-slim

WORKDIR /app

# 複製已安裝的套件
COPY --from=builder /root/.local /root/.local

# 確保 Python 可以找到套件
ENV PATH=/root/.local/bin:$PATH

# 複製應用程式檔案
COPY src/ ./src/
COPY models/ ./models/

# 建立非 root 使用者
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app

USER appuser

# 健康檢查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:7860 || exit 1

EXPOSE 7860

CMD ["python", "src/app.py"]
```

### 優化後的 docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: housing-prediction
    restart: unless-stopped
    ports:
      - "7860:7860"
    volumes:
      - ./data:/app/data:ro
      - ./models:/app/models:ro
      - ./src:/app/src
    environment:
      - PYTHONUNBUFFERED=1
      - LOG_LEVEL=INFO
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:7860"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    networks:
      - app-network
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  jupyter:
    image: jupyter/scipy-notebook:latest
    container_name: housing-jupyter
    restart: unless-stopped
    ports:
      - "8888:8888"
    volumes:
      - ./notebooks:/home/jovyan/work
      - ./data:/home/jovyan/work/data:ro
    environment:
      - JUPYTER_ENABLE_LAB=yes
      - JUPYTER_TOKEN=${JUPYTER_TOKEN:-secret}
    networks:
      - app-network

networks:
  app-network:
    driver: bridge
```

---

## 📊 監控和日誌方案

### 1. 應用程式日誌增強

修改 `src/app.py` 增加日誌:

```python
import logging
from logging.handlers import RotatingFileHandler

# 配置日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler('logs/app.log', maxBytes=10485760, backupCount=5),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def predict_price(bedrooms, bathrooms, area):
    logger.info(f"Prediction request: bedrooms={bedrooms}, bathrooms={bathrooms}, area={area}")
    try:
        input_data = pd.DataFrame([[bedrooms, bathrooms, area]], columns=['bedrooms', 'bathrooms', 'area'])
        prediction = model.predict(input_data)
        logger.info(f"Prediction result: {prediction[0]}")
        return float(prediction[0])
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}", exc_info=True)
        raise
```

### 2. Docker Compose 加入 Prometheus + Grafana

```yaml
  prometheus:
    image: prom/prometheus:latest
    container_name: housing-prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    networks:
      - app-network

  grafana:
    image: grafana/grafana:latest
    container_name: housing-grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD:-admin}
    volumes:
      - grafana-data:/var/lib/grafana
    networks:
      - app-network

volumes:
  prometheus-data:
  grafana-data:
```

### 3. Prometheus 配置範例

創建 `monitoring/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'housing-prediction'
    static_configs:
      - targets: ['web:7860']
```

---

## 🔄 自動化部署建議

### 1. 使用 Makefile 簡化操作

創建 `Makefile`:

```makefile
.PHONY: build up down restart logs test clean deploy

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

test:
	docker-compose exec web pytest tests/

clean:
	docker-compose down -v
	docker system prune -f

deploy:
	git pull origin main
	docker-compose down
	docker-compose build
	docker-compose up -d
```

### 2. 環境變數管理

創建 `.env.example`:

```bash
# Application
LOG_LEVEL=INFO
PORT=7860

# Jupyter
JUPYTER_TOKEN=your-secure-token

# Monitoring
GRAFANA_PASSWORD=admin
PROMETHEUS_RETENTION=15d

# Docker
COMPOSE_PROJECT_NAME=housing-prediction
```

### 3. 健康檢查腳本

創建 `scripts/healthcheck.sh`:

```bash
#!/bin/bash
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:7860)
if [ $response -eq 200 ]; then
    echo "✅ Service is healthy"
    exit 0
else
    echo "❌ Service is unhealthy (HTTP $response)"
    exit 1
fi
```

---

## 🔒 安全性建議

1. **使用非 root 用戶運行容器** ✅ (已加入優化 Dockerfile)
2. **只讀掛載敏感目錄** (data, models)
3. **環境變數管理**: 使用 `.env` 檔案，不提交到版本控制
4. **定期更新依賴套件**: 使用 `pip-audit` 檢查漏洞
5. **限制容器資源**: 

```yaml
services:
  web:
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 2G
        reservations:
          cpus: '0.5'
          memory: 1G
```

---

## 📝 開發工作流程建議

1. **本地開發**: `make up`
2. **查看日誌**: `make logs`
3. **運行測試**: `make test`
4. **代碼提交**: Push 到 GitHub 觸發 CI/CD
5. **自動部署**: Main 分支自動部署到生產環境

---

## 🎯 後續改進建議

- [ ] 實作單元測試和整合測試
- [ ] 增加模型版本管理 (MLflow)
- [ ] 實作藍綠部署或金絲雀部署
- [ ] 增加 API 限流機制
- [ ] 建立備份和災難恢復計畫
- [ ] 實作分散式追蹤 (Jaeger/OpenTelemetry)

---

**最後更新**: 2025-11-02
**維護者**: DevOps Team
