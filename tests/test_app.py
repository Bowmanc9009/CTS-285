import unittest

from app import create_app
from dataman.logic import MAX_TASK_TITLE_LENGTH


class FlaskTaskEntryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_submit_task_confirms_and_lists_it(self) -> None:
        response = self.client.post(
            "/tasks",
            data={"title": "  Practice fractions  "},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Added task 1: Practice fractions", response.data)
        self.assertIn(b"1. Practice fractions", response.data)

    def test_blank_task_is_rejected_without_changing_state(self) -> None:
        response = self.client.post(
            "/tasks",
            data={"title": "   "},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Task title cannot be blank.", response.data)
        self.assertIn(b"No tasks yet.", response.data)

    def test_task_lists_are_isolated_between_browser_sessions(self) -> None:
        first_client = self.app.test_client()
        second_client = self.app.test_client()

        first_client.post(
            "/tasks",
            data={"title": "Private practice"},
            follow_redirects=True,
        )
        second_response = second_client.get("/")

        self.assertIn(b"No tasks yet.", second_response.data)
        self.assertNotIn(b"Private practice", second_response.data)

    def test_missing_title_is_rejected_as_blank(self) -> None:
        response = self.client.post("/tasks", data={}, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Task title cannot be blank.", response.data)
        self.assertIn(b"No tasks yet.", response.data)

    def test_overlong_title_is_rejected_without_changing_state(self) -> None:
        title = "x" * (MAX_TASK_TITLE_LENGTH + 1)

        response = self.client.post(
            "/tasks",
            data={"title": title},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Task title cannot be more than", response.data)
        self.assertIn(b"No tasks yet.", response.data)

    def test_page_includes_accessibility_and_length_metadata(self) -> None:
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'for="title"', response.data)
        self.assertIn(b'maxlength="200"', response.data)
        self.assertIn(b'aria-live="polite"', response.data)


if __name__ == "__main__":
    unittest.main()
