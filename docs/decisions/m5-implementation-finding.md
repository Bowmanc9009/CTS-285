# M5 Implementation Finding

## Finding

The task-entry behavior moved into Flask without requiring a change to the M4
business rule: a padded nonblank title is trimmed, assigned an ID, retained,
and shown to the user; a blank title is rejected without changing stored
state. The evidence is the request/response coverage in
`tests/test_app.py` and the reusable rule in `dataman/logic.py`. The Flask
routes in `app.py` connect form input, that rule, a session's store, and the
response. The existing logic tests in `tests/test_logic.py` continue to test
the rule without Flask.

## What Flask Exposed

The first live request-path check exposed a migration defect: a single
application-scoped store caused separate browser clients to see the same task
list, unlike the M4 single-user run. The store is now selected by a random
identifier in Flask's signed session cookie, with an in-memory store per
session. `test_task_lists_are_isolated_between_browser_sessions` verifies the
second client sees an empty list after the first client adds a task. Session
state disappears when the process stops, and unused session stores are not
reclaimed until then; durable persistence and account identity remain outside
this slice.

The HTML form uses a native labeled text input and submit button, preserving a
keyboard-operable entry path. The request test verifies the submitted behavior
and rendered result, not focus order, assistive-technology announcements, or
broader accessibility conformance.

## Traceability Decision

The implementation preserves the M4-selected ST-04 task-entry slice rather
than replacing it with a math-answer feature. However, the M4 investigation
brief says the task-entry methods are undefined, and the DataMan backlog in
`docs/product-backlog.md` centers on math feedback and does not define tasks.
This is an unresolved source/traceability question, not a technical reason to
expand or alter the implementation. Confirm whether ST-04 is intended for
DataMan before carrying the task model forward.

## Verification

`python3 -m unittest discover -s tests` runs the Flask request-path cases and
the original business-logic cases. The success case checks the confirmation
and trimmed list entry after posting a nonblank title. The rejection case
posts whitespace and checks both the user-visible error and an unchanged
empty list. A separate request-path case verifies browser-session isolation.
