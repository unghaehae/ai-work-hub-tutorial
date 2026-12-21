# Day 3 — Flask를 이용한 웹 인터페이스 만들기

이 예제는 AI 업무 허브의 최초 개발 버전의 구조를 바탕으로 Day 3 학습 범위에 맞게 재구성한 것입니다. 독립적인 실행을 위해 PostgreSQL, SQLAlchemy, n8n 연동은 추가하지 않았습니다.

## 이번 단계에서 할 수 있는 것

- Flask 웹 화면 접속 및 Tabler 기반 업무 노트 화면 표시
- 예제 업무 목록 조회, 기존 업무 선택, 업무 이력 열기
- 완료 상태를 선택하면 완료일을 자동으로 입력
- 입력 확인을 통해 Flask에 폼을 전달하고 유효성 확인
- 실제 저장이나 수정은 하지 않음 (다음 회차에서 구현)

모든 업무는 공개용 가상 데이터입니다. 운영 시스템과 DB를 연결하지 않습니다.

## Mac에서 실행

```bash
cd day03-flask/flask
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

브라우저에서 http://127.0.0.1:5000 에 접속합니다.

## Docker로 실행 (Mac 또는 NAS)

Docker 및 Compose가 설치되어 있어야 합니다.

```bash
cd day03-flask
docker compose up -d --build
docker compose ps
```

기본 접속 주소: http://127.0.0.1:50010

NAS에서 LAN의 다른 기기로 접속하려면 NAS의 실제 내부 IP를 확인해 포트를 해당 내부 주소에만 바인딩하고 방화벽을 설정하세요. 이 예제에는 로그인 기능이 없으므로 인터넷에 공개하지 마세요. 기존 AIHub가 50010 포트를 사용한다면 다른 포트를 지정합니다.

```bash
FLASK_PORT=50011 docker compose up -d --build
```

종료: `docker compose down`

## 주요 파일

| 파일 | 역할 |
|---|---|
| flask/app.py | Flask 실행 진입점 |
| flask/app/__init__.py | 애플리케이션 생성 및 초기화 |
| flask/app/routes.py | URL 연결, 가상 업무 조회, 폼 검증 |
| flask/app/templates/base.html | 공통 HTML 및 Tabler CSS 로드 |
| flask/app/templates/index.html | 업무 입력 및 목록 화면 |
| flask/app/static/app.js | 업무 선택, 이력 표시, 완료일 자동 입력 |
| flask/app/static/app.css | 화면 구성 및 CDN 미연결 시 기본 스타일 |
| flask/Dockerfile | Python 3.13 이미지에 Flask 설치 |
| docker-compose.yml | 컨테이너 및 접속 포트 설정 |

Tabler CSS 1.0.0은 공식 배포본을 로컬 파일로 포함했습니다(`flask/app/static/vendor/tabler/`, MIT 라이선스 동봉). 화면 표시에는 외부 CDN 접속이 필요하지 않습니다.

## 테스트

```bash
cd day03-flask/flask
python -m unittest discover -s tests -v
```

## 검증 범위

- Python 3.12 환경에서 Flask 자동 테스트 6개 통과 및 실제 Chromium 브라우저 테스트 통과 (화면, 업무 선택, 이력 표시, 완료일 자동 입력, 입력 확인, 모바일 폭).
- 실제 시놀로지 NAS 배포 및 Docker 컨테이너 실행: 미검증.
- PostgreSQL, n8n, AI 연동: Day 3 범위 제외.

이 예제는 개발 및 학습 목적입니다. Flask 기본 개발 서버는 인터넷 서비스 운영용으로 사용하지 않습니다.

Tabler 배포본 출처: https://cdn.jsdelivr.net/npm/@tabler/core@1.0.0/dist/css/tabler.min.css (별도 MIT 라이선스는 함께 보관).
