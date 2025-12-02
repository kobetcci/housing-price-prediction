"""
處理下載的實價登錄資料，篩選板橋區資料
"""

import pandas as pd
import numpy as np
import re

def chinese_to_number(s):
    """將中文數字轉換為阿拉伯數字"""
    chinese_num = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
        '十一': 11, '十二': 12, '十三': 13, '十四': 14, '十五': 15,
        '十六': 16, '十七': 17, '十八': 18, '十九': 19, '二十': 20,
        '二十一': 21, '二十二': 22, '二十三': 23, '二十四': 24, '二十五': 25,
        '三十': 30, '四十': 40, '五十': 50
    }
    return chinese_num.get(str(s), s)

def extract_floor(floor_str):
    """從樓層字串提取樓層資訊"""
    if pd.isna(floor_str) or str(floor_str).strip() == '':
        return None, None
    
    floor_str = str(floor_str)
    
    # 處理 "六層/十九層" 或 "6層/19層" 格式
    match = re.search(r'(\d+|[一二三四五六七八九十]+)層[/／](\d+|[一二三四五六七八九十]+)層', floor_str)
    
    if match:
        floor_num = match.group(1)
        total_floors = match.group(2)
        
        # 轉換中文數字
        if not str(floor_num).isdigit():
            floor_num = chinese_to_number(floor_num)
        if not str(total_floors).isdigit():
            total_floors = chinese_to_number(total_floors)
        
        try:
            return int(floor_num), int(total_floors)
        except:
            return None, None
    
    return None, None

def process_banqiao_data(input_file='data/raw/extracted/f_lvr_land_a.csv',
                         output_file='data/raw/housing_data.csv'):
    """處理板橋區資料"""
    
    print("=" * 60)
    print("處理板橋區實價登錄資料")
    print("=" * 60)
    
    # 讀取 schema 來建立欄位對應
    schema = pd.read_csv('data/raw/extracted/schema-main.csv')
    col_mapping = dict(zip(schema['title'], schema['name']))
    
    # 讀取資料（第一行是英文標題）
    df = pd.read_csv(input_file)
    print(f"\n原始資料: {len(df)} 筆")
    
    # 重新命名欄位為中文
    df.columns = [col_mapping.get(col, col) for col in df.columns]
    
    # 篩選板橋區
    df = df[df['鄉鎮市區'] == '板橋區']
    print(f"板橋區資料: {len(df)} 筆")
    
    # 篩選建物交易（排除純土地交易）
    df = df[df['交易標的'].str.contains('建物', na=False)]
    print(f"包含建物的交易: {len(df)} 筆")
    
    # 篩選住宅類型
    residential_types = ['華廈', '住宅大樓', '公寓', '透天厝']
    df = df[df['建物型態'].str.contains('|'.join(residential_types), na=False)]
    print(f"住宅類型: {len(df)} 筆")
    
    # 處理價格（總價元）
    df['price'] = pd.to_numeric(df['總價元'], errors='coerce')
    
    # 篩選合理價格範圍 (300萬 - 1億)
    df = df[(df['price'] >= 3000000) & (df['price'] <= 100000000)]
    print(f"合理價格範圍: {len(df)} 筆")
    
    # 處理面積（建物移轉總面積平方公尺）
    df['area_sqm'] = pd.to_numeric(df['建物移轉總面積平方公尺'], errors='coerce')
    
    # 轉換為平方英尺 (1平方公尺 = 10.764 平方英尺)
    df['area'] = df['area_sqm'] * 10.764
    
    # 篩選合理面積 (5-100坪 = 177-3558平方英尺)
    df = df[(df['area'] >= 177) & (df['area'] <= 3558)]
    print(f"合理面積範圍: {len(df)} 筆")
    
    # 處理房間數
    df['bedrooms'] = pd.to_numeric(df['建物現況格局-房'], errors='coerce')
    df['bathrooms'] = pd.to_numeric(df['建物現況格局-衛'], errors='coerce')
    
    # 處理屋齡（從建築完成年月計算）
    if '建築完成年月' in df.columns:
        # 民國年轉西元年，然後計算屋齡
        current_year = 2024
        df['build_year'] = pd.to_numeric(df['建築完成年月'].str[:3], errors='coerce') + 1911
        df['age'] = current_year - df['build_year']
        df['age'] = df['age'].clip(lower=0)  # 確保屋齡不為負數
    else:
        df['age'] = None
    
    # 處理樓層
    df[['floor_num', 'total_floors_num']] = df['移轉層次'].apply(
        lambda x: pd.Series(extract_floor(x))
    )
    
    # 處理建物類型
    df['building_type'] = df['建物型態']
    
    # 處理地段（使用土地位置建物門牌）
    df['district'] = df['土地位置建物門牌']
    
    # 移除缺失值
    essential_cols = ['price', 'area', 'bedrooms', 'bathrooms']
    df = df.dropna(subset=essential_cols)
    print(f"移除缺失值後: {len(df)} 筆")
    
    # 選擇要保留的欄位
    output_columns = ['bedrooms', 'bathrooms', 'area', 'price', 'age', 
                     'floor_num', 'total_floors_num', 'building_type', 'district']
    
    # 只保留存在的欄位
    output_columns = [col for col in output_columns if col in df.columns]
    result_df = df[output_columns]
    
    # 儲存結果
    result_df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print("\n" + "=" * 60)
    print("處理完成！")
    print("=" * 60)
    print(f"✅ 輸出檔案: {output_file}")
    print(f"✅ 總筆數: {len(result_df)}")
    print(f"✅ 欄位: {output_columns}")
    
    # 顯示統計資訊
    print("\n資料統計:")
    print(f"  價格範圍: NT$ {result_df['price'].min():,.0f} - {result_df['price'].max():,.0f}")
    print(f"  平均價格: NT$ {result_df['price'].mean():,.0f}")
    print(f"  中位數價格: NT$ {result_df['price'].median():,.0f}")
    
    area_ping = result_df['area'] / 35.58
    print(f"\n  坪數範圍: {area_ping.min():.1f} - {area_ping.max():.1f} 坪")
    print(f"  平均坪數: {area_ping.mean():.1f} 坪")
    
    price_per_ping = result_df['price'] / area_ping
    print(f"\n  每坪單價範圍: NT$ {price_per_ping.min():,.0f} - {price_per_ping.max():,.0f}")
    print(f"  平均每坪單價: NT$ {price_per_ping.mean():,.0f}")
    
    print(f"\n房型分布:")
    for bedrooms in sorted(result_df['bedrooms'].dropna().unique()):
        count = len(result_df[result_df['bedrooms'] == bedrooms])
        avg_price = result_df[result_df['bedrooms'] == bedrooms]['price'].mean()
        print(f"    {int(bedrooms)}房: {count} 筆 (平均價格: NT$ {avg_price:,.0f})")
    
    if 'building_type' in result_df.columns:
        print(f"\n建物類型分布:")
        for btype in result_df['building_type'].value_counts().head(5).index:
            count = len(result_df[result_df['building_type'] == btype])
            print(f"    {btype}: {count} 筆")
    
    print("\n下一步:")
    print("  1. 執行 'python src/preprocess_data.py' 進行預處理")
    print("  2. 執行 'python src/train.py' 重新訓練模型")
    print("  3. 執行 'python src/evaluate.py' 評估模型")
    print("  4. 執行 'python src/app.py' 啟動應用")

if __name__ == '__main__':
    process_banqiao_data()