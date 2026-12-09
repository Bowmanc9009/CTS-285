import unittest

from dataman.logic import (
    MAX_TASK_TITLE_LENGTH,
    add_task,
    start_number_guess,
    submit_number_guess,
)
from dataman.store import InMemoryTaskStore


class AddTaskTests(unittest.TestCase):
    def setUp(self) -> None:
        self.store = InMemoryTaskStore()

    def test_add_task_trims_title_and_retains_it(self) -> None:
        task = add_task(self.store, "  Practice fractions  ")

        self.assertEqual(task.title, "Practice fractions")
        self.assertEqual(self.store.list_tasks(), [task])

    def test_blank_title_is_rejected_without_changing_state(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be blank"):
            add_task(self.store, "   ")

        self.assertEqual(self.store.list_tasks(), [])

    def test_overlong_title_is_rejected_without_changing_state(self) -> None:
        title = "x" * (MAX_TASK_TITLE_LENGTH + 1)

        with self.assertRaisesRegex(ValueError, "cannot be more than"):
            add_task(self.store, title)

        self.assertEqual(self.store.list_tasks(), [])

    def test_incorrect_guesses_update_hints_without_revealing_secret(self) -> None:
        game = start_number_guess(42)

        high_result = submit_number_guess(game, "60")
        self.assertIn("Too high", high_result.feedback)
        self.assertIn("9 and 59", high_result.feedback)
        self.assertNotIn("42", high_result.feedback)
        self.assertEqual(high_result.game.guesses, 1)

        low_result = submit_number_guess(high_result.game, "30")
        self.assertIn("Too low", low_result.feedback)
        self.assertIn("31 and 59", low_result.feedback)
        self.assertEqual(low_result.game.guesses, 2)

    def test_single_remaining_value_is_not_shown_in_feedback(self) -> None:
        game = start_number_guess(42)

        after_high = submit_number_guess(game, "43").game
        result = submit_number_guess(after_high, "41")

        self.assertEqual(
            (result.game.lower_bound, result.game.upper_bound),
            (42, 42),
        )
        self.assertIn("Too low", result.feedback)
        self.assertNotIn("42", result.feedback)

    def test_invalid_guess_does_not_change_game_state(self) -> None:
        game = start_number_guess(42)

        with self.assertRaisesRegex(ValueError, "between 9 and 100"):
            submit_number_guess(game, "101")

        self.assertEqual(game.guesses, 0)
        self.assertEqual((game.lower_bound, game.upper_bound), (9, 100))

    def test_correct_guess_completes_game_and_reports_attempt_count(self) -> None:
        game = start_number_guess(42)

        result = submit_number_guess(game, "42")

        self.assertTrue(result.correct)
        self.assertTrue(result.game.complete)
        self.assertEqual(result.game.guesses, 1)
        self.assertIn("solved it in 1 guess", result.feedback)


if __name__ == "__main__":
    unittest.main()