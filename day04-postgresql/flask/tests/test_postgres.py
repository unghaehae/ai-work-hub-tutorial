"""선택 실행: 오직 분리된 Day 4 테스트용 PostgreSQL에서 사용합니다."""
import os
import unittest

from sqlalchemy import inspect, text

from app import create_app, db
from app.models import Work
from app.seed import seed_demo_data
from test_app import counts


@unittest.skipUnless(os.getenv("DAY04_TEST_POSTGRES") == "1", "선택 PostgreSQL 연동 테스트")
class PostgreSQLTests(unittest.TestCase):
    def test_postgres_demo_database(self):
        app = create_app({"TESTING": True})
        client = app.test_client()
        with app.app_context():
            self.assertEqual(db.engine.dialect.name, "postgresql")
            version = db.session.execute(text("SHOW server_version")).scalar_one()
            print("PostgreSQL version:", version)
            self.assertEqual(
                set(inspect(db.engine).get_table_names()),
                {"work_types", "works", "work_histories"},
            )
            self.assertEqual(counts(), (4, 3, 6))
            work = db.session.scalar(
                db.select(Work).where(Work.title == "프로젝트 A 기술 검토")
            )
            work_id = work.id
            type_id = work.work_type_id
            self.assertEqual(len(work.histories), 2)
            self.assertFalse(seed_demo_data())
        self.assertEqual(client.get("/health").json["database"], "connected")
        self.assertIn("프로젝트 A 기술 검토", client.get("/").get_data(as_text=True))
        self.assertIn("검토 항목별 추가 자료 확인.", client.get(f"/edit/{work_id}").get_data(as_text=True))
        preview = client.post("/", data={
            "work_id": str(work_id), "work_type_id": str(type_id),
            "title": "저장되지 않아야 하는 미리보기", "status": "진행중",
        })
        self.assertEqual(preview.status_code, 200)
        app = create_app({"TESTING": True})
        with app.app_context():
            self.assertEqual(counts(), (4, 3, 6))
            self.assertEqual(db.session.get(Work, work_id).title, "프로젝트 A 기술 검토")
            self.assertIsNone(db.session.scalar(db.select(Work).where(Work.title == "저장되지 않아야 하는 미리보기")))
