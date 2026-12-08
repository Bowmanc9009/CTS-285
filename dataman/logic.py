"""Interface-independent task-entry rules."""

from dataclasses import dataclass
from typing import Protocol


MAX_TASK_TITLE_LENGTH = 200


@dataclass(frozen=True)
class Task:
    id: int
    title: str


class TaskStore(Protocol):
    def add_task(self, title: str) -> Task: ...

    def list_tasks(self) -> list[Task]: ...


def add_task(store: TaskStore, title: str) -> Task:
    normalized_title = title.strip()
    if not normalized_title:
        raise ValueError("Task title cannot be blank.")
    if len(normalized_title) > MAX_TASK_TITLE_LENGTH:
        raise ValueError(
            f"Task title cannot be more than {MAX_TASK_TITLE_LENGTH} characters."
        )
    return store.add_task(normalized_title)