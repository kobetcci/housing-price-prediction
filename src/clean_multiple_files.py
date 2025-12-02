"""
清理和合併多個實價登錄檔案
支援 CSV 和 Excel 格式
"""

import pandas as pd
import numpy as np
import re
import os
import glob
from pathlib import Path

def chinese_to_number(s):
    """將中文數字轉換為阿拉伯數字"""
    chinese_num = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
        '十一': 11, '十二': 12, '十三': 13, '十四': 14, '十五': 15,
        '十六': 16, '十七': 17, '十八': 18, '十九': 19, '二十': 20
    }
    return chinese_num.get(str(s), s)

def extract_rooms(layout_str):
    """從格局字串提取房間數"""
    if pd.isna(layout_str):
        return None, None
    
    layout_str = str(layout_str)
    
    # 提取臥室數量
    bedrooms = re.search(r'(\d+)房', layout_str)
    bedrooms = int(bedrooms.group(1)) if bedrooms else None
    
    # 提取浴室數量
    bathrooms = re.search(r'(\d+)衛', layout_str)
    bathrooms = int(bathrooms.group(1)) if bathrooms else None
    
    return bedrooms, bathrooms

def extract_floor(floor_str):
    """從樓層字串提取樓層資訊"""
    if pd.isna(floor_str):
        return None, None
    
    floor_str = str(floor_str)
    
    # 處理 "六層/十九層" 或 "6層/19層" 格式
    match = re.search(r'(\d+|[一二三四五六七八九十]+)層[/／](\d+|[一二三四五六七八九十]+)層', floor_str)
    
    if match:
        floor_num = match.group(1)
        total_floors = match.group(2)
        
        # 轉換中文數字
        if not floor_num.isdigit():
            floor_num = chinese_to_number(floor_num)
        if not total_floors.isdigit():
            total_floors = chinese_to_number(total_floors)
        
        return int(floor_num), int(total_floors)
    
    return None, None

def standardize_column_names(df):
    """標準化欄位名稱"""
    column_mapping = {
        # 價格相關
        '總價元': 'price',
        '總價(元)': 'price',
        '交易價格(元)': 'price',
        '總價': 'price',
        
        # 面積相關
        '建物移轉總面積平方公尺': 'area_sqm',
        '建物移轉總面積(平方公尺)': 'area_sqm',
        '移轉總面積平方公尺': 'area_sqm',
        '建物面積': 'area_sqm',
        
        # 格局相關
        '建物現況格局-房': 'bedrooms',
        '建物現況格局-衛': 'bathrooms',
        '格局': 'layout',
        '房': 'bedrooms',
        '衛': 'bathrooms',
        
        # 建物類型
        '建物型態': 'building_type',
        '建物類型': 'building_type',
        
        # 屋齡
        '屋齡': 'age',
        '建築完成年月': 'build_date',
        
        # 樓層
        '總樓層數': 'total_floors_num',
        '移轉層次': 'floor_info',
        '樓層': 'floor_info',
        
        # 地段
        '鄉鎮市區': 'district',
        '區域': 'district',
        '土地區段位置或建物區門牌': 'address',
        '土地位置建物門牌': 'address',
    }
    
    # 重新命名欄位
    df = df.rename(columns=column_mapping)
    
    return df

def clean_single_file(file_path):
    """清理單一檔案"""
    print(f"\n處理檔案: {file_path}")
    
    # 讀取檔案
    if file_path.endswith('.csv'):
        try:
            df = pd.read_csv(file_path, encoding='utf-8')
        except:
            df = pd.read_csv(file_path, encoding='big5')
    elif file_path.endswith(('.xls', '.xlsx')):
        # 嘗試不同的 header 位置
        try:
            df = pd.read_excel(file_path, header=0)
        except:
            df = pd.read_excel(file_path, header=1)
    else:
        print(f"不支援的檔案格式: {file_path}")
        return None
    
    print(f"  原始資料: {len(df)} 筆")
    
    # 標準化欄位名稱
    df = standardize_column_names(df)
    
    # 檢查必要欄位
    required_cols = ['price']
    if not all(col in df.columns for col in required_cols):
        print(f"  ⚠️ 缺少必要欄位，跳過此檔案")
        print(f"  可用欄位: {df.columns.tolist()}")
        return None
    
    # 篩選住宅類型
    if 'building_type' in df.columns:
        residential_types = [
            '華廈', '住宅大樓', '公寓', '透天厝',
            '華廈(10層含以下有電梯)',
            '住宅大樓(11層含以上有電梯)',
            '公寓(5樓含以下無電梯)'
        ]
        df = df[df['building_type'].str.contains('|'.join(residential_types), na=False)]
        print(f"  篩選住宅類型後: {len(df)} 筆")
    
    # 處理價格
    if 'price' in df.columns:
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
        # 篩選合理價格範圍 (300萬 - 1億)
        df = df[(df['price'] >= 3000000) & (df['price'] <= 100000000)]
        print(f"  篩選價格範圍後: {len(df)} 筆")
    
    # 處理面積
    if 'area_sqm' in df.columns:
        df['area_sqm'] = pd.to_numeric(df['area_sqm'], errors='coerce')
        # 轉換為平方英尺 (1平方公尺 = 10.764 平方英尺)
        df['area'] = df['area_sqm'] * 10.764
        # 篩選合理面積 (5-100坪 = 177-3558平方英尺)
        df = df[(df['area'] >= 177) & (df['area'] <= 3558)]
        print(f"  篩選面積範圍後: {len(df)} 筆")
    
    # 處理格局
    if 'layout' in df.columns and 'bedrooms' not in df.columns:
        df[['bedrooms', 'bathrooms']] = df['layout'].apply(
            lambda x: pd.Series(extract_rooms(x))
        )
    
    # 處理樓層
    if 'floor_info' in df.columns:
        df[['floor_num', 'total_floors_num']] = df['floor_info'].apply(
            lambda x: pd.Series(extract_floor(x))
        )
    
    # 處理屋齡
    if 'build_date' in df.columns and 'age' not in df.columns:
        # 從建築完成年月計算屋齡
        current_year = 2024
        df['build_year'] = pd.to_numeric(df['build_date'].str[:3], errors='coerce') + 1911
        df['age'] = current_year - df['build_year']
    
    # 移除缺失值
    essential_cols = ['price', 'area']
    df = df.dropna(subset=essential_cols)
    
    print(f"  最終保留: {len(df)} 筆")
    
    return df

