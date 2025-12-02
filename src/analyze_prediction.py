import pandas as pd
import numpy as np

# 讀取資料
df = pd.read_csv('data/raw/housing_data.csv')

print("=" * 60)
print("真實資料分析")
print("=" * 60)

# 基本統計
print(f"\n總筆數: {len(df)}")
print(f"\n價格統計:")
print(f"  平均: NT$ {df['price'].mean():,.0f}")
print(f"  中位數: NT$ {df['price'].median():,.0f}")
print(f"  最低: NT$ {df['price'].min():,.0f}")
print(f"  最高: NT$ {df['price'].max():,.0f}")

print(f"\n坪數統計:")
df['area_ping'] = df['area'] / 35.58
print(f"  平均: {df['area_ping'].mean():.1f} 坪")
print(f"  中位數: {df['area_ping'].median():.1f} 坪")
print(f"  最低: {df['area_ping'].min():.1f} 坪")
print(f"  最高: {df['area_ping'].max():.1f} 坪")

print(f"\n每坪單價統計:")
df['price_per_ping'] = df['price'] / df['area_ping']
print(f"  平均: NT$ {df['price_per_ping'].mean():,.0f}")
print(f"  中位數: NT$ {df['price_per_ping'].median():,.0f}")
print(f"  最低: NT$ {df['price_per_ping'].min():,.0f}")
print(f"  最高: NT$ {df['price_per_ping'].max():.0f}")

# 按房型分析
print(f"\n按房型分析:")
for bedrooms in sorted(df['bedrooms'].unique()):
    subset = df[df['bedrooms'] == bedrooms]
    print(f"\n  {int(bedrooms)}房 ({len(subset)}筆):")
    print(f"    平均價格: NT$ {subset['price'].mean():,.0f}")
    print(f"    平均坪數: {subset['area_ping'].mean():.1f} 坪")
    print(f"    平均每坪: NT$ {subset['price_per_ping'].mean():,.0f}")

# 找出類似的房子
print("\n" + "=" * 60)
print("尋找類似條件的房子")
print("=" * 60)

# 假設用戶輸入的條件（根據預測結果推測）
user_area_ping = 49  # 假設用戶輸入約49坪
user_bedrooms = 2
user_bathrooms = 2

print(f"\n用戶條件: {user_bedrooms}房{user_bathrooms}衛, 約{user_area_ping}坪")
print(f"預測價格: NT$ 9,425,590")
print(f"預測每坪: NT$ 192,359")

# 找相似的房子
similar = df[
    (df['bedrooms'] == user_bedrooms) & 
    (df['bathrooms'] == user_bathrooms) &
    (df['area_ping'] >= user_area_ping - 10) &
    (df['area_ping'] <= user_area_ping + 10)
]

if len(similar) > 0:
    print(f"\n找到 {len(similar)} 筆相似條件的房子:")
    for idx, row in similar.iterrows():
        print(f"\n  {row['district']}")
        print(f"    {int(row['bedrooms'])}房{int(row['bathrooms'])}衛, {row['area_ping']:.1f}坪")
        print(f"    總價: NT$ {row['price']:,.0f}")
        print(f"    每坪: NT$ {row['price_per_ping']:,.0f}")
        print(f"    屋齡: {int(row['age'])}年, {int(row['floor_num'])}樓/{int(row['total_floors_num'])}樓")
else:
    print("\n沒有找到完全相似的房子，顯示最接近的:")
    # 找最接近坪數的2房2衛
    similar_rooms = df[(df['bedrooms'] == user_bedrooms) & (df['bathrooms'] == user_bathrooms)]
    if len(similar_rooms) > 0:
        similar_rooms['area_diff'] = abs(similar_rooms['area_ping'] - user_area_ping)
        similar_rooms = similar_rooms.sort_values('area_diff').head(5)
        
        for idx, row in similar_rooms.iterrows():
            print(f"\n  {row['district']}")
            print(f"    {int(row['bedrooms'])}房{int(row['bathrooms'])}衛, {row['area_ping']:.1f}坪")
            print(f"    總價: NT$ {row['price']:,.0f}")
            print(f"    每坪: NT$ {row['price_per_ping']:,.0f}")
            print(f"    屋齡: {int(row['age'])}年, {int(row['floor_num'])}樓/{int(row['total_floors_num'])}樓")

print("\n" + "=" * 60)
print("可能的問題:")
print("=" * 60)
print("1. 資料量太少(22筆)，模型可能無法準確學習價格模式")
print("2. 資料中的房子條件差異很大(屋齡1-44年，價格450萬-2452萬)")
print("3. 缺少重要特徵如地段、交通、學區等")
print("4. 需要更多相似條件的訓練資料")