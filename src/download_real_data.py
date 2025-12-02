"""
下載內政部實價登錄資料
Download real estate transaction data from Taiwan's Ministry of Interior
"""
import requests
import pandas as pd
import zipfile
import io
import os
from pathlib import Path
import logging
from config import ensure_directories

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 城市代碼對照表
CITY_CODES = {
    '台北市': 'A',
    '新北市': 'F',
    '桃園市': 'H',
    '台中市': 'B',
    '台南市': 'D',
    '高雄市': 'E',
}

def download_real_estate_data(city='新北市', year=113, season=1, output_dir='data/raw'):
    """
    下載實價登錄資料
    
    Parameters:
    - city: 城市名稱（如：'新北市'）
    - year: 民國年（如：113 = 2024年）
    - season: 季度（1-4）
    - output_dir: 輸出目錄
    
    Returns:
    - DataFrame: 下載的資料
    """
    ensure_directories()
    
    # 取得城市代碼
    city_code = CITY_CODES.get(city)
    if not city_code:
        raise ValueError(f"不支援的城市：{city}。支援的城市：{list(CITY_CODES.keys())}")
    
    # 建立下載 URL
    season_code = f"{year}S{season}"
    url = f"https://plvr.land.moi.gov.tw/DownloadSeason?season={season_code}&type=zip&fileName={city_code}_lvr_land_A.zip"
    
    logger.info(f"正在下載 {city} {year}年第{season}季 的實價登錄資料...")
    logger.info(f"URL: {url}")
    
    try:
        # 下載 ZIP 檔案
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # 檢查回應內容
        content_type = response.headers.get('Content-Type', '')
        content_length = len(response.content)
        logger.info(f"回應類型：{content_type}")
        logger.info(f"回應大小：{content_length} bytes")
        
        # 檢查是否真的是 ZIP 檔案
        if content_length < 100:
            logger.error(f"回應內容太小，可能不是有效的 ZIP 檔案")
            logger.error(f"回應內容前200字元：{response.content[:200]}")
            raise ValueError("下載的檔案無效或該季度資料尚未發布")
        
        # 嘗試解壓縮
        try:
            with zipfile.ZipFile(io.BytesIO(response.content)) as zip_file:
                # 找到 CSV 檔案
                csv_files = [f for f in zip_file.namelist() if f.endswith('.csv')]
                
                if not csv_files:
                    raise ValueError("ZIP 檔案中沒有找到 CSV 檔案")
                
                logger.info(f"找到 {len(csv_files)} 個 CSV 檔案")
                
                # 讀取所有 CSV 並合併
                dfs = []
                for csv_file in csv_files:
                    logger.info(f"正在讀取：{csv_file}")
                    with zip_file.open(csv_file) as f:
                        # 實價登錄資料使用 Big5 編碼
                        df = pd.read_csv(f, encoding='big5')
                        dfs.append(df)
                
                # 合併所有資料
                data = pd.concat(dfs, ignore_index=True)
                logger.info(f"成功下載 {len(data)} 筆交易資料")
                
                # 儲存原始資料
                output_path = os.path.join(output_dir, f'real_estate_raw_{city}_{year}S{season}.csv')
                data.to_csv(output_path, index=False, encoding='utf-8-sig')
                logger.info(f"原始資料已儲存至：{output_path}")
                
                # 顯示資料摘要
                logger.info("\n資料欄位：")
                logger.info(f"{list(data.columns)}")
                logger.info(f"\n資料形狀：{data.shape}")
                logger.info(f"\n前5筆資料：")
                logger.info(f"\n{data.head()}")
                
                return data
                
        except zipfile.BadZipFile:
            logger.error("\n" + "="*60)
            logger.error("❌ 下載的檔案不是有效的 ZIP 格式")
            logger.error("="*60)
            logger.error("\n可能的原因：")
            logger.error("1. 該季度的資料尚未發布")
            logger.error(f"   → {year}年第{season}季的資料可能還未公開")
            logger.error("2. 實價登錄網站的 API 已更改")
            logger.error("3. 網路連線問題")
            logger.error("\n💡 建議解決方案：")
            logger.error("\n方案 1：嘗試較早的季度")
            logger.error("   例如：112年第4季（2023年Q4）")
            logger.error("   指令：python src/download_real_data.py --city 新北市 --year 112 --season 4")
            logger.error("\n方案 2：手動下載")
            logger.error("   1. 訪問：https://plvr.land.moi.gov.tw/")
            logger.error("   2. 選擇「不動產買賣」→「新北市」→ 選擇時間範圍")
            logger.error("   3. 下載 CSV 檔案")
            logger.error("   4. 使用清理腳本：")
            logger.error("      python src/clean_real_data.py --input 下載的檔案.csv")
            logger.error("\n方案 3：使用模擬資料（目前方案）")
            logger.error("   指令：python src/generate_sample_data.py")
            logger.error("="*60)
            raise ValueError("無法解壓縮下載的檔案，請參考上述建議")
            
    except requests.exceptions.RequestException as e:
        logger.error(f"\n下載失敗：{str(e)}")
        logger.error("\n請確認：")
        logger.error("1. 網路連線正常")
        logger.error("2. 年份和季度正確（如：112年第4季）")
        logger.error("3. 實價登錄網站正常運作")
        raise
    except Exception as e:
        logger.error(f"\n處理資料時發生錯誤：{str(e)}")
        raise

