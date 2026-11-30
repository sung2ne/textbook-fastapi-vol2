from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.config import settings
from app.templating import templates
from fastapi import Request
from fastapi import Form, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ValidationError, field_validator
from starlette.middleware.sessions import SessionMiddleware
import shutil
from fastapi import File, Request, UploadFile
from app.templating import flash
import secrets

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

@app.post("/products")
async def create_product(
    request: Request,
    name: str = Form(...),
    price: int = Form(...)
):
    # 상품 생성 로직
    # ...

    # 목록 페이지로 리다이렉트
    return RedirectResponse(url="/products", status_code=303)

class ProductForm(BaseModel):
    name: str
    price: int
    description: str = ""

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("상품명을 입력하세요")
        if len(v) > 100:
            raise ValueError("상품명은 100자 이내로 입력하세요")
        return v.strip()

    @field_validator("price")
    @classmethod
    def price_positive(cls, v):
        if v <= 0:
            raise ValueError("가격은 0보다 커야 합니다")
        return v

@app.get("/products/new")
async def new_product_form(request: Request):
    return templates.TemplateResponse(
        request,
        "shop/product_form.html",
        {"errors": {}, "form_data": {}}
    )

@app.post("/products/new")
async def create_product(
    request: Request,
    name: str = Form(""),
    price: int = Form(0),
    description: str = Form("")
):
    form_data = {"name": name, "price": price, "description": description}
    errors = {}

    try:
        product = ProductForm(**form_data)
        # DB에 저장
        # ...
        return RedirectResponse(url="/products", status_code=303)

    except ValidationError as e:
        for error in e.errors():
            field = error["loc"][0]
            errors[field] = error["msg"].removeprefix("Value error, ")

    return templates.TemplateResponse(
        request,
        "shop/product_form.html",
        {"errors": errors, "form_data": form_data}
    )

app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.post("/upload")
async def upload_file(
    request: Request,
    image: UploadFile = File(...)
):
    # 파일 저장 (클라이언트가 보낸 이름에서 폴더 경로를 떼고 파일 이름만 씀)
    file_path = UPLOAD_DIR / Path(image.filename or "upload").name
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    flash(request, "파일이 업로드되었습니다.", "success")
    return RedirectResponse(url="/products", status_code=303)

def generate_csrf_token(request: Request) -> str:
    if "_csrf_token" not in request.session:
        request.session["_csrf_token"] = secrets.token_hex(32)
    return request.session["_csrf_token"]

def validate_csrf_token(request: Request, token: str) -> bool:
    return secrets.compare_digest(request.session.get("_csrf_token", ""), token)
