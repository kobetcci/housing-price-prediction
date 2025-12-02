import gradio as gr
import pandas as pd
import joblib
import os
import logging
from utils.data_processing import preprocess_input
from services.ai_analyzer import RealEstateAIAnalyzer
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize AI Analyzer
try:
    ai_analyzer = RealEstateAIAnalyzer(enable_ai=config.AI_ENABLED)
    if ai_analyzer.enable_ai:
        logger.info("🤖 AI 智能分析功能已啟用")
    else:
        logger.info("💡 AI 功能未啟用，將使用快速分析模式")
except Exception as e:
    logger.warning(f"⚠️ AI 分析器初始化失敗: {e}")
    ai_analyzer = RealEstateAIAnalyzer(enable_ai=False)

# Load the trained model with absolute path
model_path = os.path.join(os.path.dirname(__file__), '../models/regression_model.pkl')

try:
    model_data = joblib.load(model_path)
    
    # Check if it's the new format (dict) or old format (just model)
    if isinstance(model_data, dict):
        model = model_data['model']
        scaler = model_data['scaler']
        feature_names = model_data.get('feature_names', ['bedrooms', 'bathrooms', 'area'])
        model_name = model_data.get('model_name', 'Unknown')
        metrics = model_data.get('metrics', {})
        logger.info(f"Loaded model: {model_name}")
        logger.info(f"Model R² Score: {metrics.get('test_r2', 'N/A')}")
    else:
        # Old format - just the model
        model = model_data
        scaler = None
        feature_names = ['bedrooms', 'bathrooms', 'area']
        model_name = 'Legacy Model'
        metrics = {}
        logger.warning("Old model format detected. Please retrain for better performance.")
except Exception as e:
    logger.error(f"Failed to load model: {str(e)}")
    raise

def validate_input(bedrooms, bathrooms, area_ping):
    """驗證輸入特徵"""
    errors = []
    
    if bedrooms is None or not (1 <= bedrooms <= 10):
        errors.append("臥室數量必須在 1 到 10 之間")
    
    if bathrooms is None or not (1 <= bathrooms <= 10):
        errors.append("浴室數量必須在 1 到 10 之間")
    
    if area_ping is None or not (3 <= area_ping <= 150):
        errors.append("坪數必須在 3 到 150 坪之間")
    
    return errors

def predict_price(bedrooms, bathrooms, area_ping, enable_ai_analysis=True):
    """根據輸入特徵預測房價（面積以坪為單位）"""
    try:
        # Validate inputs
        errors = validate_input(bedrooms, bathrooms, area_ping)
        if errors:
            error_msg = "⚠️ 輸入驗證錯誤：\n" + "\n".join(f"• {err}" for err in errors)
            logger.warning(f"Invalid input: {errors}")
            return error_msg, ""
        
        # Convert ping to sq ft (1 ping = 35.58 sq ft)
        area_sqft = area_ping * 35.58
        
        # Log prediction request
        logger.info(f"Prediction request: bedrooms={bedrooms}, bathrooms={bathrooms}, area={area_ping} ping ({area_sqft:.2f} sq ft)")
        
        # Create input dictionary and add engineered features
        input_dict = {
            'bedrooms': bedrooms,
            'bathrooms': bathrooms,
            'area': area_sqft
        }
        
        # Add engineered features
        input_dict = preprocess_input(input_dict)
        
        # Create a DataFrame for the input with all features
        input_data = pd.DataFrame([input_dict])[feature_names]
        
        # Apply scaling if scaler exists
        if scaler is not None:
            input_scaled = scaler.transform(input_data)
        else:
            input_scaled = input_data
        
        # Make prediction
        prediction = model.predict(input_scaled)
        result = float(prediction[0])
        
        logger.info(f"Prediction result: NT$ {result:,.2f}")
        
        # Calculate price per ping
        price_per_ping = result / area_ping
        
        # Format basic output
        output = f"💰 預測房價：NT$ {result:,.0f}\n"
        output += f"📐 每坪單價：NT$ {price_per_ping:,.0f}\n"
        output += f"🏠 總坪數：{area_ping} 坪 ({area_sqft:.2f} 平方英尺)\n\n"
        output += f"📊 使用模型：{model_name}\n"
        if metrics:
            output += f"🎯 模型 R² 分數：{metrics.get('test_r2', 0):.4f}\n"
            output += f"📉 模型 RMSE：NT$ {metrics.get('test_rmse', 0):,.0f}\n"
            output += f"📏 模型 MAE：NT$ {metrics.get('test_mae', 0):,.0f}"
        
        # AI 智能分析
        ai_report = ""
        if enable_ai_analysis and ai_analyzer.enable_ai:
            logger.info("🤖 正在生成 AI 投資分析報告...")
            ai_report = ai_analyzer.analyze_house_prediction(
                bedrooms=int(bedrooms),
                bathrooms=int(bathrooms),
                area_ping=float(area_ping),
                predicted_price=result,
                model_metrics=metrics,
                include_investment_advice=config.INCLUDE_INVESTMENT_ADVICE
            )
            
            if ai_report:
                logger.info("✅ AI 分析報告生成成功")
            else:
                ai_report = "⚠️ AI 分析暫時無法使用，請稍後再試"
                logger.warning("AI 分析失敗")
        elif enable_ai_analysis:
            # 使用快速分析模式
            ai_report = ai_analyzer.quick_analysis(result, area_ping)
            ai_report = "## ⚡ 快速分析模式\n\n" + ai_report
            ai_report += "\n\n💡 **提示**: 設定 AWS Bedrock 憑證後可啟用完整 AI 分析功能"
        else:
            ai_report = "ℹ️ AI 分析功能已關閉"
        
        return output, ai_report
        
    except Exception as e:
        error_msg = f"❌ 預測錯誤：{str(e)}"
        logger.error(f"Prediction error: {str(e)}", exc_info=True)
        return error_msg, ""

