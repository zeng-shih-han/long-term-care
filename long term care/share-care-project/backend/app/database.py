# backend/app/database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# 🌟 自動計算出專案根目錄的絕對路徑，防止 Windows 相對路徑迷航
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, "share_care.db")

# 鎖定 SQLite 絕對路徑
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

# 建立資料庫引擎
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 建立 Session 類別（用來執行資料庫的增刪查改）
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 建立所有資料模型 (Models) 的基底類別
Base = declarative_base()

# 輔助函式：每次 API 請求時獲取資料庫連線，用完自動關閉
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()