#!/usr/bin/env python3
"""
AI Real Estate Investment Analyzer (AWS Bedrock + Claude)
房產投資智能分析器 (使用 AWS Bedrock Claude Sonnet 4)

功能:
- 分析房價預測結果的市場定位
- 提供投資建議與風險評估
- 區域市場趨勢分析
- 價格合理性評估
- 未來增值潛力預測

作者: GitHub Copilot
日期: 2025-12-02
版本: v1.0
"""

import os
import json
import logging
from typing import Dict, Optional
from datetime import datetime

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class RealEstateAIAnalyzer:
    """房產投資 AI 分析器 (使用 AWS Bedrock Claude)"""
    
    def __init__(self, enable_ai: bool = True):
        """
        初始化 AI 分析器
        
        Args:
            enable_ai: 是否啟用 AI 分析
        """
        self.enable_ai = enable_ai
        self.bedrock_runtime = None
        self.model_id = None
        
        if self.enable_ai:
            self._initialize_bedrock()
    
    def _initialize_bedrock(self):
        """初始化 AWS Bedrock Claude"""
        try:
            # 從環境變數讀取配置
            aws_region = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-west-2"))
            aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
            aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
            
            # Claude Sonnet 4 模型 ID
            self.model_id = os.getenv(
                "ANTHROPIC_MODEL",
                "us.anthropic.claude-sonnet-4-20250514-v1:0"
            )
            
            logger.info(f"🤖 初始化 AI 分析引擎...")
            logger.info(f"   Model: {self.model_id}")
            logger.info(f"   Region: {aws_region}")
            
            # 建立 Bedrock Runtime 客戶端
            if aws_access_key and aws_secret_key:
                self.bedrock_runtime = boto3.client(
                    service_name='bedrock-runtime',
                    region_name=aws_region,
                    aws_access_key_id=aws_access_key,
                    aws_secret_access_key=aws_secret_key
                )
            else:
                # 使用 AWS CLI 配置或 IAM Role
                self.bedrock_runtime = boto3.client(
                    service_name='bedrock-runtime',
                    region_name=aws_region
                )
            
            logger.info(f"✅ AWS Bedrock Claude 初始化成功")
            
        except Exception as e:
            logger.warning(f"⚠️ AI 初始化失敗: {e}")
            logger.warning("   將繼續使用傳統預測功能，但不提供 AI 分析")
            self.enable_ai = False
    
    def analyze_house_prediction(
        self,
        bedrooms: int,
        bathrooms: int,
        area_ping: float,
        predicted_price: float,
        model_metrics: Dict,
        include_investment_advice: bool = True
    ) -> Optional[str]:
        """
        分析房價預測結果並提供投資建議
        
        Args:
            bedrooms: 臥室數量
            bathrooms: 浴室數量
            area_ping: 坪數
            predicted_price: 預測房價 (新台幣)
            model_metrics: 模型評估指標 (R², RMSE, MAE)
            include_investment_advice: 是否包含投資建議
            
        Returns:
            AI 分析報告 (Markdown 格式)
        """
        if not self.enable_ai or not self.bedrock_runtime:
            return None
        
        try:
            # 準備分析提示詞
            prompt = self._build_analysis_prompt(
                bedrooms=bedrooms,
                bathrooms=bathrooms,
                area_ping=area_ping,
                predicted_price=predicted_price,
                model_metrics=model_metrics,
                include_investment_advice=include_investment_advice
            )
            
            logger.info(f"🔍 正在進行 AI 深度分析...")
            
            # 呼叫 AWS Bedrock Claude API
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 4096,
                    "temperature": 0.3,  # 較低溫度以獲得更精確的分析
                    "top_p": 0.95,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            )
            
            # 解析回應
            response_body = json.loads(response['body'].read())
            ai_analysis = response_body['content'][0]['text']
            
            logger.info(f"✅ AI 分析完成")
            
            return ai_analysis
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"❌ AWS Bedrock API 錯誤 [{error_code}]: {error_message}")
            return None
        except Exception as e:
            logger.error(f"❌ AI 分析失敗: {e}", exc_info=True)
            return None
    
    def _build_analysis_prompt(
        self,
        bedrooms: int,
        bathrooms: int,
        area_ping: float,
        predicted_price: float,
        model_metrics: Dict,
        include_investment_advice: bool
    ) -> str:
        """建構 AI 分析提示詞"""
        
        area_sqft = area_ping * 35.58
        area_sqm = area_ping * 3.306
        price_per_ping = predicted_price / area_ping
        
        # 模型可信度評估
        r2_score = model_metrics.get('test_r2', 0)
        rmse = model_metrics.get('test_rmse', 0)
        mae = model_metrics.get('test_mae', 0)
        
        if r2_score >= 0.8:
            model_confidence = "高 (R² ≥ 0.8)"
        elif r2_score >= 0.6:
            model_confidence = "中 (0.6 ≤ R² < 0.8)"
        else:
            model_confidence = "低 (R² < 0.6)"
        
        prompt = f"""你是一位專業的房地產投資分析專家，專門分析新北市的房地產市場。請根據以下機器學習模型的預測結果，提供深入的投資分析與建議。

## 📊 房屋基本資訊
- **臥室數量**: {bedrooms} 間
- **浴室數量**: {bathrooms} 間
- **建物坪數**: {area_ping:.1f} 坪 ({area_sqft:.2f} 平方英尺 / {area_sqm:.2f} 平方公尺)

## 💰 預測價格資訊
- **預測總價**: NT$ {predicted_price:,.0f}
- **每坪單價**: NT$ {price_per_ping:,.0f}

## 🎯 模型可信度評估
- **R² 分數**: {r2_score:.4f}
- **RMSE**: NT$ {rmse:,.0f}
- **MAE**: NT$ {mae:,.0f}
- **模型可信度**: {model_confidence}

## 📈 市場參考資訊 (2024-2025 新北市)
根據實價登錄與市場統計資料:
- **新北市平均房價**: 約 NT$ 28-35 萬/坪
- **核心區域** (板橋、新店、中和): NT$ 40-60 萬/坪
- **次核心區域** (土城、三重、蘆洲): NT$ 30-45 萬/坪
- **外圍區域** (三峽、鶯歌、淡水): NT$ 20-30 萬/坪

---

請提供以下專業分析 (使用繁體中文，Markdown 格式):

### 1. 💡 價格定位分析
- 評估預測價格在新北市場的定位 (高於市場/符合市場/低於市場)
- 根據坪數、房型推測可能的區域與物件類型
- 分析每坪單價的市場競爭力

### 2. 🎯 模型預測可信度說明
- 解釋 R² 分數的含義與這次預測的可靠程度
- 說明預測誤差範圍 (基於 RMSE 和 MAE)
- 提供預測價格的可能波動區間

### 3. 📊 房型市場分析
- 分析此房型 ({bedrooms}房{bathrooms}衛) 在新北市的市場需求
- 說明坪數 ({area_ping:.1f}坪) 對應的目標客群
- 評估此房型的市場流動性 (容易出售/出租程度)

### 4. 🏠 物件優劣勢評估
基於房型與價格分析物件特點:
- **優勢** (3-4 點)
- **劣勢** (2-3 點)
- **潛在風險** (1-2 點)

{f'''### 5. 💼 投資建議
提供專業投資建議:
- **投資價值評分**: X/10 分
- **適合投資類型**: 自住/收租/短期投資/長期持有
- **建議操作策略**: 具體的購買、議價或投資建議
- **預期投資報酬**: 評估可能的年化報酬率或增值潛力
- **風險提醒**: 需要注意的投資風險

### 6. 🔍 進一步調查建議
建議購買前應確認的關鍵項目:
- 區域位置與交通條件
- 建物屋齡與管理狀況
- 周邊生活機能
- 其他重要因素''' if include_investment_advice else ''}

---

**📝 分析原則**:
1. 客觀專業，避免過度樂觀或悲觀
2. 提供具體數據支持觀點
3. 考量新北市當前房市趨勢 (2024-2025)
4. 給予可操作的實用建議
5. 明確說明預測的不確定性與風險

請以專業房地產顧問的角度，提供深入、實用、可操作的分析報告。"""

        return prompt
    
    def quick_analysis(self, predicted_price: float, area_ping: float) -> str:
        """
        快速分析 (不使用 AI)
        
        Args:
            predicted_price: 預測房價
            area_ping: 坪數
            
        Returns:
            簡易分析結果
        """
        price_per_ping = predicted_price / area_ping
        
        analysis = "## 💡 快速分析\n\n"
        
        # 價格等級判斷
        if price_per_ping >= 600000:
            analysis += "**價格等級**: 🔴 高價位 (≥ 60萬/坪)\n"
            analysis += "- 可能位於核心精華區 (板橋、新店、中和)\n"
            analysis += "- 建議確認建物屋齡、地段、交通條件\n"
        elif price_per_ping >= 400000:
            analysis += "**價格等級**: 🟡 中高價位 (40-60萬/坪)\n"
            analysis += "- 可能位於次核心區域或新興發展區\n"
            analysis += "- 價格處於合理範圍\n"
        elif price_per_ping >= 250000:
            analysis += "**價格等級**: 🟢 中等價位 (25-40萬/坪)\n"
            analysis += "- 新北市平均價位範圍\n"
            analysis += "- 適合首購或自住需求\n"
        else:
            analysis += "**價格等級**: 🔵 經濟實惠 (< 25萬/坪)\n"
            analysis += "- 可能位於外圍區域\n"
            analysis += "- 適合預算有限的買家\n"
        
        analysis += f"\n💰 **建議議價空間**: {predicted_price * 0.05:,.0f} - {predicted_price * 0.1:,.0f} 元 (5-10%)\n"
        
        return analysis


# 測試函數
def test_ai_analyzer():
    """測試 AI 分析器"""
    analyzer = RealEstateAIAnalyzer(enable_ai=True)
    
    if analyzer.enable_ai:
        result = analyzer.analyze_house_prediction(
            bedrooms=3,
            bathrooms=2,
            area_ping=30,
            predicted_price=15000000,
            model_metrics={
                'test_r2': 0.6834,
                'test_rmse': 5083700,
                'test_mae': 4192085
            },
            include_investment_advice=True
        )
        
        if result:
            print("=" * 80)
            print("🤖 AI 分析報告")
            print("=" * 80)
            print(result)
        else:
            print("❌ AI 分析失敗")
    else:
        print("⚠️ AI 功能未啟用")
        quick_result = analyzer.quick_analysis(15000000, 30)
        print(quick_result)


if __name__ == "__main__":
    # 配置日誌
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    test_ai_analyzer()
