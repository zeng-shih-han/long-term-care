# -*- coding: utf-8 -*-
"""
Created on Wed Jun  3 14:17:20 2026

@author: 天堂鳥
"""

# 享輔・再相見 (Share-Care) — 永續輔具循環平台系統架構書 (architecture.md)

本文件定義「享輔・再相見」專案的 Python 專案目錄結構、各模組職責分工、架構設計規範與編碼慣例。本系統基於 **FastAPI** 框架，結合 **微縮版領域驅動設計 (Micro-DDD)** 與 **三層架構 (Layered Architecture)**，並將 LINE Bot 及 LIFF 網頁模組化整合。

---

## 一、 技術棧 (Tech Stack)
- **Web API & Routing:** FastAPI
- **LINE Integration:** LINE Bot SDK (v3+) & LINE LIFF (Frontend Engine)
- **Template Engine (LIFF Frontend):** Jinja2 (搭配原生 HTML5 / TailwindCSS / Vanilla JS)
- **ORM / Persistence:** SQLAlchemy (AsyncIO 模式) + Asyncpg
- **Database Migration:** Alembic
- **Database:** PostgreSQL
- **Configuration & Validation:** Pydantic (v2) + pydantic-settings

---

## 二、 專案整體目錄結構 (Directory Tree)

專案結構劃分為三大核心板塊：`backend/app`（主後端 API 與領域邏輯）、`bot/`（LINE 訊息與事件處理核心）、以及 `frontend_liff/`（LIFF 前端網頁與模板）。

```text
share-care-project/
│
├── .env.example               # 環境變數範本檔
├── .gitignore                 # Git 忽略清單
├── README.md                  # 專案說明文件
├── requirements.txt           # 專案依賴套件清單
├── alembic.ini                # Alembic 遷移設定檔
│
├── init_project.py            # 自動初始化目錄腳本
├── main.py                    # 專案統一啟動點 (FastAPI App Entry)
│
├── backend/
│   └── app/
│       ├── __init__.py
│       ├── config.py          # 全域環境變數配置 (Pydantic BaseSettings)
│       ├── database.py        # 資料庫非同步連線配置 (Engine, Session)
│       │
│       ├── core/              # 全域核心基礎設施
│       │   ├── exceptions.py  # 自定義業務異常 (Business Exceptions)
│       │   ├── security.py    # 加密、Token 驗證與權限控管
│       │   └── logger.py      # 日誌追蹤配置
│       │
│       ├── domains/           # 領域驅動模組層 (按業務模組拆分)
│       │   ├── __init__.py
│       │   │
│       │   ├── donor/         # 1. 捐贈者與輔具回收領域
│       │   │   ├── __init__.py
│       │   │   ├── api.py         # 路由層 (Routers)
│       │   │   ├── services.py    # 業務邏輯層 (Business Logic)
│       │   │   ├── repos.py       # 持久化抽離層 (Repositories)
│       │   │   ├── models.py      # SQLAlchemy ORM 模型
│       │   │   └── schemas.py     # Pydantic 資料驗證與 DTOs
│       │   │
│       │   ├── maintenance/   # 2. 維修、清消與零件拆解池領域
│       │   │   ├── __init__.py
│       │   │   ├── api.py
│       │   │   ├── services.py
│       │   │   ├── repos.py
│       │   │   ├── models.py
│       │   │   └── schemas.py
│       │   │
│       │   └── recipient/     # 3. 借用者與防濫用審查領域
│       │       ├── __init__.py
│       │       ├── api.py
│       │       ├── services.py
│       │       ├── repos.py
│       │       ├── models.py
│       │       └── schemas.py
│       │
│       └── migrations/        # Alembic 自動生成的資料庫遷移腳本
│           └── versions/
│
├── bot/                       # LINE Bot 模組層
│   ├── __init__.py
│   ├── handler.py             # LINE Webhook 事件分流器 (Webhook Router)
│   ├── flex_messages.py       # Flex Message (大字體、防呆圖卡) 模板工廠
│   └── services/              # 串接後端 Domain Services 的 Bot 專用轉接器
│       ├── __init__.py
│       ├── donor_bot.py       # 處理引導捐贈者的 Bot 流程
│       └── recipient_bot.py   # 處理引導借用者的 Bot 流程
│
├── frontend_liff/             # LIFF 前端輕量網頁層
│   ├── static/                # 靜態資源 (CSS, JS, Images)
│   │   ├── css/
│   │   │   └── main.css       # Tailwind CSS / 自訂樣式
│   │   └── js/
│   │       ├── liff-core.js   # LINE LIFF SDK 初始化與使用者 Profile 提取
│   │       ├── donor-form.js  # 捐贈表單與照片上傳邏輯
│   │       └── recipient.js   # 借用與文件上傳邏輯
│   │
│   └── templates/             # Jinja2 網頁模板 (迎合高齡照顧者之大字體、高對比 UI)
│       ├── base.html          # 基礎骨架模板
│       ├── donor_form.html    # 輔具拍照、填寫小卡網頁
│       ├── recipient_view.html# 輔具情境篩選、資格上傳網頁
│       └── success.html       # 申請完成與祝福小卡展示頁
│
└── tests/                     # 單元測試與整合測試
    ├── __init__.py
    ├── conftest.py            # Test Database 與 Async Client 配置
    ├── test_donor.py
    ├── test_maintenance.py
    └── test_recipient.py