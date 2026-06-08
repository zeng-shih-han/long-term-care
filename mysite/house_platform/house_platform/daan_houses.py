# -*- coding: utf-8 -*-
"""
Created on Sat Apr 18 10:43:33 2026

@author: 天堂鳥
"""

import re
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class YungChingScraper:
    def __init__(self, headless=True):
        self.options = Options()
        if headless:
            self.options.add_argument('--headless')
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        self.driver = webdriver.Chrome(options=self.options)
        self.results = []

    def clean_numeric_data(self, text):
        if not text:
            return 0.0
        match = re.search(r"(\d+(\.\d+)?)", text.replace(',', ''))
        return float(match.group(1)) if match else 0.0

    def scrape_list(self, url):
        print(f"🚀 開始爬取搜尋結果...")
        self.driver.get(url)
        
        try:
            wait = WebDriverWait(self.driver, 10)
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "li.m-list-item")))
            self.driver.execute_script("window.scrollTo(0, 1000);")
            time.sleep(1.5)

            items = self.driver.find_elements(By.CSS_SELECTOR, "li.m-list-item")
            
            for item in items:
                try:
                    title_el = item.find_element(By.CSS_SELECTOR, "h3.item-title a")
                    title = title_el.get_attribute('title')
                    link = title_el.get_attribute('href')
                    price_text = item.find_element(By.CSS_SELECTOR, "span.price-num").text
                    detail_text = item.find_element(By.CSS_SELECTOR, "ul.item-info-detail").text
                    details = detail_text.split('/')

                    price = self.clean_numeric_data(price_text)
                    size = self.clean_numeric_data(details[1]) if len(details) > 1 else 0
                    unit_price = round(price / size, 2) if size > 0 else 0

                    clean_item = {
                        "案名": title.strip(),
                        "總價(萬)": price,
                        "坪數": size,
                        "單價(萬/坪)": unit_price,
                        "格局": details[2] if len(details) > 2 else "未知",
                        "屋齡": details[3].replace('年', '') if len(details) > 3 else "未知",
                        "連結": link,
                        "爬取時間": time.strftime("%Y-%m-%d %H:%M:%S")
                    }
                    self.results.append(clean_item)
                except:
                    continue
        except Exception as e:
            print(f"❌ 錯誤: {e}")
        
        return self.results

    def close(self):
        self.driver.quit()

# --- 執行與匯出部分 ---
if __name__ == "__main__":
    # 1. 執行爬蟲
    scraper = YungChingScraper(headless=True)
    target_url = "https://buy.yungching.com.tw/region/台北市-大安區_c/"
    raw_data = scraper.scrape_list(target_url)
    scraper.close()

    # 2. 處理資料
    if raw_data:
        df = pd.DataFrame(raw_data)
        
        # 依照「總價」由低到高排序
        df_sorted = df.sort_values(by="總價(萬)", ascending=True)

        # --- 重點：匯出 CSV ---
        file_name = "daan_houses.csv"
        # encoding="utf-8-sig" 是為了讓 Excel 開啟時不會出現中文亂碼
        df_sorted.to_csv(file_name, index=False, encoding="utf-8-sig")
        
        # 3. 顯示結果
        print("\n📊 數據預覽 (前 5 筆):")
        print("-" * 30)
        print(df_sorted[["案名", "總價(萬)", "單價(萬/坪)"]].head().to_string(index=False))
        print("-" * 30)
        print(f"✅ 匯出成功！檔案已儲存為: {file_name}")
        print(f"💡 本次共產出 {len(df_sorted)} 筆房屋資料")
    else:
        print("未抓取到資料。")