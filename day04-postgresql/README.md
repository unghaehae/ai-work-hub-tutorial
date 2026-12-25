# Day 4 — PostgreSQL 구축 및 Flask 연동

[AI 업무 허브 구축 시리즈](https://ungs-blog.com) 공개용 예제입니다. Day 3의 Flask·Tabler 웹 인터페이스를 유지하면서 PostgreSQL에 연결합니다. 업무 목록과 기존 이력은 실제 PostgreSQL에서 조회하지만, 사용자 입력은 유효성만 검증하고 저장하지 않습니다. 등록·수정·삭제는 Day 5의 범위입니다.

## 1. 데이터베이스 구조

| 테이블 | 주요 컬럼 | 역할 |
| --- | --- | --- |
| work_types | id, name, sort_order, enabled | 업무 유형 |
| works | id, title, work_type_id, start_date, target_date, completed_date, status, created_at, updated_at | 업무 기본 정보 |
| work_histories | id, work_id, occurred_at, history_type, content, created_at, updated_at | 개별 업무의 진행 이력 |

- work_types (1) → works (N)
- works (1) → work_histories (N)
- 최초 실행 시 세 테이블이 모두 비어 있다면 가상 업무 유형 4개, 업무 3개 및 진행 이력 6개를 생성합니다. 기존 데이터가 존재하면 자동으로 초기화하지 않습니다.
- 데이터베이스 모델은 Flask-SQLAlchemy가 관리합니다. 이 예제는 최초 테이블 생성에 `db.create_all()`을 사용하며, 기존 테이블 구조 변경을 자동으로 처리하는 마이그레이션은 포함하지 않습니다.
- 업무 이력의 시간은 UTC 기준으로 저장하고, 화면에는 한국 표준시(KST)로 표시합니다.

## 2. 실행 환경

| 항목 | 설정 |
| --- | --- |
| Python | 3.13 Slim |
| 웹 프레임워크 | Flask 3.1.2 |
| UI | Tabler 1.0.0 (로컬 CSS 포함) |
| 데이터베이스 | PostgreSQL 16 |
| DB 라이브러리 | Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.45, psycopg2-binary 2.9.11 |
| 웹 접속 | http://localhost:50010 |
| DB 접속 | Docker 내부 네트워크 postgres:5432 (호스트 포트 미공개) |
| 데이터 저장 | 프로젝트 전용 Docker named volume (`postgres_data`) |

## 3. Docker로 실행 (Mac / Windows)

Docker Desktop과 Git이 설치되어 있어야 합니다.

이미 Day 3를 내려받았다면 프로젝트의 최상위 폴더에서:

```bash
git pull
cd day03-flask
docker compose down
cd ../day04-postgresql
```

처음 사용하는 경우:

```bash
git clone https://github.com/unghaehae/ai-work-hub-tutorial.git
cd ai-work-hub-tutorial/day04-postgresql
```

### 환경변수 설정

Mac:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

이미 .env가 있다면 덮어쓰지 마세요. .env 파일에서 `POSTGRES_PASSWORD`를 본인의 테스트용 비밀번호로 바꿉니다. 실제 운영 계정은 사용하지 않습니다. 다른 프로그램이 50010 포트를 사용한다면 `FLASK_PORT=50011`처럼 변경할 수 있습니다. 데이터 볼륨이 최초 초기화된 이후에는 .env의 PostgreSQL 비밀번호만 변경해도 DB 계정 비밀번호는 바뀌지 않습니다.

### 컨테이너 실행 및 확인

```bash
docker compose up -d --build
docker compose ps
```

브라우저에서 [http://localhost:50010](http://localhost:50010)에 접속합니다. 두 컨테이너가 healthy 상태가 될 때까지 잠시 기다려 주세요.

업무 목록에서 기존 업무를 선택하고 '기존 이력 보기'를 누르면 DB에 저장된 이력이 나타납니다. '입력 확인' 버튼은 입력값만 검증하며 신규 업무나 변경사항을 저장하지 않습니다.

DB 연결 상태: [http://localhost:50010/health](http://localhost:50010/health). 정상일 때 `{"database":"connected","status":"ok"}`이 반환됩니다.

### 데이터베이스 직접 확인

기본 계정 및 DB 이름을 유지한 경우 다음 명령어로 테이블과 데이터 건수를 확인할 수 있습니다.

```bash
docker compose exec postgres psql -U aihub_demo -d aihub_demo -c "SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name;"
docker compose exec postgres psql -U aihub_demo -d aihub_demo -c "SELECT (SELECT COUNT(*) FROM work_types) AS types, (SELECT COUNT(*) FROM works) AS works, (SELECT COUNT(*) FROM work_histories) AS histories;"
```

최초 실행 시 예상 결과는 유형 4개, 업무 3개, 이력 6개입니다. 사용자가 DB 이름 또는 계정명을 변경했다면 명령어의 값을 맞춰 주세요.

### 데이터 유지 확인

```bash
docker compose down
docker compose up -d
docker compose ps
```

웹 화면 및 테이블 건수를 다시 확인합니다. `docker compose down`은 데이터 볼륨을 삭제하지 않습니다. 테스트 데이터를 보존하려면 볼륨을 삭제하는 옵션을 추가하지 마세요. Day 4에는 Day 3 및 실제 운영 프로젝트와 별도인 DB 볼륨을 사용합니다.

### NAS에서 실행

Synology Container Manager를 이용해 이 폴더의 Compose 프로젝트를 실행할 수 있도록 구성했습니다. NAS의 LAN에서 접근하려면 .env의 `FLASK_BIND_ADDRESS`를 NAS의 실제 내부 IP로 설정하고 방화벽을 확인합니다(기본 설정 127.0.0.1은 호스트 내부 접속 전용). 이 예제는 로그인 기능이 없는 학습용 프로그램이므로 인터넷에 공개하지 마세요.

## 4. 주요 파일

| 파일 | 역할 |
| --- | --- |
| flask/app.py | Flask 실행 진입점 |
| flask/app/__init__.py | 환경변수 읽기, DB 연결, 테이블 초기화 |
| flask/app/models.py | 업무 유형, 업무, 업무 이력 모델 |
| flask/app/seed.py | 테스트 데이터 초기화 |
| flask/app/routes.py | DB 조회, 폼 검증, 연결 상태 확인 |
| flask/app/templates/index.html | 업무 노트 및 목록 표시 |
| flask/app/static/ | Day 3의 Tabler CSS 및 화면 동작 |
| flask/requirements.txt | Python 라이브러리 |
| flask/Dockerfile | Flask 컨테이너 이미지 |
| flask/tests/ | 기본 및 PostgreSQL 연동 테스트 |
| docker-compose.yml | 두 컨테이너 및 데이터 볼륨 구성 |
| .env.example | 공개용 환경변수 설정 예시 |

Tabler의 CSS와 라이선스는 Day 3와 동일한 공식 배포본(1.0.0, MIT)을 사용합니다.

## 5. 테스트

기본 자동 테스트(테스트용 SQLite를 사용하며 PostgreSQL의 프로젝트 데이터에는 접근하지 않습니다):

```bash
docker compose exec flask python -m unittest discover -s tests -v
```

최초 예제 데이터(4/3/6)가 그대로 있는 **분리된 Day 4 데모 DB**에서만 실제 PostgreSQL 연동 테스트를 추가 실행할 수 있습니다.

```bash
docker compose exec -e DAY04_TEST_POSTGRES=1 flask python -m unittest discover -s tests -v
```

테스트는 화면 조회, 업무 선택·이력 표시, 입력값 검증, 미리보기 비저장, 시드 중복 방지를 확인합니다.

### 사전 검증 범위

- Python 3.12 환경의 기본 자동 테스트 10개 통과.
- 별도의 임시 PostgreSQL 16.2 서버를 이용한 실제 연동 테스트 1개 통과: 테이블 생성, 연결, 데이터 조회, 이력, 사용자 입력 미저장 검증.
- PostgreSQL 서버를 종료 후 다시 시작하여 변경된 테스트 데이터 및 4/3/6건의 데이터 유지 확인.
- Docker Compose 파일 구문 및 설정 점검 완료. 실제 Docker 이미지 빌드·컨테이너 기동·볼륨 재생성 검증은 Docker 런타임이 없는 환경에서 수행하지 못했습니다. Mac/Windows 및 Synology NAS 실행은 위 절차에 따라 사용 환경에서 확인해 주세요.
- n8n, Qdrant, AI 및 로그인 기능은 이번 회차의 개발 범위가 아닙니다.

실제 운영 데이터, 계정 비밀번호, API 키를 포함하지 않은 공개용 교육 예제입니다.
