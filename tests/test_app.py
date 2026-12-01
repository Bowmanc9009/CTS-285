import unittest

from app import create_app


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


if __name__ == "__main__":
    unittest.main()
