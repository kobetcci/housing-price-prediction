"""
分析下載的實價登錄 Excel 檔案
"""
import pandas as pd
import sys

def analyze_excel(file_path):
    """分析 Excel 檔案結構"""
    print("="*60)
    print("實價登錄資料分析")
    print("="*60)
    
    try:
        # 讀取 Excel 檔案
        df = pd.read_excel(file_path)
        
        print(f"\n檔案路徑: {file_path}")
        print(f"資料筆數: {len(df)}")
        print(f"欄位數量: {len(df.columns)}")
        
        print(f"\n欄位名稱:")
        print("-"*60)
        for i, col in enumerate(df.columns, 1):
            print(f"{i:2d}. {col}")
        
        print(f"\n前5筆資料:")
        print("-"*60)
        print(df.head().to_string())
        
        print(f"\n資料型態:")
        print("-"*60)
        print(df.dtypes)
        
        print(f"\n缺失值統計:")
        print("-"*60)
        missing = df.isnull().sum()
        if missing.sum() > 0:
            print(missing[missing > 0])
        else:
            print("無缺失值")
        
        print(f"\n數值欄位統計:")
        print("-"*60)
        print(df.describe())
        
        return df
        
    except Exception as e:
        print(f"\n錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    file_path = "data/raw/Price.xls"
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    
    df = analyze_excel(file_path)
    
    if df is not None:
        print("\n" + "="*60)
        print("分析完成！")
        print("="*60)
        print(f"\n這個檔案包含 {len(df)} 筆資料，{len(df.columns)} 個欄位")
        print("\n下一步：使用 clean_real_data.py 清理這個檔案")