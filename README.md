# DataMan Flask Prototype

This Flask app carries the M4 investigation's selected slice, ST-04 task entry,
into a browser request/response path and adds the DataMan Number Guesser
feedback slice from US-01. It keeps each behavior small: enter a task and list
it in the current browser session, or start a number game and receive
too-high/too-low feedback while keeping the secret server-side.

## Run

```sh
python3 -m pip install -r requirements.txt
python3 app.py
```

Open the forwarded port 5000 in Codespaces. The task-entry page remains at `/`;
follow **Play Number Guesser** to start a guessing game. Task titles are
trimmed, while blank or whitespace-only titles and titles longer than 200
characters are rejected. Set `SECRET_KEY` in the environment before starting
a shared or deployed instance to keep Flask sessions stable across restarts.

Run the focused checks with:

```sh
python3 -m unittest discover -s tests
```

## Layer Boundaries

- `app.py` owns Flask routes and translates request results into redirects and
  user-visible messages.
- `dataman/logic.py` owns the nonblank-title rule and number-guessing feedback
  rules; it does not depend on Flask or the concrete store.
- `dataman/store.py` owns task IDs and in-memory state. Flask assigns one
  instance of this store to each browser session, so users do not share a
  task list while the rule stays unchanged. Its separate
  `InMemoryNumberGuessStore` holds each session's game state.
- `templates/index.html` provides the labeled task form and task list;
  `templates/number_guesser.html` presents the game state and feedback.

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

## Number Guesser Traceability

The added feature implements `US-01 — Immediate Answer Feedback` in
[`docs/product-backlog.md`](docs/product-backlog.md), addressing `FR-01`,
`FR-04`, and `NFR-02` in [`doc/requirements.md`](doc/requirements.md). The
acceptance behavior tested is that an incorrect guess produces clear too-high
or too-low feedback and a narrower hint without printing the secret number;
the learner can submit another guess in the same game and sees a correct result
and attempt count when the answer is found. The 9–100 game range follows the
Number Guesser evidence recorded in [`case-file-template.md`](case-file-template.md).

Flask coordinates game start and guess routes, `dataman/logic.py` validates
guesses and computes feedback, and `dataman/store.py` retains the secret,
current bounds, and attempt count in server-side memory scoped to the browser
session. The existing task-entry rules and route remain unchanged. The manual
does not define invalid-input behavior or the exact hint-boundary policy; the
implementation rejects guesses outside the displayed bounds without counting
them, and avoids displaying a singleton range. See the
[`M5 Number Guesser decision`](docs/decisions/m5-number-guesser-decision.md)
for test evidence and the remaining questions.

## Scope and Open Question

Task and game state is in memory and scoped to a browser session; it is lost
when the process stops. Accounts, durable persistence, task editing, and task
completion are not implemented. The M4 record selects ST-04, but the M4 brief
does not define its acceptance criteria and the DataMan backlog concerns
math-answer feedback, not task entry. Confirm that this task-entry slice
belongs to DataMan before expanding it. The labeled native forms provide basic
keyboard-operable paths; this prototype does not establish broader
accessibility conformance.

See [`docs/decisions/m5-implementation-finding.md`](docs/decisions/m5-implementation-finding.md)
for what the Flask implementation confirmed and exposed.
