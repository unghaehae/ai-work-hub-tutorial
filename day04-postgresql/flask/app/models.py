from datetime import datetime, timezone

from . import db


def utc_now():
    return datetime.now(timezone.utc)


class WorkType(db.Model):
    __tablename__ = "work_types"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    enabled = db.Column(db.Boolean, nullable=False, default=True)

    works = db.relationship("Work", back_populates="work_type")


class Work(db.Model):
    __tablename__ = "works"
    __table_args__ = (
        db.CheckConstraint("status IN ('진행중', '완료')", name="check_work_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    work_type_id = db.Column(db.Integer, db.ForeignKey("work_types.id"), nullable=False, index=True)
    start_date = db.Column(db.Date, nullable=False)
    target_date = db.Column(db.Date)
    completed_date = db.Column(db.Date)
    status = db.Column(db.String(20), nullable=False, default="진행중")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    work_type = db.relationship("WorkType", back_populates="works")
    histories = db.relationship(
        "WorkHistory", back_populates="work",
        order_by=lambda: (WorkHistory.occurred_at, WorkHistory.id),
        cascade="all, delete-orphan",
    )


class WorkHistory(db.Model):
    __tablename__ = "work_histories"

    id = db.Column(db.Integer, primary_key=True)
    work_id = db.Column(
        db.Integer, db.ForeignKey("works.id", ondelete="CASCADE"), nullable=False, index=True
    )
    occurred_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, index=True)
    history_type = db.Column(db.String(30), nullable=False, default="진행")
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    work = db.relationship("Work", back_populates="histories")
