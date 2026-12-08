# DataMan Flask Prototype

This minimal Flask app carries the M4 investigation's selected slice, ST-04 task
entry, into a browser request/response path. It keeps the slice narrow: enter a
task using a labeled form, receive a result, and list tasks held during the
current browser session.

## Run

```sh
python3 -m pip install -r requirements.txt
python3 app.py
```

Open the forwarded port 5000 in Codespaces. Enter a task title and submit the
form; the resulting page confirms the task and includes it in the current-run
list. Blank or whitespace-only titles and titles longer than 200 characters are
rejected. Set `SECRET_KEY` in the environment before starting a shared or
deployed instance to keep Flask sessions stable across restarts.

Run the focused checks with:

```sh
python3 -m unittest discover -s tests
```

## Layer Boundaries

- `app.py` owns Flask routes and translates request results into redirects and
  user-visible messages.
- `dataman/logic.py` owns the reusable nonblank-title rule and task
  representation; it does not depend on Flask or the concrete store.
- `dataman/store.py` owns task IDs and in-memory state. Flask assigns one
  instance of this store to each browser session, so users do not share a
  task list while the rule stays unchanged.
- `templates/index.html` provides the labeled HTML form and task list.

## Acceptance Criterion and Evidence

**Provisional criterion carried forward from M4:** Given a user at the
task-entry page, when they submit a nonblank title, the task is confirmed and
appears in the current-session task list. A blank title is rejected and is not
stored.

`tests/test_app.py` exercises both outcomes through Flask's test client. The
successful request submits a padded title, follows the redirect, and checks
both the confirmation and normalized list entry. The blank request checks the
rejection and unchanged list. A separate test checks that browser sessions do
not share their task lists. The original interface-independent logic checks
remain in `tests/test_logic.py`.

## Scope and Open Question

State is in memory and scoped to a browser session; it is lost when the process
stops. Accounts, durable persistence, task editing, and completion are not
implemented. The M4 record selects ST-04, but the M4 brief does not define its
acceptance criteria and the DataMan backlog concerns math-answer feedback,
not task entry. Confirm that this task-entry slice belongs to DataMan before
expanding it. The labeled native form is a basic keyboard-usable path; this
prototype does not establish broader accessibility conformance.

See [`docs/decisions/m5-implementation-finding.md`](docs/decisions/m5-implementation-finding.md)
for what the Flask implementation confirmed and exposed.
