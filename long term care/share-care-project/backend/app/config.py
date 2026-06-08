# -*- coding: utf-8 -*-
"""
Created on Wed Jun  3 14:29:22 2026

@author: 天堂鳥
"""

# backend/app/config.py
from typing import List
from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "享輔・再相見 (Share-Care)"
    API_V1_STR: str = "/api/v1"
    
    # CORS 跨域設定 (LIFF 前端串接需要)
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # 資料庫設定 (預設一個範例本地 Postgres 連線字串)
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/share_care"
    
    # LINE Bot 憑證 (由環境變數注入)
    LINE_CHANNEL_SECRET: str = "your_channel_secret_here"
    LINE_CHANNEL_ACCESS_TOKEN: str = "your_channel_access_token_here"
    
    # LIFF ID 設定
    LIFF_ID_DONOR: str = "your_liff_id_donor_here"
    LIFF_ID_RECIPIENT: str = "your_liff_id_recipient_here"

    # 自動讀取專案根目錄的 .env 檔案
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8",
        extra="ignore" # 忽略多餘的環境變數，避免錯誤
    )

settings = Settings()