# -*- coding: utf-8 -*-
"""
Created on Wed Jun  3 14:25:30 2026

@author: 天堂鳥
"""

# init_project.py
import os

# 根據 architecture.md 定義的目錄結構
DIRECTORIES = [
    "backend/app",
    "backend/app/core",
    "backend/app/domains",
    "backend/app/domains/donor",
    "backend/app/domains/maintenance",
    "backend/app/domains/recipient",
    "backend/app/migrations",
    "backend/app/migrations/versions",
    "bot",
    "bot/services",
    "frontend_liff",
    "frontend_liff/static/css",
    "frontend_liff/static/js",
    "frontend_liff/templates",
    "tests"
]

def create_project_structure():
    print("🚀 開始建立「享輔・再相見」專案骨架...")
    
    for directory in DIRECTORIES:
        # 建立資料夾
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"📁 建立資料夾: {directory}")
            
        # 在 Python 模組資料夾中建立 __init__.py (排除前端靜態檔案與模板)
        if "static" not in directory and "templates" not in directory:
            init_file = os.path.join(directory, "__init__.py")
            if not os.path.exists(init_file):
                with open(init_file, "w", encoding="utf-8") as f:
                    f.write(f"# Init for {directory}\n")
                print(f"📄 建立檔案: {init_file}")

    print("✅ 專案骨架長好囉！請檢查目錄結構。")

if __name__ == "__main__":
    create_project_structure()