def download_multiple_seasons(city='新北市', year=113, seasons=[1, 2, 3, 4]):
    """
    下載多個季度的資料並合併
    
    Parameters:
    - city: 城市名稱
    - year: 民國年
    - seasons: 季度列表
    
    Returns:
    - DataFrame: 合併後的資料
    """
    all_data = []
    
    for season in seasons:
        try:
            data = download_real_estate_data(city, year, season)
            all_data.append(data)
            logger.info(f"✓ 第{season}季下載完成")
        except Exception as e:
            logger.warning(f"✗ 第{season}季下載失敗：{str(e)}")
            continue
    
    if not all_data:
        raise ValueError("沒有成功下載任何資料")
    
    # 合併所有季度
    combined_data = pd.concat(all_data, ignore_index=True)
    logger.info(f"\n總共下載 {len(combined_data)} 筆交易資料")
    
    # 儲存合併資料
    output_path = f'data/raw/real_estate_raw_{city}_{year}_all.csv'
    combined_data.to_csv(output_path, index=False, encoding='utf-8-sig')
    logger.info(f"合併資料已儲存至：{output_path}")
    
    return combined_data

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='下載實價登錄資料')
    parser.add_argument('--city', type=str, default='新北市', 
                        help='城市名稱（預設：新北市）')
    parser.add_argument('--year', type=int, default=112, 
                        help='民國年（預設：112，建議使用112而非113）')
    parser.add_argument('--season', type=int, default=4, 
                        help='季度 1-4（預設：4）')
    parser.add_argument('--all-seasons', action='store_true',
                        help='下載整年度的所有季度')
    
    args = parser.parse_args()
    
    # 提示使用者
    if args.year >= 113:
        logger.warning("\n" + "="*60)
        logger.warning("⚠️  注意：您選擇的年份較新（113年或更新）")
        logger.warning("="*60)
        logger.warning("該年份的資料可能尚未發布或不完整。")
        logger.warning("建議使用較早的年份，例如：")
        logger.warning("  --year 112 --season 4  （2023年第4季）")
        logger.warning("  --year 112 --season 3  （2023年第3季）")
        logger.warning("="*60 + "\n")
    
    try:
        if args.all_seasons:
            download_multiple_seasons(args.city, args.year, [1, 2, 3, 4])
        else:
            download_real_estate_data(args.city, args.year, args.season)
        
        logger.info("\n" + "="*60)
        logger.info("✓ 下載完成！")
        logger.info("="*60)
        logger.info("下一步：執行 python src/clean_real_data.py 來清理資料")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"\n✗ 下載失敗：{str(e)}")
        exit(1)