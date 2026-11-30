import re

def normalize_phone(phone: str) -> str | None:
    """연락처 정규화"""
    if not phone:
        return None

    # 숫자만 추출
    digits = re.sub(r"\D", "", phone)

    # 10-11자리 확인
    if len(digits) == 10:
        return f"{digits[:3]}-{digits[3:6]}-{digits[6:]}"
    elif len(digits) == 11:
        return f"{digits[:3]}-{digits[3:7]}-{digits[7:]}"

    return phone  # 형식이 맞지 않으면 원본 반환
