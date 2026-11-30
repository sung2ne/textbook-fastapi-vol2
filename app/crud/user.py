from datetime import datetime

from sqlmodel import Session, select
from app.models import User, UserCreate, Address, AddressCreate

def get_user_by_email(session: Session, email: str) -> User | None:
    """이메일로 회원 조회"""
    statement = select(User).where(User.email == email)
    return session.exec(statement).first()

def get_user(session: Session, user_id: int) -> User | None:
    """ID로 회원 조회"""
    return session.get(User, user_id)

def create_user(session: Session, user_create: UserCreate, hashed_password: str) -> User:
    """회원 생성"""
    user = User(
        email=user_create.email,
        name=user_create.name,
        phone=user_create.phone,
        hashed_password=hashed_password
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def update_last_login(session: Session, user: User) -> None:
    """마지막 로그인 시간 업데이트"""
    user.last_login_at = datetime.now()
    session.add(user)
    session.commit()

def get_user_addresses(session: Session, user_id: int) -> list[Address]:
    """회원 배송지 목록"""
    statement = select(Address).where(Address.user_id == user_id)
    return session.exec(statement).all()

def create_address(session: Session, user_id: int, address_create: AddressCreate) -> Address:
    """배송지 생성"""
    # 기본 배송지 설정 시 기존 기본 배송지 해제
    if address_create.is_default:
        statement = select(Address).where(
            Address.user_id == user_id,
            Address.is_default == True
        )
        for addr in session.exec(statement).all():
            addr.is_default = False
            session.add(addr)

    address = Address(user_id=user_id, **address_create.model_dump())
    session.add(address)
    session.commit()
    session.refresh(address)
    return address
