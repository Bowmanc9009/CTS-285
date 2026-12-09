# M5 Number Guesser Decision

## Question and Traceability

Can the Flask task-entry slice support a second DataMan behavior without mixing
the interface, game rule, and state responsibilities?

- **Story:** `US-01 — Immediate Answer Feedback` in
  [`docs/product-backlog.md`](../product-backlog.md).
- **Requirements:** `FR-01`, `FR-04`, and `NFR-02` in
  [`doc/requirements.md`](../../doc/requirements.md).
- **Evidence:** `E-03` describes immediate feedback and repeated practice;
  the Number Guesser section of [`case-file-template.md`](../../case-file-template.md)
  records the 9–100 secret range and hints that do not directly give the answer.
- **Acceptance behavior tested:** On an incorrect guess, show clear too-high
  or too-low feedback and a narrowed hint without displaying the secret. Let
  the learner submit another guess in the same game; on a correct guess, show
  success and the attempt count.

The current task-entry logic did not contain a math-answer rule to reuse.
Instead, the extension reuses its established separation: Flask routes
coordinate requests and responses, interface-independent rules live in
`dataman/logic.py`, and state is held behind a store in `dataman/store.py`.

## Implementation and Decision

- **Flask:** Added a Number Guesser page, start and guess routes, and a link
  from task entry. It maps rule validation failures to visible feedback.
- **Business logic:** Added range validation, integer-guess validation,
  too-high/too-low feedback, narrowing bounds, and completion/attempt counting.
  It does not depend on Flask or a concrete store.
- **State/data:** A separate in-memory store holds the secret number, hint
  bounds, attempt count, and completion state for each browser session. The
  secret stays server-side. This is request-to-request state only, not durable
  progress; no unsupported database or identity system was added.
- **Implementation question resolved for this slice:** The manual does not
  specify invalid input or what to display when hints narrow to one possible
  number. Guesses outside the currently displayed bounds are rejected without
  counting. When only one number remains, feedback stays directional and the
  page suppresses that singleton value rather than printing it as a hint.

## Test Result and Evaluation

`python3 -m unittest discover -s tests` passed all 17 tests. Flask request-path
tests verified a deterministic too-high response and updated range, a retry
that succeeds with the correct attempt count, and suppression of the singleton
hint. The existing task-entry and task-logic tests also passed, including
browser-session isolation. The singleton-hint test exposed a coding defect in
the first version; suppressing the value in both feedback and rendered form
metadata fixed it.

The extension kept task entry at `/` and preserved its behavior. Game state is
isolated per browser session while the process runs. The manual still leaves
the precise hint-boundary and malformed-input behavior ambiguous, so those
choices are implementation decisions rather than confirmed product rules.

## Kept, Deferred, and Next Question

- **Kept:** The US-01 feedback slice, the existing task-entry path, and the
  Flask / business-logic / state boundaries.
- **Deferred:** Durable learner progress, accounts, and parent/teacher
  reporting; the backlog marks persistence as dependent on unresolved identity
  and session decisions.
- **Next question:** Should the authoritative Number Guesser behavior allow
  guesses only inside the latest hint interval, and how should invalid or
  boundary guesses be explained to a learner?
