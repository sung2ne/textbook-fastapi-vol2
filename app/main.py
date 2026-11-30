from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.templating import templates
from app.routers.admin import categories as admin_categories
from app.routers.admin import products as admin_products

# 경로 설정
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작/종료 시 실행"""
    print(f"🚀 {settings.SITE_NAME} 시작")
    yield
    print(f"👋 {settings.SITE_NAME} 종료")

app = FastAPI(
    title=settings.SITE_NAME,
    description="FastAPI로 만든 쇼핑몰",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 플래시 메시지용 세션
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

# 정적 파일
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
async def home(request: Request):
    """홈 페이지"""
    return templates.TemplateResponse(
        request,
        "index.html",
    )

@app.get("/health")
async def health():
    """헬스 체크"""
    return {"status": "ok"}

# PART 02의 연습용 라우트와 CSRF 함수는 지웠습니다.

app.include_router(admin_categories.router)

app.include_router(admin_products.router)

# 업로드 폴더가 없으면 StaticFiles가 시작할 때 오류를 내므로 먼저 만들어 둡니다
Path(settings.UPLOAD_DIR).mkdir(exist_ok=True)

# 업로드 폴더 서빙
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")
