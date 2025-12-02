"""
調試預測問題 - 檢查單位轉換
"""

import pandas as pd
import joblib

# 讀取處理後的資料
df = pd.read_csv('data/processed/processed_data.csv')

print("=" * 60)
print("資料單位檢查")
print("=" * 60)

# 檢查幾筆資料
print("\n前3筆資料:")
print(df[['bedrooms', 'bathrooms', 'area', 'price']].head(3))

# 計算每坪單價
df['area_ping'] = df['area'] / 35.58
df['price_per_ping'] = df['price'] / df['area_ping']

print("\n單位轉換驗證:")
print(f"第1筆資料:")
print(f"  面積: {df.iloc[0]['area']:.2f} sqft = {df.iloc[0]['area_ping']:.2f} 坪")
print(f"  價格: NT$ {df.iloc[0]['price']:,.0f}")
print(f"  每坪單價: NT$ {df.iloc[0]['price_per_ping']:,.0f}")

print("\n" + "=" * 60)
print("統計資訊")
print("=" * 60)
print(f"價格範圍: NT$ {df['price'].min():,.0f} - {df['price'].max():,.0f}")
print(f"坪數範圍: {df['area_ping'].min():.1f} - {df['area_ping'].max():.1f} 坪")
print(f"每坪單價範圍: NT$ {df['price_per_ping'].min():,.0f} - {df['price_per_ping'].max():,.0f}")
print(f"平均每坪單價: NT$ {df['price_per_ping'].mean():,.0f}")

# 測試預測
print("\n" + "=" * 60)
print("測試預測 (3房2衛49坪)")
print("=" * 60)

# 載入模型
model_data = joblib.load('models/regression_model.pkl')
model = model_data['model']
scaler = model_data['scaler']
feature_names = model_data['feature_names']

# 準備輸入
bedrooms = 3
bathrooms = 2
area_ping = 49
area_sqft = area_ping * 35.58

print(f"\n輸入:")
print(f"  臥室: {bedrooms}")
print(f"  浴室: {bathrooms}")
print(f"  坪數: {area_ping} 坪")
print(f"  面積: {area_sqft:.2f} sqft")

# 創建特徵
from utils.data_processing import preprocess_input

input_dict = {
    'bedrooms': bedrooms,
    'bathrooms': bathrooms,
    'area': area_sqft
}

input_dict = preprocess_input(input_dict)
input_df = pd.DataFrame([input_dict])[feature_names]

print(f"\n特徵:")
for col in feature_names:
    print(f"  {col}: {input_df[col].values[0]:.2f}")

# 預測
input_scaled = scaler.transform(input_df)
prediction = model.predict(input_scaled)[0]

print(f"\n預測結果:")
print(f"  預測價格: NT$ {prediction:,.0f}")
print(f"  每坪單價: NT$ {prediction/area_ping:,.0f}")

# 找出類似的房子
similar = df[
    (df['bedrooms'] == bedrooms) & 
    (df['bathrooms'] == bathrooms) &
    (df['area_ping'] >= area_ping - 10) &
    (df['area_ping'] <= area_ping + 10)
]

if len(similar) > 0:
    print(f"\n訓練資料中類似的房子 ({len(similar)} 筆):")
    for idx, row in similar.iterrows():
        print(f"  {int(row['bedrooms'])}房{int(row['bathrooms'])}衛, {row['area_ping']:.1f}坪, "
              f"NT$ {row['price']:,.0f} (每坪 NT$ {row['price_per_ping']:,.0f})")
else:
    print(f"\n⚠️ 訓練資料中沒有類似的房子")
    print(f"   最接近的3房2衛:")
    similar_3b2b = df[(df['bedrooms'] == 3) & (df['bathrooms'] == 2)].copy()
    similar_3b2b['area_diff'] = abs(similar_3b2b['area_ping'] - area_ping)
    similar_3b2b = similar_3b2b.sort_values('area_diff').head(3)
    
    for idx, row in similar_3b2b.iterrows():
        print(f"  {int(row['bedrooms'])}房{int(row['bathrooms'])}衛, {row['area_ping']:.1f}坪, "
              f"NT$ {row['price']:,.0f} (每坪 NT$ {row['price_per_ping']:,.0f})")