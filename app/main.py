from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.config import settings
from app.templating import templates
from fastapi import Request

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

@app.get("/hello/{name}")
async def hello(request: Request, name: str):
    return templates.TemplateResponse(
        request,
        "hello.html",
        {
            "name": name,
            "items": ["사과", "바나나", "오렌지"]
        }
    )

@app.get("/products")
async def product_list(request: Request):
    products = [
        {"id": 1, "name": "티셔츠", "price": 29000, "stock": 50},
        {"id": 2, "name": "청바지", "price": 59000, "stock": 30},
        {"id": 3, "name": "모자", "price": 15000, "stock": 0},
    ]
    return templates.TemplateResponse(
        request,
        "products.html",
        {"products": products}
    )
