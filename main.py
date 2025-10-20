# main.py
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from eeg_analyzer import EEGAnalyzer   # ← ✅ app. 제거
import os
from fastapi.openapi.docs import get_swagger_ui_html, get_swagger_ui_oauth2_redirect_html
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Request


app = FastAPI(title="EEG Analysis Service")

# static / templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="static")

ANALYZER: EEGAnalyzer | None = None
# 기본 docs를 끄고 직접 등록
app = FastAPI(
    title="EEG Analysis Service",
    docs_url=None,          # 기본 /docs 비활성
    redoc_url=None,         # 기본 /redoc 비활성
    openapi_url="/openapi.json",  # 스키마 경로 고정
)

@app.get("/docs", include_in_schema=False)
async def custom_docs():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="EEG Analysis API Docs",
    )

@app.get("/oauth2-redirect", include_in_schema=False)
async def swagger_redirect():
    return get_swagger_ui_oauth2_redirect_html()
@app.on_event("startup")
async def startup_event():
    global ANALYZER
    try:
        # ↓↓↓ 추가/수정: 환경변수 EEG_DUMMY=1 이면 더미 모드
        use_dummy = os.getenv("EEG_DUMMY", "0") == "1"
        ANALYZER = EEGAnalyzer(dummy=use_dummy)
        print(f">> EEGAnalyzer initialized (dummy={use_dummy})")
    except Exception as e:
        print(f"[Startup] Model load error: {e}")

def get_analyzer() -> EEGAnalyzer:
    if ANALYZER is None:
        raise HTTPException(status_code=503, detail="EEG Analyzer not initialized.")
    return ANALYZER

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/analyze/")
async def analyze_eeg(
    file: UploadFile = File(...),
    analyzer: EEGAnalyzer = Depends(get_analyzer)
):
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Only .xlsx/.xls accepted.")
    file_bytes = await file.read()
    try:
        result = analyzer.analyze_eeg_data(file_bytes)
        return JSONResponse(content={
            "filename": file.filename,
            "positive_percent": result["positive_percent"],
            "active_percent": result["active_percent"],
            "message": result["result_text"]
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {e}")
