# Tests for the Hawaii Trivia Quiz web app. Run with: python -m unittest test_app.py
# AI use: Claude generated the first draft of these tests; I checked each one.

import json
import tempfile
import unittest
from pathlib import Path

import app as quiz_app


class QuizAppTests(unittest.TestCase):

    def setUp(self):
        # Use a temporary scores file so tests don't change the real history
        self.tmp = tempfile.TemporaryDirectory()
        quiz_app.SCORE_FILE = Path(self.tmp.name) / "scores.json"
        quiz_app.QUESTION_FILE = quiz_app.BASE_DIR / "questions.json"
        self.client = quiz_app.app.test_client()
        self.answers = {q["id"]: q["answer"] for q in quiz_app.load_questions()}

    def tearDown(self):
        self.tmp.cleanup()

    def login(self, name="Aleena"):
        return self.client.post("/", data={"name": name}, follow_redirects=True)

    # --- pages / sessions ---
    def test_first_visit_asks_for_name(self):
        self.assertIn(b"What's your name?", self.client.get("/").data)

    def test_invalid_name_shows_error(self):
        for bad in ["", "   ", "abc123", "x" * 21]:
            page = self.client.post("/", data={"name": bad}).data
            self.assertIn(b"Please enter a name", page)

    def test_return_visit_welcomes_back(self):
        self.login()
        self.assertIn(b"Welcome back, <strong>Aleena</strong>", self.client.get("/").data)

    def test_quiz_page_requires_name(self):
        self.assertEqual(self.client.get("/quiz?difficulty=easy").status_code, 302)

    # --- questions API ---
    def test_questions_match_difficulty_and_hide_answers(self):
        self.login()
        data = self.client.get("/api/questions?difficulty=hard").get_json()
        self.assertEqual(len(data), 5)
        for q in data:
            self.assertNotIn("answer", q)
            self.assertIn(self.answers[q["id"]], q["options"])
            self.assertGreaterEqual(q["id"], 11)       # ids 11-15 are hard

    def test_invalid_difficulty_returns_400(self):
        self.login()
        self.assertEqual(self.client.get("/api/questions?difficulty=super").status_code, 400)

    def test_missing_question_file_gives_friendly_error(self):
        self.login()
        quiz_app.QUESTION_FILE = Path(self.tmp.name) / "missing.json"
        response = self.client.get("/api/questions?difficulty=easy")
        self.assertEqual(response.status_code, 500)
        self.assertIn("could not be loaded", response.get_json()["error"])

    # --- answers and scoring ---
    def test_answer_feedback(self):
        self.login()
        q = self.client.get("/api/questions?difficulty=easy").get_json()[0]
        result = self.client.post("/api/answer", json={"id": q["id"], "choice": self.answers[q["id"]]}).get_json()
        self.assertTrue(result["correct"])
        self.assertEqual(result["correct_count"], 1)

    def test_cannot_answer_twice(self):
        self.login()
        q = self.client.get("/api/questions?difficulty=easy").get_json()[0]
        self.client.post("/api/answer", json={"id": q["id"], "choice": "x"})
        self.assertEqual(self.client.post("/api/answer", json={"id": q["id"], "choice": "x"}).status_code, 400)

    def test_full_quiz_saves_score_with_level_points(self):
        self.login()
        questions = self.client.get("/api/questions?difficulty=hard").get_json()
        for i, q in enumerate(questions):
            choice = self.answers[q["id"]] if i < 3 else "wrong"   # 3 right, 2 wrong
            self.client.post("/api/answer", json={"id": q["id"], "choice": choice})
        result = self.client.post("/api/scores", json={})
        self.assertEqual(result.status_code, 201)
        r = result.get_json()
        self.assertEqual((r["correct"], r["incorrect"], r["points"]), (3, 2, 9))  # 3 pts each
        self.assertEqual(len(r["missed"]), 2)

        # History is saved to the file and shown on the home page
        self.assertEqual(len(json.loads(quiz_app.SCORE_FILE.read_text())["Aleena"]), 1)
        self.assertEqual(len(self.client.get("/api/scores").get_json()), 1)
        self.assertIn(b"9/15", self.client.get("/").data)


if __name__ == "__main__":
    unittest.main()
