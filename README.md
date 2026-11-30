# 실전 FastAPI 2 - 쇼핑몰 실습 코드

교재 [실전 FastAPI 2](https://text.ibetter.kr/fastapi-vol2)의 실습 코드입니다. FastAPI와 Jinja2 템플릿으로 서버에서 화면을 그리는 쇼핑몰을 장마다 쌓아 가며 만듭니다.

이 저장소의 코드는 2026년 11월 30일에 고친 교재 본문(업데이트 현황의 v1.1.0)의 코드 블록을 장 순서대로 조립해 만들었습니다. 본문과 저장소가 다르면 본문을 기준으로 삼아 주세요.

## 기술 스택

- Python 3.12
- FastAPI 0.129.2, Starlette 0.52.1, Uvicorn 0.41.0
- SQLModel 0.0.37, Alembic 1.18.4, PostgreSQL 17
- Jinja2 3.1.6
- 토스페이먼츠 결제위젯 v1(테스트 키)
- Docker, Docker Compose, Nginx

라이브러리 판은 `requirements.txt`에 모두 고정했습니다. 고정한 판에는 알려진 취약점이 있는 것이 있으니(starlette 등) 운영에 올리기 전에 판을 올려 다시 확인하세요.

## 브랜치 구조

장마다 브랜치가 하나씩 있고, 각 브랜치에는 그 장까지의 코드가 누적되어 있습니다.

- `part01/chapter-01` ~ `part09/chapter-04`: 장별 누적 코드
- `part10/chapter-01` ~ `part10/chapter-03`: 코드가 늘지 않는 마무리 장(`part09/chapter-04`와 같은 코드)
- `main`: 마지막 장까지의 완성본

## 빠른 시작

`main`(완성본) 기준입니다. 앞쪽 브랜치에는 아직 만들지 않은 파일이 있습니다.

```bash
# 1. 가상환경과 의존성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. 환경 변수
cp .env.example .env
python3 -c "import secrets; print(secrets.token_urlsafe(32))"  # 출력값을 .env의 SECRET_KEY에 붙여 넣습니다
# 토스페이먼츠 키(TOSS_CLIENT_KEY, TOSS_SECRET_KEY)는 토스 문서의 테스트 키 쌍을 복사해 넣습니다

# 3. PostgreSQL 실행 (Docker 필요)
docker compose up -d db

# 4. 테이블 만들기
alembic upgrade head

# 5. 개발 서버 실행
uvicorn app.main:app --reload

# 6. 관리자 계정 만들기 (PART 08 이후 브랜치)
python -m app.cli create-admin
```

브라우저에서 `http://localhost:8000`을 엽니다.

## 운영 배포

`.env.prod.example`을 `.env.prod`로 복사해 값을 채운 뒤 `deploy.sh`를 실행합니다. 인증서와 Nginx 설정은 교재 PART 09를 따라 준비합니다.

```bash
cp .env.prod.example .env.prod
./deploy.sh
```
