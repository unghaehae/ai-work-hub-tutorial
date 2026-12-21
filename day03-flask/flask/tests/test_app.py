import unittest

from app import create_app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app({"TESTING": True}).test_client()

    def test_health(self):
        self.assertEqual(self.client.get("/health").json, {"status": "ok"})

    def test_home(self):
        html = self.client.get("/").get_data(as_text=True)
        self.assertIn("AI 업무 노트", html)
        self.assertIn("프로젝트 A 기술 검토", html)
        self.assertIn("업무 목록", html)

    def test_edit_preview(self):
        html = self.client.get("/edit/1").get_data(as_text=True)
        self.assertIn('value="프로젝트 A 기술 검토"', html)
        self.assertIn("자료 검토 및 검토 항목 정리.", html)
        self.assertEqual(self.client.get("/edit/999").status_code, 404)

    def test_preview_without_persisting(self):
        response = self.client.post("/", data={
            "title": "새 예제 업무",
            "work_type_id": 1,
            "status": "진행중",
            "start_date": "2026-01-10",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("데이터를 저장하지 않습니다.", response.get_data(as_text=True))
        self.assertNotIn("새 예제 업무", self.client.get("/").get_data(as_text=True))

    def test_invalid_input(self):
        response = self.client.post("/", data={
            "title": "", "work_type_id": 99, "status": "invalid", "start_date": "2026-02-30"
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("업무명을", response.get_data(as_text=True))

    def test_user_text_escaped(self):
        response = self.client.post("/", data={
            "title": '<script>alert("demo")</script>', "work_type_id": 1, "status": "진행중"
        })
        self.assertNotIn('<script>alert("demo")</script>', response.get_data(as_text=True))
        self.assertIn("&lt;script&gt;", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
