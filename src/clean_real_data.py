"""
清理實價登錄資料並轉換為模型可用格式
Clean real estate transaction data for model training
"""
import pandas as pd
import numpy as np
import os
import logging
from config import RAW_DATA_FILE, ensure_directories

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def clean_real_estate_data(input_file, output_file=None):
    """
    清理實價登錄資料
    
    Parameters:
    - input_file: 原始資料檔案路徑
    - output_file: 輸出檔案路徑（預設：data/raw/housing_data.csv）
    
    Returns:
    - DataFrame: 清理後的資料
    """
    if output_file is None:
        output_file = RAW_DATA_FILE
    
    ensure_directories()
    
    logger.info(f"正在讀取資料：{input_file}")
    df = pd.read_csv(input_file)
    
    logger.info(f"原始資料：{len(df)} 筆")
    logger.info(f"原始欄位：{list(df.columns)}")
    
    # ===== 步驟 1: 篩選住宅交易 =====
    logger.info("\n步驟 1: 篩選住宅交易...")
    
    # 檢查欄位名稱（實價登錄的欄位名稱可能有變化）
    if '主要用途' in df.columns:
        df = df[df['主要用途'].str.contains('住', na=False)]
        logger.info(f"篩選後：{len(df)} 筆住宅交易")
    else:
        logger.warning("找不到'主要用途'欄位，跳過用途篩選")
    
    # ===== 步驟 2: 提取必要欄位 =====
    logger.info("\n步驟 2: 提取必要欄位...")
    
    # 建立欄位對照表（處理可能的欄位名稱變化）
    column_mapping = {
        '建物現況格局-房': 'bedrooms',
        '建物現況格局-廳': 'living_rooms',
        '建物現況格局-衛': 'bathrooms',
        '建物移轉總面積平方公尺': 'area_sqm',
        '總價元': 'price',
        '鄉鎮市區': 'district',
        '建築完成年月': 'building_date',
        '總樓層數': 'total_floors',
        '移轉層次': 'floor',
        '建物型態': 'building_type',
    }
    
    # 重新命名欄位
    available_columns = {k: v for k, v in column_mapping.items() if k in df.columns}
    df_clean = df[list(available_columns.keys())].copy()
    df_clean.rename(columns=available_columns, inplace=True)
    
    logger.info(f"提取的欄位：{list(df_clean.columns)}")
    
    # ===== 步驟 3: 資料清理 =====
    logger.info("\n步驟 3: 清理資料...")
    
    # 3.1 移除缺失值
    initial_count = len(df_clean)
    df_clean = df_clean.dropna(subset=['bedrooms', 'bathrooms', 'area_sqm', 'price'])
    logger.info(f"移除缺失值：{initial_count} → {len(df_clean)} 筆")
    
    # 3.2 轉換資料型態
    df_clean['bedrooms'] = pd.to_numeric(df_clean['bedrooms'], errors='coerce')
    df_clean['bathrooms'] = pd.to_numeric(df_clean['bathrooms'], errors='coerce')
    df_clean['area_sqm'] = pd.to_numeric(df_clean['area_sqm'], errors='coerce')
    df_clean['price'] = pd.to_numeric(df_clean['price'], errors='coerce')
    
    # 3.3 移除異常值
    df_clean = df_clean[
        (df_clean['bedrooms'] >= 1) & (df_clean['bedrooms'] <= 10) &
        (df_clean['bathrooms'] >= 1) & (df_clean['bathrooms'] <= 10) &
        (df_clean['area_sqm'] >= 10) & (df_clean['area_sqm'] <= 500) &  # 3-150坪
        (df_clean['price'] >= 1000000) & (df_clean['price'] <= 100000000)  # 100萬-1億
    ]
    logger.info(f"移除異常值後：{len(df_clean)} 筆")
    
    # ===== 步驟 4: 單位轉換 =====
    logger.info("\n步驟 4: 單位轉換...")
    
    # 4.1 平方公尺 → 平方英尺（保持與原始模型一致）
    # 1 平方公尺 = 10.764 平方英尺
    df_clean['area'] = df_clean['area_sqm'] * 10.764
    
    # 4.2 計算坪數（供參考）
    # 1 坪 = 3.306 平方公尺
    df_clean['area_ping'] = df_clean['area_sqm'] / 3.306
    
    logger.info(f"面積範圍：{df_clean['area_ping'].min():.1f} - {df_clean['area_ping'].max():.1f} 坪")
    
    # ===== 步驟 5: 處理進階特徵（如果有的話）=====
    logger.info("\n步驟 5: 處理進階特徵...")
    
    # 5.1 計算屋齡
    if 'building_date' in df_clean.columns:
        try:
            # 建築完成年月格式：1130101（民國年月日）
            df_clean['building_year'] = df_clean['building_date'].astype(str).str[:3].astype(int)
            current_year = 113  # 民國年
            df_clean['age'] = current_year - df_clean['building_year']
            df_clean['age'] = df_clean['age'].clip(0, 100)  # 限制在合理範圍
            logger.info(f"屋齡範圍：{df_clean['age'].min():.0f} - {df_clean['age'].max():.0f} 年")
        except Exception as e:
            logger.warning(f"無法計算屋齡：{str(e)}")
    
    # 5.2 處理樓層資訊
    if 'floor' in df_clean.columns and 'total_floors' in df_clean.columns:
        try:
            # 提取樓層數字（可能是 "3樓" 或 "三樓" 格式）
            df_clean['floor_num'] = pd.to_numeric(
                df_clean['floor'].astype(str).str.extract('(\d+)')[0], 
                errors='coerce'
            )
            df_clean['total_floors_num'] = pd.to_numeric(
                df_clean['total_floors'].astype(str).str.extract('(\d+)')[0], 
                errors='coerce'
            )
            logger.info("樓層資訊已處理")
        except Exception as e:
            logger.warning(f"無法處理樓層資訊：{str(e)}")
    
    # ===== 步驟 6: 選擇最終欄位 =====
    logger.info("\n步驟 6: 選擇最終欄位...")
    
    # 基本欄位（與原始模型相容）
    final_columns = ['bedrooms', 'bathrooms', 'area', 'price']
    
    # 加入進階欄位（如果存在）
    optional_columns = ['age', 'floor_num', 'total_floors_num', 'district', 'building_type']
    for col in optional_columns:
        if col in df_clean.columns and df_clean[col].notna().sum() > len(df_clean) * 0.5:
            final_columns.append(col)
            logger.info(f"✓ 加入欄位：{col}")
    
    df_final = df_clean[final_columns].copy()
    
    # ===== 步驟 7: 最終清理 =====
    logger.info("\n步驟 7: 最終清理...")
    
    # 移除任何剩餘的缺失值
    df_final = df_final.dropna()
    
    # 移除重複資料
    df_final = df_final.drop_duplicates()
    
    logger.info(f"最終資料：{len(df_final)} 筆")
    
    # ===== 步驟 8: 儲存資料 =====
    logger.info(f"\n步驟 8: 儲存資料至 {output_file}...")
    
    df_final.to_csv(output_file, index=False)
    
    # ===== 顯示統計資訊 =====
    logger.info("\n" + "="*50)
    logger.info("資料清理完成！")
    logger.info("="*50)
    logger.info(f"\n最終資料統計：")
    logger.info(f"\n{df_final.describe()}")
    logger.info(f"\n前5筆資料：")
    logger.info(f"\n{df_final.head()}")
    
    # 價格統計
    logger.info(f"\n價格統計：")
    logger.info(f"平均房價：NT$ {df_final['price'].mean():,.0f}")
    logger.info(f"中位數房價：NT$ {df_final['price'].median():,.0f}")
    logger.info(f"最低房價：NT$ {df_final['price'].min():,.0f}")
    logger.info(f"最高房價：NT$ {df_final['price'].max():,.0f}")
    
    # 面積統計
    if 'area_ping' in df_clean.columns:
        logger.info(f"\n面積統計：")
        logger.info(f"平均坪數：{df_clean.loc[df_final.index, 'area_ping'].mean():.1f} 坪")
        logger.info(f"中位數坪數：{df_clean.loc[df_final.index, 'area_ping'].median():.1f} 坪")
    
    logger.info("\n下一步：執行 python src/preprocess_data.py 來加入衍生特徵")
    logger.info("然後執行 python src/train.py 來訓練模型")
    
    return df_final

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='清理實價登錄資料')
    parser.add_argument('--input', type=str, required=True,
                        help='輸入檔案路徑（原始實價登錄資料）')
    parser.add_argument('--output', type=str, default=None,
                        help='輸出檔案路徑（預設：data/raw/housing_data.csv）')
    
    args = parser.parse_args()
    
    try:
        clean_real_estate_data(args.input, args.output)
        logger.info("\n✓ 清理完成！")
        
    except Exception as e:
        logger.error(f"\n✗ 清理失敗：{str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)