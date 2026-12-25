from datetime import date, datetime, timedelta, timezone

from . import db
from .models import Work, WorkHistory, WorkType

KST = timezone(timedelta(hours=9))


def seed_demo_data():
    """세 테이블이 모두 비어 있을 때만 공개용 가상 데이터를 넣습니다."""
    for model in (WorkType, Work, WorkHistory):
        if db.session.scalar(db.select(model.id).limit(1)) is not None:
            return False

    types = [
        WorkType(name=name, sort_order=index)
        for index, name in enumerate(("해석", "기획", "사무", "기타"), start=1)
    ]
    work_specs = [
        (0, "프로젝트 A 기술 검토", "진행중", date(2026, 1, 5), date(2026, 1, 12), None, [
            (5, "진행", "자료 검토 및 검토 항목 정리."),
            (6, "진행", "검토 항목별 추가 자료 확인."),
        ]),
        (1, "업무 자동화 개선안", "진행중", date(2026, 1, 6), date(2026, 1, 15), None, [
            (6, "진행", "반복 작업을 정리하고 개선 방향 검토."),
            (7, "진행", "자동화 대상 업무 우선순위 정리."),
        ]),
        (2, "업무 양식 정리", "완료", date(2026, 1, 2), date(2026, 1, 4), date(2026, 1, 4), [
            (2, "진행", "예제 양식 검토 시작."),
            (4, "완료", "예제 양식 정리 완료."),
        ]),
    ]
    db.session.add_all(types)
    for type_index, title, status, start, target, completed, history_specs in work_specs:
        work = Work(
            title=title, work_type=types[type_index], status=status,
            start_date=start, target_date=target, completed_date=completed,
        )
        for day, kind, content in history_specs:
            work.histories.append(WorkHistory(
                occurred_at=datetime(2026, 1, day, 10, 0, tzinfo=KST).astimezone(timezone.utc),
                history_type=kind, content=content,
            ))
        db.session.add(work)
    db.session.commit()
    return True
