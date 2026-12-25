from datetime import date, timezone

from flask import Blueprint, abort, render_template, request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from . import db
from .models import Work, WorkType
from .seed import KST

bp = Blueprint("main", __name__)


def work_types():
    return db.session.scalars(
        db.select(WorkType).order_by(WorkType.sort_order, WorkType.id)
    ).all()


def date_value(value):
    return value.isoformat() if value else ""


def history_text(work):
    lines = []
    for item in work.histories:
        stamp = item.occurred_at
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        lines.append(f"[{stamp.astimezone(KST):%Y-%m-%d %H:%M}] {item.history_type} · {item.content}")
    return "\n".join(lines)


def work_form(work):
    return {
        "id": work.id,
        "title": work.title,
        "work_type_id": work.work_type_id,
        "status": work.status,
        "start_date": date_value(work.start_date),
        "target_date": date_value(work.target_date),
        "completed_date": date_value(work.completed_date),
        "history_text": history_text(work),
    }


def render_page(work=None, preview=None, errors=None, status_code=200):
    types = work_types()
    works = db.session.scalars(db.select(Work).order_by(Work.id)).all()
    return (
        render_template(
            "index.html",
            works=works,
            work_types=[item for item in types if item.enabled],
            active_works=[item for item in works if item.status == "진행중"],
            type_names={item.id: item.name for item in types},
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
        "history_text": "",
    }
    errors = []
    submitted_id = request.form.get("work_id", "")
    if submitted_id:
        selected_id = request.form.get("work_id", type=int)
        selected = db.session.get(Work, selected_id) if selected_id is not None else None
        if selected is None:
            errors.append("선택한 업무를 찾을 수 없습니다.")
        else:
            work["id"] = selected.id
            work["history_text"] = history_text(selected)
    if not work["title"] or len(work["title"]) > 200:
        errors.append("업무명을 1~200자로 입력해 주세요.")
    if work["work_type_id"] not in {wt.id for wt in work_types() if wt.enabled}:
        errors.append("업무종류를 선택해 주세요.")
    if work["status"] not in {"진행중", "완료"}:
        errors.append("업무 상태를 선택해 주세요.")
    for field in ("start_date", "target_date", "completed_date"):
        if not valid_date(work[field]):
            errors.append("날짜는 YYYY-MM-DD 형식으로 입력해 주세요.")
            break
    if len(work["today_text"]) > 5000:
        errors.append("업무 내용은 5,000자 이내로 입력해 주세요.")

    if errors:
        return render_page(work=work, errors=errors, status_code=400)
    # Day 4: 입력 확인만 제공하며 사용자가 입력한 내용을 DB에 저장하지 않습니다.
    return render_page(work=work, preview="입력 확인 완료. Day 4에서는 데이터를 저장하지 않습니다.")


@bp.get("/edit/<int:id>")
def edit(id):
    work = db.session.get(Work, id)
    if work is None:
        abort(404)
    return render_page(work=work_form(work))


@bp.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        db.session.rollback()
        return {"status": "error", "database": "unavailable"}, 503
    return {"status": "ok", "database": "connected"}