def merge_and_clean_files(input_dir='data/raw', output_file='data/raw/housing_data.csv'):
    """合併和清理多個檔案"""
    print("=" * 60)
    print("開始處理實價登錄資料")
    print("=" * 60)
    
    # 尋找所有支援的檔案
    file_patterns = ['*.csv', '*.xls', '*.xlsx']
    all_files = []
    for pattern in file_patterns:
        all_files.extend(glob.glob(os.path.join(input_dir, pattern)))
    
    # 排除輸出檔案本身
    all_files = [f for f in all_files if not f.endswith('housing_data.csv')]
    
    if not all_files:
        print("❌ 找不到任何資料檔案！")
        print(f"請將下載的檔案放到 {input_dir} 目錄")
        return
    
    print(f"\n找到 {len(all_files)} 個檔案:")
    for f in all_files:
        print(f"  - {os.path.basename(f)}")
    
    # 處理每個檔案
    all_dfs = []
    for file_path in all_files:
        df = clean_single_file(file_path)
        if df is not None and len(df) > 0:
            all_dfs.append(df)
    
    if not all_dfs:
        print("\n❌ 沒有成功處理任何檔案！")
        return
    
    # 合併所有資料
    print("\n" + "=" * 60)
    print("合併資料")
    print("=" * 60)
    
    combined_df = pd.concat(all_dfs, ignore_index=True)
    print(f"合併後總計: {len(combined_df)} 筆")
    
    # 移除重複資料
    before_dedup = len(combined_df)
    combined_df = combined_df.drop_duplicates()
    print(f"移除重複後: {len(combined_df)} 筆 (移除 {before_dedup - len(combined_df)} 筆)")
    
    # 選擇要保留的欄位
    output_columns = ['bedrooms', 'bathrooms', 'area', 'price']
    
    # 加入可選欄位（如果存在）
    optional_columns = ['age', 'floor_num', 'total_floors_num', 'building_type', 'district']
    for col in optional_columns:
        if col in combined_df.columns:
            output_columns.append(col)
    
    # 只保留存在的欄位
    output_columns = [col for col in output_columns if col in combined_df.columns]
    combined_df = combined_df[output_columns]
    
    # 儲存結果
    combined_df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print("\n" + "=" * 60)
    print("處理完成！")
    print("=" * 60)
    print(f"✅ 輸出檔案: {output_file}")
    print(f"✅ 總筆數: {len(combined_df)}")
    print(f"✅ 欄位: {output_columns}")
    
    # 顯示統計資訊
    print("\n資料統計:")
    print(f"  價格範圍: NT$ {combined_df['price'].min():,.0f} - {combined_df['price'].max():,.0f}")
    print(f"  平均價格: NT$ {combined_df['price'].mean():,.0f}")
    
    if 'area' in combined_df.columns:
        area_ping = combined_df['area'] / 35.58
        print(f"  坪數範圍: {area_ping.min():.1f} - {area_ping.max():.1f} 坪")
        print(f"  平均坪數: {area_ping.mean():.1f} 坪")
    
    if 'bedrooms' in combined_df.columns:
        print(f"\n房型分布:")
        for bedrooms in sorted(combined_df['bedrooms'].dropna().unique()):
            count = len(combined_df[combined_df['bedrooms'] == bedrooms])
            print(f"    {int(bedrooms)}房: {count} 筆")
    
    print("\n下一步:")
    print("  1. 執行 'python src/preprocess_data.py' 進行預處理")
    print("  2. 執行 'python src/train.py' 重新訓練模型")
    print("  3. 執行 'python src/evaluate.py' 評估模型")

if __name__ == '__main__':
    merge_and_clean_files()