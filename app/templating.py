from pathlib import Path

from fastapi.templating import Jinja2Templates

from app.config import settings

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"

templates = Jinja2Templates(directory=TEMPLATES_DIR)

# 요청과 상관없는 값은 모든 템플릿에서 쓸 수 있게 전역으로 등록
templates.env.globals["site_name"] = settings.SITE_NAME
