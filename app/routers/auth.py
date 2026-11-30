from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlmodel import Session

from app.database import get_session
from app.dependencies import get_templates, get_current_user_optional
from app.models import UserCreate
from app.services.auth import register_user, AuthError
from app.services.utils import normalize_phone
from app.services.validation import form_errors
from app.models import UserLogin
from app.services.auth import authenticate_user, AuthError
from app.services.session import create_session, destroy_session
from app.services.utils import safe_next

router = APIRouter(tags=["auth"])

MESSAGES = {
    "email": "올바른 이메일 형식이 아닙니다",
    "name": "이름은 1자 이상 100자 이하로 입력하세요",
    "phone": "연락처는 20자 이하로 입력하세요",
}

@router.get("/register")
async def register_form(
    request: Request,
    templates = Depends(get_templates),
    user = Depends(get_current_user_optional)
):
    """회원가입 폼"""
    # 이미 로그인된 경우
    if user:
        return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(
        request,
        "auth/register.html",
        {"errors": {}}
    )

@router.post("/register")
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    password_confirm: str = Form(...),
    name: str = Form(...),
    phone: str = Form(""),
    session: Session = Depends(get_session),
    templates = Depends(get_templates)
):
    """회원가입 처리"""
    # 이메일은 공백을 없애고 소문자로 통일 (Kim@x.com과 kim@x.com이 다른 계정이 되지 않게)
    email = email.strip().lower()
    errors = {}

    # 비밀번호 확인
    if password != password_confirm:
        errors["password_confirm"] = "비밀번호가 일치하지 않습니다"

    if not errors:
        # 회원가입
        try:
            user_create = UserCreate(
                email=email,
                password=password,
                name=name.strip(),
                phone=normalize_phone(phone)
            )
            register_user(session, user_create)

            # 성공 시 로그인 페이지로
            return RedirectResponse(
                url="/login?message=registered",
                status_code=303
            )

        except ValidationError as e:
            # 이메일 형식·길이 위반을 폼 오류로 바꿈
            errors = form_errors(e, MESSAGES)
        except AuthError as e:
            errors["general"] = str(e)

    return templates.TemplateResponse(
        request,
        "auth/register.html",
        {
            "errors": errors,
            "email": email,
            "name": name,
            "phone": phone
        }
    )

@router.get("/login")
async def login_form(
    request: Request,
    message: str | None = None,
    next: str | None = None,
    templates = Depends(get_templates),
    user = Depends(get_current_user_optional)
):
    """로그인 폼"""
    if user:
        return RedirectResponse(url="/", status_code=303)

    messages = {
        "registered": "회원가입이 완료되었습니다. 로그인해주세요.",
        "logout": "로그아웃되었습니다."
    }

    return templates.TemplateResponse(
        request,
        "auth/login.html",
        {
            "message": messages.get(message),
            "next": safe_next(next),
            "errors": {}
        }
    )

@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    next: str = Form("/"),
    session: Session = Depends(get_session),
    templates = Depends(get_templates)
):
    """로그인 처리"""
    # 가입할 때와 같은 규칙으로 이메일을 맞춤
    email = email.strip().lower()
    # 이 사이트 안의 경로가 아니면 홈으로 (열린 리다이렉트 방지)
    next = safe_next(next)

    try:
        user_login = UserLogin(email=email, password=password)
        user = authenticate_user(session, user_login)

        # 세션 생성
        response = RedirectResponse(url=next, status_code=303)
        create_session(response, user.id)
        return response

    except AuthError as e:
        return templates.TemplateResponse(
            request,
            "auth/login.html",
            {
                "errors": {"general": str(e)},
                "email": email,
                "next": next
            }
        )

@router.post("/logout")
async def logout(request: Request):
    """로그아웃"""
    response = RedirectResponse(url="/login?message=logout", status_code=303)
    destroy_session(response)
    return response
