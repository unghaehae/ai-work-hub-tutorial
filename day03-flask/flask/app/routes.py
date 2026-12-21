from datetime import date

from flask import Blueprint, abort, render_template, request


bp = Blueprint("main", __name__)
WORK_TYPES = [
    {"id": 1, "name": "해석"},
    {"id": 2, "name": "기획"},
    {"id": 3, "name": "사무"},
    {"id": 4, "name": "기타"},
]

# 공개 예제 전용 가상 데이터. 실제 업무 기록과 무관하며 수정·저장하지 않습니다.
WORKS = [
    {
        "id": 1,
        "title": "프로젝트 A 기술 검토",
        "work_type_id": 1,
        "status": "진행중",
        "start_date": "2026-01-05",
        "target_date": "2026-01-12",
        "completed_date": "",
        "history_text": "자료 검토 및 검토 항목 정리.",
    },
    {
        "id": 2,
        "title": "업무 자동화 개선안",
        "work_type_id": 2,
        "status": "진행중",
        "start_date": "2026-01-06",
        "target_date": "2026-01-15",
        "completed_date": "",
        "history_text": "반복 작업을 정리하고 개선 방향 검토.",
    },
    {
        "id": 3,
        "title": "업무 양식 정리",
        "work_type_id": 3,
        "status": "완료",
        "start_date": "2026-01-02",
        "target_date": "2026-01-04",
        "completed_date": "2026-01-04",
        "history_text": "예제 양식 정리 완료.",
    },
]


def render_page(work=None, preview=None, errors=None, status_code=200):
    return (
        render_template(
            "index.html",
            works=WORKS,
            work_types=WORK_TYPES,
            active_works=[item for item in WORKS if item["status"] == "진행중"],
            type_names={wt["id"]: wt["name"] for wt in WORK_TYPES},
            work=work or {},
            preview=preview,
            errors=errors or [],
        ),
        status_code,
    )


def valid_date(value):
    if not value:
        return True
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_page()

    work = {
        "title": request.form.get("title", "").strip(),
        "work_type_id": request.form.get("work_type_id", type=int),
        "status": request.form.get("status", ""),
        "start_date": request.form.get("start_date", ""),
        "target_date": request.form.get("target_date", ""),
        "completed_date": request.form.get("completed_date", ""),
        "today_text": request.form.get("today_text", "").strip(),
        "history_text": request.form.get("history_text", "").strip(),
    }
    errors = []
    if not work["title"] or len(work["title"]) > 200:
        errors.append("업무명을 1~200자로 입력해 주세요.")
    if work["work_type_id"] not in {wt["id"] for wt in WORK_TYPES}:
        errors.append("업무종류를 선택해 주세요.")
    if work["status"] not in {"진행중", "완료"}:
        errors.append("업무 상태를 선택해 주세요.")
    for field in ("start_date", "target_date", "completed_date"):
        if not valid_date(work[field]):
            errors.append("날짜는 YYYY-MM-DD 형식으로 입력해 주세요.")
            break
    if max(len(work["today_text"]), len(work["history_text"])) > 5000:
        errors.append("업무 내용은 각각 5,000자 이내로 입력해 주세요.")

    if errors:
        return render_page(work=work, errors=errors, status_code=400)
    # Day 3: 화면 및 요청 전달만 확인합니다. DB 저장은 하지 않습니다.
    return render_page(work=work, preview="입력 확인 완료. Day 3에서는 데이터를 저장하지 않습니다.")


@bp.get("/edit/<int:id>")
def edit(id):
    work = next((item for item in WORKS if item["id"] == id), None)
    if work is None:
        abort(404)
    return render_page(work=work)


@bp.get("/health")
def health():
    return {"status": "ok"}
