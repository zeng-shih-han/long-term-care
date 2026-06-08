# backend/app/models.py
from sqlalchemy import Column, Integer, String, ForeignKey, Date
from backend.app.database import Base

# 🌟 帳冊一：使用者帳號資料表 (全檔案只有這一個，絕對沒有雙胞胎)
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    full_name = Column(String, nullable=False)                         
    username = Column(String, unique=True, index=True, nullable=False)  
    email = Column(String, nullable=False)                             
    password_hash = Column(String, nullable=False)                     
    role = Column(String, default="user")                              

# 🌟 帳冊二：具備流水編號與生命週期的輔具資產管理總表 (全檔案也只有這一個)
class AssistiveItem(Base):
    __tablename__ = "assistive_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    item_code = Column(String, unique=True, index=True, nullable=False) # 自動流水號，如 AT-20260001
    category = Column(String, nullable=False)      # 輔具類別
    sub_category = Column(String, nullable=False)  # 輔具細項項目
    title = Column(String, nullable=False)         # 輔具名稱
    size = Column(String, nullable=False)          # 尺寸規格
    stock = Column(Integer, default=1)             # 實體現貨數量 (單件追蹤模式)
    image_url = Column(String, nullable=True)      # 照片路徑
    remark = Column(String, nullable=True)         # 備註說明
    
    # 庫存狀態：待整理、可借用、已借出、維修中、停用、已報廢
    status = Column(String, default="待整理")      
    
    # 捐贈追蹤欄位
    donor_name = Column(String, nullable=True)     # 捐贈者姓名
    donation_date = Column(String, nullable=True)   # 捐贈日期
    item_condition = Column(String, nullable=True)  # 輔具狀況外觀評估

    # 借用資訊與物流流向
    borrower_name = Column(String, nullable=True)  # 借用者姓名
    borrower_phone = Column(String, nullable=True) # 借用者聯絡電話
    borrow_date = Column(String, nullable=True)    # 借出日期
    expected_return_date = Column(String, nullable=True) # 預計歸還日期
    actual_return_date = Column(String, nullable=True)   # 實際歸還日期
    
    # 工作人員調度紀錄
    checkout_handler = Column(String, nullable=True) # 借出承辦人
    return_handler = Column(String, nullable=True)   # 歸還簽收人