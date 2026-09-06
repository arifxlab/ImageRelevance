# Human Review Documentation

## Overview

FlyRank Capstone includes a human review workflow so automated image recommendations can be inspected and explicitly approved or rejected by a reviewer.

Human review is intentionally separated from automated recommendation generation. The system records the automated decision first, then allows a reviewer to make a controlled state transition with an optional reason.

## Review Flow

The review lifecycle is:

    Recommendation generated
            |
            v
          Pending
          /     \
         /       \
        v         v
    Approved    Rejected

Only pending suggestions can transition into an approved or rejected state.

Approved and rejected states are terminal.

## Why Human Review Exists

AI-generated recommendations should not be treated as automatically correct.

Human review provides:

- Oversight of automated recommendations
- Explicit approval or rejection
- A controlled correction mechanism
- Auditability
- A clear boundary between AI output and final human judgment

This is especially important when recommendations may be published or used in downstream content workflows.

## Review Domain Logic

Review state transitions are implemented in the application domain layer.

The allowed transitions are:

    pending -> approved
    pending -> rejected

The following transitions are invalid:

    approved -> approved
    approved -> rejected
    rejected -> approved
    rejected -> rejected

Invalid transitions are rejected rather than silently modifying an already-final decision.

## Review Request

The review API accepts:

- `decision`
- `reason`

The decision must be one of the supported review states:

    approved
    rejected

The optional reason is limited to 2,000 characters.

Example approval request:

    {
        "decision": "approved",
        "reason": "Image matches the article subject and category."
    }

Example rejection request:

    {
        "decision": "rejected",
        "reason": "The image does not accurately represent the article."
    }

## Review API

The review endpoint is:

    POST /suggestions/{suggestion_id}/review

The endpoint returns:

- Suggestion ID
- Updated suggestion status
- Review ID
- Review decision
- Review reason

A successful response uses HTTP 200.

## API Error Behavior

The review API maps domain failures to explicit HTTP responses.

### Suggestion Not Found

If the requested suggestion does not exist:

    HTTP 404 Not Found

### Invalid State Transition

If the suggestion is already approved or rejected:

    HTTP 409 Conflict

### Invalid Request Decision

If the submitted decision is not a valid review state:

    HTTP 422 Unprocessable Entity

### Unexpected Application Failure

Unexpected failures are not converted into false successful reviews. Transaction handling ensures failed operations can be rolled back.

## Review Persistence

Every successful review creates an audit record in the `reviews` table.

A review contains:

- Review ID
- Suggestion ID
- Decision
- Optional reason
- Creation timestamp

The suggestion is updated to the new review status in the same service operation.

This keeps the state change and audit record associated with the same transaction.

## Transaction Safety

The review service performs the following sequence:

1. Load the suggestion.
2. Fail if the suggestion does not exist.
3. Read the current suggestion status.
4. Validate the requested state transition.
5. Update the suggestion status.
6. Create the review audit record.
7. Commit the transaction.

If review creation fails:

1. The database session is rolled back.
2. The exception is propagated.
3. The suggestion status is not left partially updated.

This behavior is covered by a rollback regression test.

## Audit Trail

The review record provides a historical record of human decisions.

The audit trail makes it possible to determine:

- Which suggestion was reviewed
- What decision was made
- Why the reviewer made the decision, when a reason was supplied
- When the review was created

The audit record is intentionally separate from the suggestion's current state.

## Automated Decision vs Human Decision

The system maintains a distinction between automated recommendation logic and human review.

Automated recommendation fields include:

- Similarity score
- Automated decision
- Explanation
- Suggestion status

Human review fields include:

- Review decision
- Review reason
- Review timestamp

This separation prevents a human decision from being confused with the original AI-assisted recommendation.

## Review Service

The review service coordinates:

    API request
        |
        v
    Suggestion lookup
        |
        v
    State transition validation
        |
        v
    Suggestion update
        |
        v
    Review audit record
        |
        v
    Database commit

The service is responsible for transaction coordination while the domain layer owns the valid state-transition rules.

## Review Repository

The review repository provides persistence operations for review records.

Supported operations include:

- Create a review
- Retrieve a review by ID
- List reviews associated with a suggestion

The repository uses SQLAlchemy's asynchronous session.

## Testing

The human review workflow is covered by automated tests.

The review domain tests verify:

- Pending → approved
- Pending → rejected
- Invalid transitions
- Terminal states

The repository tests verify:

- Review creation
- Review retrieval
- Review listing

The service tests verify:

- Successful review
- Missing suggestion handling
- Invalid transition handling
- Audit record creation
- Transaction rollback behavior

The API tests verify:

- Successful approval
- Successful rejection
- 404 behavior
- 409 behavior
- 422 validation behavior
- Review persistence

## Review Safety Principles

The review workflow follows these principles:

1. Human decisions must be explicit.
2. Invalid state transitions must be rejected.
3. Terminal decisions must not be silently changed.
4. Review decisions must create audit records.
5. State changes and audit records must be transactionally consistent.
6. Review reasons should provide useful context when rejecting or approving a recommendation.
7. Automated and human decisions should remain distinguishable.

## Example Workflow

A typical workflow is:

1. The recommendation engine generates a suggestion.
2. The suggestion starts in `pending` review state.
3. A reviewer inspects the candidate image.
4. The reviewer submits `approved` or `rejected`.
5. The domain layer validates the transition.
6. The suggestion status is updated.
7. A review audit record is created.
8. The transaction is committed.
9. The API returns the updated status and review record ID.

If the reviewer attempts to review an already-final suggestion, the API returns a conflict instead of changing the existing decision.

## Verification

Run the focused review service tests:

    python -m pytest tests/test_review_service.py -q

Run the review API tests:

    python -m pytest tests/test_reviews_api.py -q

Run the complete regression suite:

    python -m pytest -q

Run static checks:

    ruff check app tests scripts
    ruff format --check app tests scripts
    python -m mypy app

## Current Status

The human review workflow is implemented, tested, transaction-safe, and integrated with the suggestion lifecycle.

The current implementation supports controlled approval and rejection with persistent audit records and explicit failure behavior.
