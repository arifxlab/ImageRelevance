# Evaluation Documentation

## Overview

FlyRank Capstone uses deterministic evaluation datasets to verify the behavior of the mismatch guard and recommendation ranking system.

The evaluation layer is designed to answer two separate questions:

1. Does the safety guard correctly accept valid candidates and reject invalid ones?
2. Does the recommendation system place a relevant image at the top of the ranking?

These evaluations are intentionally separated because safety validation and ranking quality measure different system properties.

## Evaluation Structure

Evaluation assets are stored under:

    data/evaluation/

Evaluation scripts are stored under:

    scripts/

Evaluation tests are stored under:

    tests/

Current evaluation files include:

    data/evaluation/dataset.json
    data/evaluation/ranking_dataset.json
    scripts/evaluate.py
    scripts/evaluate_ranking.py
    tests/test_evaluation.py

## Mismatch Guard Evaluation

The mismatch guard evaluation uses a labeled dataset containing deterministic candidate cases.

Each case includes information such as:

- Expected subject
- Expected category
- Actual detected subject
- Actual detected category
- Similarity score
- Vision confidence
- Expected acceptance decision

The evaluator runs each case through the same deterministic guard logic used by the recommendation pipeline.

## Mismatch Guard Dataset

The current dataset contains 9 cases.

### Cases

1. `fox-correct`
   - Valid fox/wildlife match
   - Expected result: accepted

2. `wolf-correct`
   - Valid wolf/wildlife match
   - Expected result: accepted

3. `fox-as-wolf`
   - Fox detected when wolf is expected
   - Expected result: rejected

4. `wolf-as-fox`
   - Wolf detected when fox is expected
   - Expected result: rejected

5. `wrong-category`
   - Correct subject but incorrect category
   - Expected result: rejected

6. `low-similarity`
   - Similarity below the configured threshold
   - Expected result: rejected

7. `low-confidence`
   - Vision confidence below the configured threshold
   - Expected result: rejected

8. `boundary-valid`
   - Similarity and confidence exactly at the configured thresholds
   - Expected result: accepted

9. `boundary-invalid-similarity`
   - Similarity just below the configured threshold
   - Expected result: rejected

## Mismatch Guard Metrics

Current deterministic evaluation result:

- Dataset size: 9
- Correct predictions: 9
- Accuracy: 100%
- False positives: 0
- False negatives: 0

The boundary cases are particularly important because they verify the exact behavior of the configured threshold comparisons.

Current thresholds are:

    MIN_SIMILARITY = 0.70
    MIN_CONFIDENCE = 0.70

A value below the threshold is rejected. A value equal to the threshold remains eligible for the subsequent validation checks.

## Ranking Evaluation

Ranking quality is evaluated separately from mismatch safety.

The ranking dataset contains labeled queries where candidate images have an expected relevant result.

The evaluator measures Precision@1:

    Precision@1 = relevant top-ranked result / total evaluated queries

For this project, the metric answers whether the first recommendation returned for each evaluation case is considered relevant.

## Ranking Dataset

The current ranking dataset contains 4 cases:

1. `fox-ranking`
   - Fox is the relevant top-ranked image
   - Expected top-1 result: relevant

2. `wolf-ranking`
   - Wolf is the relevant top-ranked image
   - Expected top-1 result: relevant

3. `vehicle-ranking`
   - Car/vehicle is the relevant top-ranked image
   - Expected top-1 result: relevant

4. `fox-second`
   - Wolf is ranked first while fox is the relevant image
   - Expected top-1 result: not relevant

The fourth case is intentionally negative so the evaluator demonstrates that it can detect an incorrect top-ranked recommendation.

## Ranking Metrics

Current deterministic evaluation result:

- Dataset size: 4
- Correct top-1 results: 3
- Precision@1: 75%

The 75% result is intentional and represents the behavior of the current fixture. It should not be interpreted as a production-scale model benchmark.

## Why the Evaluations Are Separate

Mismatch guard accuracy and ranking Precision@1 measure different concerns.

A system can:

- Retrieve a highly similar image but reject it because the subject is wrong.
- Retrieve the correct subject but rank it below another candidate.
- Produce a good ranking while still requiring deterministic safety checks.
- Pass safety validation while having imperfect ranking quality.

Keeping these measurements separate makes failures easier to diagnose.

## Running the Evaluations

Run the mismatch guard evaluation:

    python scripts/evaluate.py

Run the ranking evaluation:

    python scripts/evaluate_ranking.py

Run the focused evaluation tests:

    python -m pytest tests/test_evaluation.py -q

Run the complete regression suite:

    python -m pytest -q

## Expected Results

The current mismatch guard evaluation should report:

    9/9 cases correct
    Accuracy: 100%
    False positives: 0
    False negatives: 0

The current ranking evaluation should report:

    3/4 correct top-1 results
    Precision@1: 75%

The ranking evaluator is expected to expose the intentionally incorrect `fox-second` case rather than hiding the failure.

## Automated Regression Coverage

The evaluation behavior is also covered by automated tests.

The evaluation test suite verifies:

- Dataset loading
- Mismatch guard evaluation
- Expected acceptance decisions
- Boundary behavior
- Ranking dataset loading
- Precision@1 calculation
- Detection of incorrect top-ranked results

The evaluation suite is part of the project's full regression test suite.

## Interpreting Results

A passing evaluation means the implementation behaves as expected against the labeled fixture.

It does not prove that the underlying AI model is accurate across a large real-world image corpus.

Production-quality evaluation would require:

- A substantially larger labeled dataset
- More diverse image categories
- Real-world image variation
- Human-labeled relevance judgments
- Multiple ranking metrics
- Error analysis
- Evaluation across different AI and embedding models
- Monitoring over time

The current fixtures establish a deterministic regression baseline for the capstone.

## Evaluation Principles

The project follows these principles:

1. Evaluation datasets must be deterministic.
2. Expected outcomes must be explicitly labeled.
3. Safety evaluation must remain separate from ranking evaluation.
4. Boundary conditions must be tested.
5. Evaluation scripts must be repeatable.
6. Evaluation results must be documented.
7. Small fixture results must not be presented as production model accuracy.
8. Intentional negative cases should remain visible to prevent false confidence.

## Future Evaluation Improvements

Future iterations could expand the evaluation system with:

- Larger image datasets
- Recall@K
- Precision@K
- Mean Reciprocal Rank
- NDCG
- Subject-level accuracy
- Category-level accuracy
- Confidence calibration
- Human relevance judgments
- Per-category error analysis
- Regression comparison across embedding models

These improvements are outside the current capstone scope but provide a clear path toward production-grade evaluation.

## Current Status

Sprint 11 evaluation is complete.

The project has deterministic mismatch guard and ranking fixtures, repeatable evaluation scripts, automated regression tests, documented metrics, and explicit limitations around dataset size and production accuracy claims.
