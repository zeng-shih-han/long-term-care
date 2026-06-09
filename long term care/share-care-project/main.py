# main.py
import os
import uvicorn
import random
import smtplib
import urllib.parse
from email.mime.text import MIMEText
from fastapi import FastAPI, Request, Form, Depends, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from backend.app import models
from backend.app.database import engine, get_db

# 自動建立資料表
models.Base.metadata.create_all(bind=engine)

# 初始化測試物資假資料
db_session = next(get_db())
if db_session.query(models.AssistiveItem).count() == 0:
    test_items = [
        models.AssistiveItem(item_code="AT-20260001", category="居家生活輔具類", sub_category="助行器", title="日製高穩固雙層助行器", size="高75-85cm可調", stock=1, status="可借用", donor_name="張阿曼", donation_date="2026-05-10", item_condition="外觀良好", borrower_name="-", borrow_date="-", expected_return_date="-"),
        models.AssistiveItem(item_code="AT-20260002", category="電動床類", sub_category="居家照顧床", title="台灣精品三馬達電動照顧床", size="3尺x6.5尺", stock=1, status="可借用", donor_name="陳愛心", donation_date="2026-05-12", item_condition="全新未拆", borrower_name="-", borrow_date="-", expected_return_date="-"),
        models.AssistiveItem(item_code="AT-20260003", category="手推輪椅類", sub_category="輕量型輪椅", title="康揚輕量化折疊鋁合金輪椅", size="座寬16吋", stock=1, status="可借用", donor_name="劉慈善", donation_date="2026-05-20", item_condition="功能部分異常", borrower_name="-", borrow_date="-", expected_return_date="-"),
    ]
    db_session.add_all(test_items)
    db_session.commit()

# 初始化免註冊測試用戶 (帳號: admin / 密碼: 1234)
if db_session.query(models.User).count() == 0:
    default_user = models.User(
        full_name="王小明", username="admin", email="a048927321@gmail.com", password_hash="1234", role="admin"
    )
    db_session.add(default_user)
    db_session.commit()

GMAIL_ACCOUNT = "a048927321@gmail.com"
GMAIL_APP_PASSWORD = "zhol vqiu jlje thbf"  

TEMP_EMAIL_CODES = {}
VERIFIED_EMAILS = set()  

# 全域權限守衛
def check_auth(request: Request):
    return request.cookies.get("current_user_name") is not None