# Build model info description
description = "輸入臥室數、浴室數和坪數來預測新北市房價。\n\n"
if metrics:
    description += f"**目前模型：** {model_name}\n"
    description += f"**R² 分數：** {metrics.get('test_r2', 0):.4f} | "
    description += f"**RMSE：** NT$ {metrics.get('test_rmse', 0):,.0f} | "
    description += f"**MAE：** NT$ {metrics.get('test_mae', 0):,.0f}\n\n"
description += "**有效範圍：** 臥室/浴室：1-10 間，坪數：3-150 坪\n"
description += "💡 **提示：** 1 坪 = 35.58 平方英尺 = 3.306 平方公尺"

# 建立 Gradio 介面說明
ai_status = "🤖 **AI 分析**: 已啟用" if ai_analyzer.enable_ai else "⚡ **AI 分析**: 快速模式"
description_with_ai = description + f"\n\n{ai_status}"

# Gradio interface with AI Analysis
with gr.Blocks(title="🏠 新北市房價預測系統 (Hybrid AI)") as iface:
    gr.Markdown(f"# 🏠 新北市房價預測系統 (Hybrid AI)")
    gr.Markdown(description_with_ai)
    
    with gr.Row():
        with gr.Column():
            bedrooms_input = gr.Number(label="臥室數量", minimum=1, maximum=10, value=3)
            bathrooms_input = gr.Number(label="浴室數量", minimum=1, maximum=10, value=2)
            area_input = gr.Number(label="坪數", minimum=3, maximum=150, value=30)
            ai_checkbox = gr.Checkbox(label="啟用 AI 智能分析", value=True)
            predict_btn = gr.Button("🔮 開始預測", variant="primary")
        
        with gr.Column():
            prediction_output = gr.Textbox(label="💰 預測結果", lines=10)
            ai_output = gr.Markdown(label="🤖 AI 投資分析報告")
    
    # Examples
    gr.Examples(
        examples=[
            [3, 2, 30, True],
            [4, 3, 45, True],
            [2, 1, 20, True],
            [5, 4, 60, True],
            [1, 1, 15, False]
        ],
        inputs=[bedrooms_input, bathrooms_input, area_input, ai_checkbox]
    )
    
    # Connect prediction function
    predict_btn.click(
        fn=predict_price,
        inputs=[bedrooms_input, bathrooms_input, area_input, ai_checkbox],
        outputs=[prediction_output, ai_output]
    )

if __name__ == "__main__":
    iface.launch(server_name="127.0.0.1", server_port=7860, share=False)