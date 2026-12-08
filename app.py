"""Flask interface for the ST-04 task-entry prototype."""

import os
import secrets
from collections.abc import Callable

from flask import Flask, flash, redirect, render_template, request, session, url_for

from dataman.logic import MAX_TASK_TITLE_LENGTH, TaskStore, add_task
from dataman.store import InMemoryTaskStore


def create_app(store_factory: Callable[[], TaskStore] | None = None) -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    make_store = store_factory if store_factory is not None else InMemoryTaskStore
    stores: dict[str, TaskStore] = {}
    app.extensions["task_stores"] = stores

    def get_task_store() -> TaskStore:
        store_id = session.get("task_store_id")
        if store_id is None:
            store_id = secrets.token_urlsafe(16)
            session["task_store_id"] = store_id
        if store_id not in stores:
            stores[store_id] = make_store()
        return stores[store_id]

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

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
