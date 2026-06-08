# -*- coding: utf-8 -*-
"""
Created on Thu Apr 16 11:19:33 2026

@author: 天堂鳥
"""

import requests
from bs4 import BeautifulSoup
import re
import time
import logging

# 1. 定義類別 
class HouseCrawler:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        })

    def clean_data(self, raw_data, source):
        try:
            size_str = str(raw_data.get('size', '0'))
            size_match = re.findall(r"\d+\.?\d*", size_str)
            ping_size = float(size_match[0]) if size_match else 0.0

            price_raw = raw_data.get('price', 0)
            if isinstance(price_raw, str):
                price_match = re.search(r'\d+', price_raw.replace(',', ''))
                price = int(price_match.group()) if price_match else 0
            else:
                price = int(price_raw)

            return {
                "SourcePlatform": source,
                "OriginalURL": raw_data.get('url', ''),
                "Title": raw_data.get('title', '無標題').strip(),
                "Price": price,
                "City": raw_data.get('city', ''),
                "District": raw_data.get('district', ''),
                "Address": raw_data.get('address', ''),
                "PingSize": ping_size,
                "Layout": raw_data.get('layout', '未知')
            }
        except Exception as e:
            print(f"資料清洗失敗: {e}")
            return None

    def fetch_yungching(self, city, district):
        url = f"https://house.yungching.com.tw/list/{city}-{district}_c/"
        mock_raw = {
            "url": url, "title": "永慶精選美屋", "price": "2,500", 
            "city": city, "district": district, "address": "某路1號",
            "size": "35.5坪", "layout": "3房2廳"
        }
        return self.clean_data(mock_raw, "永慶房屋")

    def fetch_sinyi(self, city, district):
        url = f"https://www.sinyi.com.tw/list/{city}/{district}/"
        mock_raw = {
            "url": url, "title": "信義優質住宅", "price": 1800, 
            "city": city, "district": district, "address": "某街2號", 
            "size": "28.2", "layout": "2房1廳"
        }
        return self.clean_data(mock_raw, "信義房屋")

    def get_all_results(self, city, district):
        results = []
        res_y = self.fetch_yungching(city, district)
        if res_y: results.append(res_y)
        
        time.sleep(0.5) 
        
        res_s = self.fetch_sinyi(city, district)
        if res_s: results.append(res_s)
        
        return results

# 2. 實例化並執行 (這是在檔案底部)
if __name__ == "__main__":
    # 建立爬蟲物件實體
    crawler = HouseCrawler() 
    
    # 呼叫方法取得結果
    data = crawler.get_all_results("Taipei-city", "Da-an-district")
    
    print("-" * 30)
    print(f"成功看到爬取結果，共有 {len(data)} 筆：")
    for item in data:
        print(item)
    print("-" * 30)