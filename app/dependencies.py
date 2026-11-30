from app.templating import templates

def get_templates():
    """라우터가 템플릿을 받는 의존성 (PART 04에서 로그인 정보를 채우는 판으로 바뀝니다)"""
    return templates

# 임시 - PART 04 완성 전
# ⚠️ 경고: 이 함수는 인증 없이 모든 요청을 허용합니다.
# PART 04가 완성되면 반드시 실제 인증 로직으로 교체하세요.
# 절대 이 상태로 프로덕션에 배포하지 마세요.
async def get_current_admin_user():
    return {"username": "admin"}  # 인증 구현 전 임시 반환
