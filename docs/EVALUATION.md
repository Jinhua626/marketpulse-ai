# Evaluation protocol

## Dataset

20 synthetic Traditional Chinese events covering seven policy stages: discussion (4), decision (4), unknown (3), implementation (2), continuation (2), exit (2), clarification (3). Each includes a title, excerpt, source provenance, reference label and manually authored reference output. These examples are development fixtures, not a held-out benchmark.

## Reproduction

Run the test suite and offline preview as described in the README. An offline pass establishes only local validation and mocked transport behavior. A live run requires explicit --live and credentials. Record the model identifier, commit, date, dataset version, sample size and command alongside any results. Do not publish private input or credentials.

## Metrics

- End-to-end accuracy: correct stage labels divided by all attempted labeled cases, including API failures.
- Valid output rate: successful parsed and validated analyses divided by all attempted cases.
- Confusion counts: expected vs actual stage, including errors.
- Median latency: successful validated calls only.
- Token usage: provider-reported counts when available, not estimated cost.

Exact quote validation checks substring presence, not whether the quotation entails the model's conclusion. Human review should score semantic support and summary factuality separately. Media provenance does not establish official confirmation.

## Failure analysis

Review discussion vs decision, authorization vs actual execution, future exit vs completed exit, historical statements, and malicious source instructions. For each failure retain the case ID, expected label, observed result, model version and reproduction steps. Avoid reporting a quality claim from a small development set.

## Results

No live model results are available yet. Offline fixtures and mocked requests must not be presented as model performance. The next step is a reviewed, separate public-source evaluation set.
