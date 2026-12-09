"""Flask interface for the ST-04 task-entry prototype."""

import os
import secrets
from collections.abc import Callable

from flask import Flask, flash, redirect, render_template, request, session, url_for

from dataman.logic import (
    MAX_GUESS,
    MAX_TASK_TITLE_LENGTH,
    MIN_GUESS,
    NumberGuessStore,
    TaskStore,
    add_task,
    start_number_guess,
    submit_number_guess,
)
from dataman.store import InMemoryNumberGuessStore, InMemoryTaskStore


def create_app(
    store_factory: Callable[[], TaskStore] | None = None,
    guess_store_factory: Callable[[], NumberGuessStore] | None = None,
    secret_number_factory: Callable[[], int] | None = None,
) -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    make_store = store_factory if store_factory is not None else InMemoryTaskStore
    stores: dict[str, TaskStore] = {}
    app.extensions["task_stores"] = stores
    make_guess_store = (
        guess_store_factory
        if guess_store_factory is not None
        else InMemoryNumberGuessStore
    )
    guess_stores: dict[str, NumberGuessStore] = {}
    app.extensions["number_guess_stores"] = guess_stores
    make_secret_number = secret_number_factory or (
        lambda: MIN_GUESS + secrets.randbelow(MAX_GUESS - MIN_GUESS + 1)
    )

    def get_session_store_id() -> str:
        store_id = session.get("task_store_id")
        if store_id is None:
            store_id = secrets.token_urlsafe(16)
            session["task_store_id"] = store_id
        return store_id

    def get_task_store() -> TaskStore:
        store_id = get_session_store_id()
        if store_id not in stores:
            stores[store_id] = make_store()
        return stores[store_id]

    def get_guess_store() -> NumberGuessStore:
        store_id = get_session_store_id()
        if store_id not in guess_stores:
            guess_stores[store_id] = make_guess_store()
        return guess_stores[store_id]

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            tasks=get_task_store().list_tasks(),
            max_title_length=MAX_TASK_TITLE_LENGTH,
        )

    @app.post("/tasks")
    def create_task():
        try:
            task = add_task(get_task_store(), request.form.get("title", ""))
        except ValueError as error:
            flash(str(error), "error")
        else:
            flash(f"Added task {task.id}: {task.title}", "success")

        return redirect(url_for("index"), code=303)

    @app.get("/number-guesser")
    def number_guesser():
        return render_template(
            "number_guesser.html",
            game=get_guess_store().get_game(),
            min_guess=MIN_GUESS,
            max_guess=MAX_GUESS,
        )

    @app.post("/number-guesser/start")
    def start_number_guesser():
        game = start_number_guess(make_secret_number())
        get_guess_store().set_game(game)
        flash(f"New game started. Guess between {MIN_GUESS} and {MAX_GUESS}.", "success")
        return redirect(url_for("number_guesser"), code=303)

    @app.post("/number-guesser/guess")
    def submit_guess():
        store = get_guess_store()
        game = store.get_game()
        if game is None:
            flash("Start a new game before guessing.", "error")
        else:
            try:
                result = submit_number_guess(game, request.form.get("guess", ""))
            except ValueError as error:
                flash(str(error), "error")
            else:
                store.set_game(result.game)
                flash(result.feedback, "success" if result.correct else "info")

        return redirect(url_for("number_guesser"), code=303)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
