"""Interface-independent task-entry rules."""

from dataclasses import dataclass
from typing import Protocol


MAX_TASK_TITLE_LENGTH = 200
MIN_GUESS = 9
MAX_GUESS = 100


@dataclass(frozen=True)
class Task:
    id: int
    title: str


class TaskStore(Protocol):
    def add_task(self, title: str) -> Task: ...

    def list_tasks(self) -> list[Task]: ...


@dataclass(frozen=True)
class GuessGame:
    secret_number: int
    lower_bound: int = MIN_GUESS
    upper_bound: int = MAX_GUESS
    guesses: int = 0
    complete: bool = False


@dataclass(frozen=True)
class GuessResult:
    game: GuessGame
    feedback: str
    correct: bool


class NumberGuessStore(Protocol):
    def get_game(self) -> GuessGame | None: ...

    def set_game(self, game: GuessGame) -> None: ...


def add_task(store: TaskStore, title: str) -> Task:
    normalized_title = title.strip()
    if not normalized_title:
        raise ValueError("Task title cannot be blank.")
    if len(normalized_title) > MAX_TASK_TITLE_LENGTH:
        raise ValueError(
            f"Task title cannot be more than {MAX_TASK_TITLE_LENGTH} characters."
        )
    return store.add_task(normalized_title)


def start_number_guess(secret_number: int) -> GuessGame:
    if not MIN_GUESS <= secret_number <= MAX_GUESS:
        raise ValueError(f"The secret number must be between {MIN_GUESS} and {MAX_GUESS}.")
    return GuessGame(secret_number=secret_number)


def submit_number_guess(game: GuessGame, guess_text: str) -> GuessResult:
    if game.complete:
        raise ValueError("This game is complete. Start a new game.")

    try:
        guess = int(guess_text.strip())
    except ValueError as error:
        raise ValueError("Enter a whole number.") from error

    if not game.lower_bound <= guess <= game.upper_bound:
        raise ValueError(
            f"Enter a guess between {game.lower_bound} and {game.upper_bound}."
        )

    guesses = game.guesses + 1
    if guess == game.secret_number:
        updated_game = GuessGame(
            secret_number=game.secret_number,
            lower_bound=game.lower_bound,
            upper_bound=game.upper_bound,
            guesses=guesses,
            complete=True,
        )
        attempt_word = "guess" if guesses == 1 else "guesses"
        return GuessResult(
            game=updated_game,
            feedback=f"Correct! You solved it in {guesses} {attempt_word}.",
            correct=True,
        )

    if guess < game.secret_number:
        updated_game = GuessGame(
            secret_number=game.secret_number,
            lower_bound=guess + 1,
            upper_bound=game.upper_bound,
            guesses=guesses,
        )
        if updated_game.lower_bound == updated_game.upper_bound:
            feedback = "Too low. Try a higher number."
        else:
            feedback = (
                f"Too low. The secret number is between "
                f"{updated_game.lower_bound} and {updated_game.upper_bound}."
            )
    else:
        updated_game = GuessGame(
            secret_number=game.secret_number,
            lower_bound=game.lower_bound,
            upper_bound=guess - 1,
            guesses=guesses,
        )
        if updated_game.lower_bound == updated_game.upper_bound:
            feedback = "Too high. Try a lower number."
        else:
            feedback = (
                f"Too high. The secret number is between "
                f"{updated_game.lower_bound} and {updated_game.upper_bound}."
            )

    return GuessResult(game=updated_game, feedback=feedback, correct=False)