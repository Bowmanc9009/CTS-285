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

    def test_number_guesser_shows_hints_and_keeps_secret_server_side(self) -> None:
        app = create_app(secret_number_factory=lambda: 42)
        app.config["TESTING"] = True
        client = app.test_client()

        start_response = client.post("/number-guesser/start", follow_redirects=True)
        self.assertEqual(start_response.status_code, 200)
        self.assertIn(b"between 9 and 100", start_response.data)
        self.assertIn(b'for="guess"', start_response.data)
        self.assertIn(b'aria-live="polite"', start_response.data)

        guess_response = client.post(
            "/number-guesser/guess",
            data={"guess": "60"},
            follow_redirects=True,
        )
        self.assertIn(b"Too high", guess_response.data)
        self.assertIn(b"between", guess_response.data)
        self.assertIn(b"min=\"9\"", guess_response.data)
        self.assertIn(b"max=\"59\"", guess_response.data)
        self.assertNotIn(b"42", guess_response.data)

    def test_number_guesser_retry_and_success_share_game_state(self) -> None:
        app = create_app(secret_number_factory=lambda: 42)
        app.config["TESTING"] = True
        client = app.test_client()
        client.post("/number-guesser/start")

        first_response = client.post(
            "/number-guesser/guess",
            data={"guess": "60"},
            follow_redirects=True,
        )
        self.assertIn(b"Too high", first_response.data)
        self.assertIn(b"Guesses: 1", first_response.data)

        second_response = client.post(
            "/number-guesser/guess",
            data={"guess": "42"},
            follow_redirects=True,
        )
        self.assertIn(b"Correct! You solved it in 2 guesses.", second_response.data)
        self.assertIn(b"Game complete", second_response.data)
        self.assertIn(b"Back to task entry", second_response.data)

    def test_number_guesser_does_not_render_single_value_as_a_hint(self) -> None:
        app = create_app(secret_number_factory=lambda: 42)
        app.config["TESTING"] = True
        client = app.test_client()
        client.post("/number-guesser/start")
        client.post(
            "/number-guesser/guess",
            data={"guess": "43"},
            follow_redirects=True,
        )

        response = client.post(
            "/number-guesser/guess",
            data={"guess": "41"},
            follow_redirects=True,
        )

        self.assertIn(b"Too low. Try a higher number.", response.data)
        self.assertIn(b"Use the feedback to choose your next number.", response.data)
        self.assertNotIn(b"min=\"42\"", response.data)
        self.assertNotIn(b"max=\"42\"", response.data)
        self.assertNotIn(b"between 42 and 42", response.data)
        self.assertNotIn(b"42", response.data)

    def test_number_guesser_state_is_isolated_between_browser_sessions(self) -> None:
        app = create_app(secret_number_factory=lambda: 42)
        app.config["TESTING"] = True
        first_client = app.test_client()
        second_client = app.test_client()

        first_client.post("/number-guesser/start", follow_redirects=True)
        first_client.post(
            "/number-guesser/guess",
            data={"guess": "60"},
            follow_redirects=True,
        )

        second_response = second_client.get("/number-guesser")

        self.assertIn(b"Start game", second_response.data)
        self.assertNotIn(b"Guesses: 1", second_response.data)
        self.assertNotIn(b"Too high", second_response.data)


if __name__ == "__main__":
    unittest.main()
