"""
清理從實價登錄網站下載的 Excel 格式資料
專門處理標題在第一行資料的情況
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

def clean_excel_data(input_file, output_file=None):
    """
    清理 Excel 格式的實價登錄資料
    
    Parameters:
    - input_file: 原始 Excel 檔案路徑
    - output_file: 輸出檔案路徑（預設：data/raw/housing_data.csv）
    
    Returns:
    - DataFrame: 清理後的資料
    """
    if output_file is None:
        output_file = RAW_DATA_FILE
    
    ensure_directories()
    
    logger.info(f"正在讀取資料：{input_file}")
    
    # 讀取 Excel，跳過第一行（標題行）
    df = pd.read_excel(input_file, header=1)
    
    logger.info(f"原始資料：{len(df)} 筆")
    logger.info(f"原始欄位：{list(df.columns)}")
    
    # ===== 步驟 1: 重新命名欄位 =====
    logger.info("\n步驟 1: 重新命名欄位...")
    
    # 根據觀察到的資料結構重新命名
    column_names = {
        '編號': 'id',
        '地段位置或門牌': 'address',
        '社區簡稱': 'community',
        '交易日期': 'date',
        '總價(萬元)': 'price_wan',
        '單價(萬元/坪)': 'price_per_ping',
        '總面積(坪)': 'area_ping',
        '主建物佔比': 'main_building_ratio',
        '型態': 'building_type',
        '屋齡': 'age',
        '樓別/樓高': 'floor_info',
        '主要用途': 'usage',
        '交易標的': 'transaction_type',
        '交易筆棟數': 'transaction_count',
        '建物現況格局': 'layout',
        '車位總價(萬元)': 'parking_price',
        '管理組織': 'management',
        '電梯': 'elevator',
        '備註': 'note'
    }
    
    df.columns = list(column_names.values())
    logger.info(f"重新命名後的欄位：{list(df.columns)}")
    
    # ===== 步驟 2: 篩選住宅交易 =====
    logger.info("\n步驟 2: 篩選住宅交易...")
    
    initial_count = len(df)
    # 篩選住家用
    df = df[df['usage'].str.contains('住家用', na=False)]
    logger.info(f"篩選後：{len(df)} 筆住宅交易（移除 {initial_count - len(df)} 筆非住宅）")
    
    # ===== 步驟 3: 提取必要資訊 =====
    logger.info("\n步驟 3: 提取必要資訊...")
    
    # 3.1 處理價格（移除逗號並轉換為數字）
    df['price_wan'] = df['price_wan'].astype(str).str.replace(',', '').astype(float)
    df['price'] = df['price_wan'] * 10000  # 轉換為元
    
    # 3.2 處理面積
    df['area_ping'] = pd.to_numeric(df['area_ping'], errors='coerce')
    df['area'] = df['area_ping'] * 35.58  # 轉換為平方英尺
    
    # 3.3 提取臥室和浴室數量
    def extract_rooms(layout_str):
        """從格局字串提取房間數"""
        if pd.isna(layout_str):
            return None, None
        
        try:
            # 格式：2房2廳2衛
            import re
            bedrooms = re.search(r'(\d+)房', str(layout_str))
            bathrooms = re.search(r'(\d+)衛', str(layout_str))
            
            bedrooms = int(bedrooms.group(1)) if bedrooms else None
            bathrooms = int(bathrooms.group(1)) if bathrooms else None
            
            return bedrooms, bathrooms
        except:
            return None, None
    
    df[['bedrooms', 'bathrooms']] = df['layout'].apply(
        lambda x: pd.Series(extract_rooms(x))
    )
    
    # 3.4 處理屋齡
    df['age'] = pd.to_numeric(df['age'], errors='coerce')
    
    # 3.5 提取樓層資訊
    def extract_floor(floor_str):
        """從樓層字串提取樓層和總樓層"""
        if pd.isna(floor_str):
            return None, None
        
        try:
            import re
            # 格式：六層/十九層 或 6層/19層
            match = re.search(r'(\d+|[一二三四五六七八九十]+)層/(\d+|[一二三四五六七八九十]+)層', str(floor_str))
            if match:
                floor = match.group(1)
                total = match.group(2)
                
                # 轉換中文數字
                chinese_nums = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
                               '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}
                
                if floor in chinese_nums:
                    floor = chinese_nums[floor]
                if total in chinese_nums:
                    total = chinese_nums[total]
                
                return int(floor), int(total)
        except:
            pass
        return None, None
    
    df[['floor', 'total_floors']] = df['floor_info'].apply(
        lambda x: pd.Series(extract_floor(x))
    )
    
    # ===== 步驟 4: 清理資料 =====
    logger.info("\n步驟 4: 清理資料...")
    
    # 4.1 移除缺失值
    initial_count = len(df)
    df = df.dropna(subset=['bedrooms', 'bathrooms', 'area_ping', 'price'])
    logger.info(f"移除缺失值：{initial_count} → {len(df)} 筆")
    
    # 4.2 移除異常值
    df = df[
        (df['bedrooms'] >= 1) & (df['bedrooms'] <= 10) &
        (df['bathrooms'] >= 1) & (df['bathrooms'] <= 10) &
        (df['area_ping'] >= 5) & (df['area_ping'] <= 150) &
        (df['price'] >= 1000000) & (df['price'] <= 100000000)
    ]
    logger.info(f"移除異常值後：{len(df)} 筆")
    
    # ===== 步驟 5: 選擇最終欄位 =====
    logger.info("\n步驟 5: 選擇最終欄位...")
    
    # 基本欄位
    final_columns = ['bedrooms', 'bathrooms', 'area', 'price']
    
    # 加入進階欄位（如果存在且有效）
    optional_columns = {
        'age': 'age',
        'floor': 'floor_num',
        'total_floors': 'total_floors_num',
        'building_type': 'building_type',
        'community': 'district'
    }
    
    for col, new_name in optional_columns.items():
        if col in df.columns and df[col].notna().sum() > len(df) * 0.3:
            if new_name != col:
                df[new_name] = df[col]
            final_columns.append(new_name)
            logger.info(f"✓ 加入欄位：{new_name}")
    
    df_final = df[final_columns].copy()
    
    # ===== 步驟 6: 最終清理 =====
    logger.info("\n步驟 6: 最終清理...")
    
    # 移除任何剩餘的缺失值
    df_final = df_final.dropna()
    
    # 移除重複資料
    df_final = df_final.drop_duplicates()
    
    logger.info(f"最終資料：{len(df_final)} 筆")
    
    # ===== 步驟 7: 儲存資料 =====
    logger.info(f"\n步驟 7: 儲存資料至 {output_file}...")
    
    df_final.to_csv(output_file, index=False)
    
    # ===== 顯示統計資訊 =====
    logger.info("\n" + "="*60)
    logger.info("資料清理完成！")
    logger.info("="*60)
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
    
    # 面積統計（坪數）
    area_ping = df_final['area'] / 35.58
    logger.info(f"\n面積統計：")
    logger.info(f"平均坪數：{area_ping.mean():.1f} 坪")
    logger.info(f"中位數坪數：{area_ping.median():.1f} 坪")
    
    # 房間統計
    logger.info(f"\n房間統計：")
    logger.info(f"臥室分布：\n{df_final['bedrooms'].value_counts().sort_index()}")
    logger.info(f"\n浴室分布：\n{df_final['bathrooms'].value_counts().sort_index()}")
    
    logger.info("\n" + "="*60)
    logger.info("下一步：執行 python src/preprocess_data.py 來加入衍生特徵")
    logger.info("然後執行 python src/train.py 來訓練模型")
    logger.info("="*60)
    
    return df_final

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='清理 Excel 格式的實價登錄資料')
    parser.add_argument('--input', type=str, default='data/raw/Price.xls',
                        help='輸入檔案路徑（預設：data/raw/Price.xls）')
    parser.add_argument('--output', type=str, default=None,
                        help='輸出檔案路徑（預設：data/raw/housing_data.csv）')
    
    args = parser.parse_args()
    
    try:
        clean_excel_data(args.input, args.output)
        logger.info("\n✓ 清理完成！")
        
    except Exception as e:
        logger.error(f"\n✗ 清理失敗：{str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)