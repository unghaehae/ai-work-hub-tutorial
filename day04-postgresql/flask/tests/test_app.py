import tempfile
import unittest
from pathlib import Path

from sqlalchemy import func, inspect

from app import create_app, db
from app.models import Work, WorkHistory, WorkType
from app.seed import seed_demo_data


def counts():
    return tuple(
        db.session.scalar(db.select(func.count()).select_from(model))
        for model in (WorkType, Work, WorkHistory)
    )


class AppTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        })
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    def test_health(self):
        result = self.client.get("/health")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json, {"status": "ok", "database": "connected"})

    def test_tables_and_relationships(self):
        with self.app.app_context():
            self.assertEqual(
                set(inspect(db.engine).get_table_names()),
                {"work_types", "works", "work_histories"},
            )
            self.assertEqual(counts(), (4, 3, 6))
            work = db.session.scalar(db.select(Work).where(Work.title == "프로젝트 A 기술 검토"))
            self.assertEqual(work.work_type.name, "해석")
            self.assertEqual(len(work.histories), 2)
            self.assertEqual(work.histories[0].work.id, work.id)

    def test_home_reads_database(self):
        with self.app.app_context():
            work = db.session.scalar(db.select(Work).where(Work.title == "프로젝트 A 기술 검토"))
            work.title = "DB에서 직접 변경한 예제 제목"
            db.session.commit()
        html = self.client.get("/").get_data(as_text=True)
        self.assertIn("DB에서 직접 변경한 예제 제목", html)
        self.assertIn("업무 목록", html)
        self.assertNotIn("프로젝트 A 기술 검토", html)

    def test_edit_preview(self):
        html = self.client.get("/edit/1").get_data(as_text=True)
        self.assertIn('value="프로젝트 A 기술 검토"', html)
        self.assertIn("자료 검토 및 검토 항목 정리.", html)
        self.assertIn("검토 항목별 추가 자료 확인.", html)
        self.assertIn("2026-01-05 10:00", html)
        self.assertIn("readonly", html)
        self.assertEqual(self.client.get("/edit/999").status_code, 404)

    def test_preview_without_persisting(self):
        response = self.client.post("/", data={
            "work_id": "1",
            "title": "새 예제 업무",
            "work_type_id": 1,
            "status": "진행중",
            "start_date": "2026-01-10",
            "today_text": "테스트 입력",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("데이터를 저장하지 않습니다.", response.get_data(as_text=True))
        self.assertIn("검토 항목별 추가 자료 확인.", response.get_data(as_text=True))
        self.assertNotIn("새 예제 업무", self.client.get("/").get_data(as_text=True))
        with self.app.app_context():
            self.assertEqual(counts(), (4, 3, 6))
            self.assertEqual(db.session.get(Work, 1).title, "프로젝트 A 기술 검토")

    def test_invalid_input(self):
        response = self.client.post("/", data={
            "title": "", "work_type_id": 99,
            "status": "invalid", "start_date": "2026-02-30",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("업무명을", response.get_data(as_text=True))

    def test_invalid_work_selection(self):
        response = self.client.post("/", data={
            "work_id": "abc", "title": "업무", "work_type_id": 1, "status": "진행중",
        })
        self.assertEqual(response.status_code, 400)

    def test_user_text_escaped(self):
        response = self.client.post("/", data={
            "title": '<script>alert("demo")</script>',
            "work_type_id": 1, "status": "진행중",
        })
        html = response.get_data(as_text=True)
        self.assertNotIn('<script>alert("demo")</script>', html)
        self.assertIn("&lt;script&gt;", html)

    def test_repeat_seed_preserves_data(self):
        with self.app.app_context():
            self.assertFalse(seed_demo_data())
            db.session.get(Work, 1).title = "유지해야 하는 업무명"
            db.session.commit()
            self.assertFalse(seed_demo_data())
            self.assertEqual(db.session.get(Work, 1).title, "유지해야 하는 업무명")
            self.assertEqual(counts(), (4, 3, 6))


class PersistentDatabaseTests(unittest.TestCase):
    def test_reopen_database_preserves_data(self):
        with tempfile.TemporaryDirectory() as folder:
            uri = "sqlite:///" + str(Path(folder) / "test.sqlite")
            config = {"TESTING": True, "SQLALCHEMY_DATABASE_URI": uri}
            app = create_app(config)
            with app.app_context():
                db.session.get(Work, 1).title = "재실행 후에도 유지"
                db.session.commit()
                db.session.remove()
                db.engine.dispose()
            app = create_app(config)
            with app.app_context():
                self.assertEqual(db.session.get(Work, 1).title, "재실행 후에도 유지")
                self.assertEqual(counts(), (4, 3, 6))
                db.session.remove()
                db.engine.dispose()


if __name__ == "__main__":
    unittest.main()