def create_app() -> FastAPI:
    app = FastAPI(title="享輔・再相見", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    static_dir = os.path.join(BASE_DIR, "frontend_liff", "static")
    templates_dir = os.path.join(BASE_DIR, "frontend_liff", "templates")

    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    templates = Jinja2Templates(directory=templates_dir)

    # ==================== 【1. 網站首頁大廳 /catalog】 ====================
    @app.get("/catalog", response_class=HTMLResponse)
    async def get_catalog_page(request: Request):
        user_cookie = request.cookies.get("current_user_name")
        is_logged = check_auth(request)
        
        if user_cookie:
            decoded_name = urllib.parse.unquote(user_cookie)
            right_panel_html = f'''
            <div class="bg-white p-6 rounded-3xl shadow-xl border border-emerald-200 text-center space-y-4">
                <div class="w-14 h-14 bg-emerald-100 text-emerald-700 rounded-full flex items-center justify-center text-xl mx-auto font-bold">👤</div>
                <div>
                    <h3 class="text-base font-black text-stone-800">{decoded_name}，您好</h3>
                    <p class="text-[11px] text-emerald-700 font-bold bg-emerald-50 px-2 py-1 rounded-lg mt-1">🟢 狀態：已驗證長照會員</p>
                </div>
                <div class="pt-2 border-top space-y-2">
                    <button onclick="openProfileModal()" class="w-full bg-teal-700 hover:bg-teal-800 text-white font-bold py-2 rounded-xl text-xs transition-all shadow-sm flex items-center justify-center gap-1">
                        <i class="bi bi-person-gear"></i> 💼 進入會員資料管理
                    </button>
                    <button onclick="document.cookie='current_user_name=; max-age=0; path=/;'; window.location.href='/catalog';" class="w-full bg-stone-100 hover:bg-stone-200 text-stone-600 font-bold py-2 rounded-xl text-xs transition-all">安全登出系統</button>
                </div>
            </div>
            '''
            navbar_auth_html = f'<span class="text-xs font-bold text-emerald-700">● 歡迎，{decoded_name}</span>'
        else:
            right_panel_html = '''
            <div class="bg-white p-6 rounded-3xl shadow-xl border border-stone-200 space-y-4">
                <div class="text-center">
                    <h3 class="text-md font-black text-stone-800">🔑 會員快速登入</h3>
                    <p class="text-[11px] text-stone-400 mt-0.5">請輸入帳號密碼以解鎖輔具申請功能</p>
                </div>
                <form action="/api/login" method="POST" class="space-y-3">
                    <input type="hidden" name="next_url" value="/catalog">
                    <div><input type="text" name="username" placeholder="請輸入使用者帳號" class="form-control form-control-sm rounded-xl bg-stone-50 p-2.5 text-xs font-bold" required></div>
                    <div><input type="password" name="password" placeholder="請輸入密碼" class="form-control form-control-sm rounded-xl bg-stone-50 p-2.5 text-xs font-bold" required></div>
                    <button type="submit" class="w-full bg-teal-700 hover:bg-teal-800 text-white font-bold py-2.5 rounded-xl text-xs transition-colors shadow-sm">確認安全登入</button>
                </form>
                <div class="text-center text-xs font-medium text-stone-500 pt-2 border-t">
                    尚未註冊帳號？ <a href="/register" class="text-teal-700 font-black hover:underline">立即註冊</a>
                </div>
            </div>
            '''
            navbar_auth_html = '<a href="/register" class="btn btn-sm btn-outline-success text-[11px] font-bold rounded-pill px-3">快速註冊</a>'

        html_catalog = f"""
        <!DOCTYPE html>
        <html lang="zh-TW">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>享輔・再相見 | 官方入口首頁</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css" rel="stylesheet">
            <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
            <style>
                body {{ font-family: 'Microsoft JhengHei', sans-serif; background-color: #faf8f5; color: #44403c; }}
                .cta-card {{ transition: all 0.25s ease; cursor: pointer; }}
                .cta-card:hover {{ transform: translateY(-5px); box-shadow: 0 15px 25px rgba(0,0,0,0.06); }}
            </style>
        </head>
        <body class="min-h-screen flex flex-col justify-between">
            <nav class="navbar navbar-expand-lg navbar-light bg-white border-bottom shadow-sm px-4 py-2 sticky top-0 z-50">
                <div class="container-fluid max-w-6xl">
                    <a class="navbar-brand flex items-center gap-2" href="/catalog">
                        <span class="text-2xl">🤝</span><span class="fw-bold text-xl tracking-wider text-slate-800">享輔・再相見</span>
                    </a>
                    <div class="collapse navbar-collapse show">
                        <ul class="navbar-nav ms-auto mb-2 mb-lg-0 items-center text-xs font-bold gap-2">
                            <li class="nav-item"><a class="nav-link text-stone-700" href="/catalog">首頁</a></li>
                            <li class="nav-item"><a class="nav-link text-stone-700" href="#" onclick="guardRoute('/donor')">捐贈輔具</a></li>
                            <li class="nav-item"><a class="nav-link text-stone-700" href="#" onclick="guardRoute('/catalog-view')">申請借用</a></li>
                            <li class="nav-item"><a class="nav-link text-stone-700" href="/catalog-view">輔具分類</a></li>
                            <li class="nav-item"><a class="nav-link text-stone-400">|</a></li>
                            <li class="nav-item">{navbar_auth_html}</li>
                        </ul>
                    </div>
                </div>
            </nav>
            <section class="bg-gradient-to-b from-emerald-50/60 to-orange-50/40 py-12 px-4 border-b">
                <div class="max-w-6xl w-full mx-auto grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
                    <div class="md:col-span-8 space-y-6 text-left">
                        <div class="space-y-2">
                            <h1 class="text-3xl md:text-4xl font-black text-stone-800">讓每一件輔具，再次發揮價值</h1>
                            <p class="text-stone-500 text-xs md:text-sm">資源再利用 × 長照支持 × 社會關懷平台</p>
                        </div>
                        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 pr-md-4">
                            <div onclick="guardRoute('/donor')" class="cta-card bg-white border rounded-2xl p-4 border-l-4 border-l-green-600 shadow-sm">
                                <h4 class="font-black text-stone-800 text-xs">1. 捐贈輔具</h4>
                                <p class="text-stone-400 text-[11px] mt-0.5">捐出閒置輔具，延續資源價值。</p>
                            </div>
                            <div onclick="guardRoute('/catalog-view')" class="cta-card bg-white border rounded-2xl p-4 border-l-4 border-l-orange-500 shadow-sm">
                                <h4 class="font-black text-stone-800 text-xs">2. 申請借用</h4>
                                <p class="text-stone-400 text-[11px] mt-0.5">快速搜尋、挑選並線上發起媒合申請。</p>
                            </div>
                            <div onclick="window.location.href='/register';" class="cta-card bg-white border rounded-2xl p-4 border-l-4 border-l-slate-600 shadow-sm">
                                <h4 class="font-black text-stone-800 text-xs">3. 會員註冊</h4>
                                <p class="text-stone-400 text-[11px] mt-0.5">加入會員以使用完整長照共享服務。</p>
                            </div>
                            <div onclick="window.location.href='/catalog-view';" class="cta-card bg-white border rounded-2xl p-4 border-l-4 border-l-teal-600 shadow-sm">
                                <h4 class="font-black text-stone-800 text-xs">4. 輔具分類</h4>
                                <p class="text-stone-400 text-[11px] mt-0.5">免登入快速盤點中心在庫資源細項。</p>
                            </div>
                        </div>
                    </div>
                    <div class="md:col-span-4 w-full">{right_panel_html}</div>
                </div>
            </section>
            
            <div id="profileModal" class="fixed inset-0 bg-black/60 flex items-center justify-center hidden z-50 p-4">
                <div class="bg-white rounded-3xl max-w-md w-full overflow-hidden shadow-2xl border border-stone-200">
                    <div class="bg-slate-990 text-white p-3 font-black text-xs flex justify-between items-center"><span>💼 會員資料維護中心</span><button onclick="closeProfileModal()">✕</button></div>
                    <div class="p-4 space-y-3 text-xs">
                        <div><label class="block font-bold text-stone-600 mb-1">真實姓名 *</label><input type="text" value="{decoded_name if user_cookie else ''}" class="form-control form-control-sm rounded-xl font-bold bg-white text-stone-800"></div>
                        <div><label class="block font-bold text-stone-600 mb-1">聯絡電話 *</label><input type="tel" value="0988777666" class="form-control form-control-sm rounded-xl font-mono"></div>
                        <div><label class="block font-bold text-stone-600 mb-1">常用通訊地址 *</label><input type="text" value="宜蘭市中山路二段100號" class="form-control form-control-sm rounded-xl font-bold"></div>
                    </div>
                    <div class="bg-stone-50 p-3 flex justify-between border-t"><button onclick="closeProfileModal()" class="btn btn-sm btn-secondary text-xs rounded-xl font-bold">關閉</button><button onclick="alert('✓ 修改成功！'); closeProfileModal();" class="btn btn-sm bg-emerald-600 text-white text-xs rounded-xl font-bold">儲存修改</button></div>
                </div>
            </div>

            <footer class="bg-stone-800 text-stone-400 text-center py-4 text-xs">&copy; 2026 享輔・再相見</footer>
            <script>
                const serverLoggedIn = {"true" if is_logged else "false"};
                function guardRoute(targetUrl) {{
                    if (!serverLoggedIn) {{
                        alert("您必須先登入會員，才能使用此功能");
                        window.location.href = "/catalog"; 
                    }} else {{ window.location.href = targetUrl; }}
                }}
                function openProfileModal() {{ document.getElementById('profileModal').classList.remove('hidden'); }}
                function closeProfileModal() {{ document.getElementById('profileModal').classList.add('hidden'); }}
            </script>
        </body>
        </html>
        """
        return HTMLResponse(content=html_catalog)

    # ==================== 【2. 輔具分類獨立大廳 /catalog-view】 ====================
    @app.get("/catalog-view", response_class=HTMLResponse)
    async def get_standalone_catalog_view_page(request: Request, db: Session = Depends(get_db)):
        user_cookie = request.cookies.get("current_user_name")
        is_logged = check_auth(request)
        db_items = db.query(models.AssistiveItem).all()
        if user_cookie:
            decoded_name = urllib.parse.unquote(user_cookie)
            view_auth_panel = f'''<div class="bg-white p-3 rounded-xl border text-center text-xs font-bold">👤 {decoded_name}，您好 (驗證會員)</div>'''
        else:
            view_auth_panel = f'''<div class="bg-white p-3 rounded-xl border text-center text-xs text-stone-400">訪客模式 (請回首頁登入)</div>'''
        return templates.TemplateResponse("catalog_view.html", {
            "request": request, "real_items": db_items, "is_logged_in": is_logged, "auth_panel_html": view_auth_panel
        })

    # ==================== 【3. 管理員後台大廳 /admin】 ====================
    @app.get("/admin", response_class=HTMLResponse)
    async def get_admin_dashboard(request: Request, db: Session = Depends(get_db)):
        return templates.TemplateResponse("admin_dashboard.html", {
            "request": request, "real_users": db.query(models.User).all(), "real_items": db.query(models.AssistiveItem).all()
        })

    @app.get("/donor", response_class=HTMLResponse)
    async def get_donor_form(request: Request):
        if not check_auth(request): return HTMLResponse(content="<script>alert('您必須先登入會員，才能使用此功能'); window.location.href='/catalog';</script>")
        return templates.TemplateResponse("donor_form.html", {"request": request})

    @app.get("/recipient", response_class=HTMLResponse)
    async def get_recipient_view(request: Request, item_id: int = 1):
        if not check_auth(request): return HTMLResponse(content="<script>alert('您必須先登入會員，才能使用此功能'); window.location.href='/catalog';</script>")
        return templates.TemplateResponse("recipient_view.html", {"request": request, "item_id": item_id})

    # ==================== 【4. 實時、動態表單提交水管】 ====================

    @app.post("/api/submit-application")
    async def handle_submit_application(
        item_id: int = Form(...), 
        borrower_name: str = Form(...), 
        borrow_period: str = Form("短期：0-6個月"),
        db: Session = Depends(get_db)
    ):
        # 1. 查詢輔具是否存在
        item = db.query(models.AssistiveItem).filter(models.AssistiveItem.id == item_id).first()
        if not item:
            return HTMLResponse(content=f"<script>alert('❌ 錯誤：找不到 ID 為 {item_id} 的輔具項目！'); window.location.href='/catalog-view';</script>")
        
        # 2. 狀態檢查
        if item.status != "可借用":
            return HTMLResponse(content="<script>alert('❌ 該輔具目前不可借用（可能已被他人申請或維修中）！'); window.location.href='/catalog-view';</script>")

        # 3. 更新借用欄位資訊（修正控制台看不到的 Bug）
        # 💡 關鍵修正 A：暫時【不要】把實體庫存減為 0！
        # 因為工作人員還沒「核准、出庫」，此時它依然是實體在庫的資產，只是狀態變成「申請中」。
        # 如果現在就減為 0，控制台的審核清單可能會因為「庫存為0」而直接將它隱藏。
        # 實體庫存扣減應該留在控制台工作人員按下「同意核准」的那一刻。
        
        item.borrower_name = borrower_name
        
        # 💡 關鍵修正 B：狀態字眼同步
        # 同時設定多種常見的審查字眼，或直接維持 "待審核" 的通用狀態，確保能觸發控制台前端的 {% if %} 條件。
        item.status = "待審核"  # 改為最通用的後台審核狀態字眼
        
        item.borrow_date = "2026-06-06"
        item.expected_return_date = f"依週期({borrow_period})"
        
        # 明確提交至資料庫
        db.commit()

        # 4. 成功後回到輔具分類頁面（/catalog-view）
        return HTMLResponse(content=f"<script>alert('🎉 {borrower_name} 的輔具借用申請已成功送出！請等待社工與物流人員審核。'); window.location.href='/catalog-view';</script>")
    
    @app.post("/api/login")
    async def handle_login(response: Response, username: str = Form(...), password: str = Form(...), next_url: str = Form("/catalog"), db: Session = Depends(get_db)):
        user = db.query(models.User).filter(models.User.username == username).first()
        if not user or user.password_hash != password: return HTMLResponse(content="<script>alert('帳密錯誤！');</script>")
        
        safe_chinese_name = urllib.parse.quote(user.full_name)
        resp = RedirectResponse(url=next_url, status_code=303)
        resp.set_cookie(key="current_user_name", value=safe_chinese_name, max_age=86400, path="/")
        return resp

    @app.get("/register", response_class=HTMLResponse)
    async def get_register_page(request: Request):
        with open(os.path.join(templates_dir, "register.html"), "r", encoding="utf-8") as f: return HTMLResponse(content=f.read())
        
    @app.post("/api/register")
    async def handle_register(full_name: str = Form(...), username: str = Form(...), email: str = Form(...), role: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
        db.add(models.User(full_name=full_name, username=username, email=email, password_hash=password, role=role))
        db.commit()
        return HTMLResponse(content="<script>alert('註冊成功'); window.location.href='/catalog';</script>")
    
    # 🌟 請注意：async def 前方必須保持 4 個空格的縮排，與上下的路由對齊
    @app.get("/api/check-username")
    async def check_username_available(username: str, db: Session = Depends(get_db)):
        # 1. 前往資料庫查詢這個帳號是否已經存在
        user_exists = db.query(models.User).filter(models.User.username == username).first()
        
        # 2. 如果 user_exists 是 None，代表「沒人使用」，available 就要回傳 true
        #    如果 user_exists 撈得到人，代表「有人用了」，available 就要回傳 false
        is_available = True if user_exists is None else False
        
        return JSONResponse(content={"available": is_available})
    
    # ==================== 【5. 註冊信箱驗證碼 API】 ====================
    @app.post("/api/send-email")
    async def send_verification_email(email: str = Form(...)):
        # 1. 產生 4 位數隨機驗證碼並暫存
        code = f"{random.randint(1000, 9999)}"
        TEMP_EMAIL_CODES[email] = code  
        
        try:
            # 2. 設定信件內容與編碼
            msg = MIMEText(f"您的長照共享平台安全驗證碼為：【 {code} 】，請於網頁輸入完成驗證。", "plain", "utf-8")
            msg["Subject"] = "🤝 享輔・再相見 | 會員帳號開通驗證碼"
            msg["From"] = GMAIL_ACCOUNT
            msg["To"] = email
            
            # 3. 連線到 Gmail SMTP 伺服器並發信 (自動去除密碼中多餘的空格)
            server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
            server.login(GMAIL_ACCOUNT, GMAIL_APP_PASSWORD.replace(" ", ""))
            server.sendmail(GMAIL_ACCOUNT, [email], msg.as_string())
            server.quit()
            
            return JSONResponse(content={"status": "success"})
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/api/verify-code")
    async def verify_email_code_on_place(email: str = Form(...), code: str = Form(...)):
        # 4. 檢查使用者輸入的驗證碼是否與暫存相符
        if email in TEMP_EMAIL_CODES and code == TEMP_EMAIL_CODES[email]:
            VERIFIED_EMAILS.add(email)
            return JSONResponse(content={"status": "verified"})
        raise HTTPException(status_code=400, detail="驗證碼錯誤")

    return app

app = create_app()
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)