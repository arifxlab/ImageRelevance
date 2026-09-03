import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.domain.mismatch_guard import evaluate_candidate
from app.schemas.vision import VisionAnalysis

DATASET_PATH = PROJECT_ROOT / "data" / "evaluation" / "dataset.json"


def load_dataset() -> list[dict]:
    """Load labeled evaluation cases from the JSON dataset."""

    with DATASET_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise TypeError("Evaluation dataset must contain a JSON array.")

    return data


def evaluate_dataset(cases: list[dict]) -> dict:
    """Evaluate all labeled cases against the production mismatch guard."""

    results = []

    for case in cases:
        analysis = VisionAnalysis(
            subject=case["actual_subject"],
            category=case["actual_category"],
            attributes=[],
            caption=case["description"],
            confidence=case["confidence"],
            tags=[],
        )

        guard_result = evaluate_candidate(
            similarity=case["similarity"],
            image_analysis=analysis,
            expected_subject=case["expected_subject"],
            expected_category=case["expected_category"],
        )

        actual_match = guard_result.accepted
        expected_match = case["expected_match"]

        results.append(
            {
                "id": case["id"],
                "expected_match": expected_match,
                "actual_match": actual_match,
                "correct": actual_match == expected_match,
                "reason": guard_result.reason,
            }
        )

    total = len(results)
    correct = sum(result["correct"] for result in results)

    false_positives = [
        result
        for result in results
        if result["actual_match"] and not result["expected_match"]
    ]

    false_negatives = [
        result
        for result in results
        if not result["actual_match"] and result["expected_match"]
    ]

    predicted_matches = sum(result["actual_match"] for result in results)

    true_positives = sum(
        result["actual_match"] and result["expected_match"] for result in results
    )

    top_1_precision = true_positives / predicted_matches if predicted_matches else 0.0

    accuracy = correct / total if total else 0.0

    return {
        "total_cases": total,
        "correct": correct,
        "incorrect": total - correct,
        "accuracy": accuracy,
        "predicted_matches": predicted_matches,
        "true_positives": true_positives,
        "top_1_precision": top_1_precision,
        "false_positive_count": len(false_positives),
        "false_negative_count": len(false_negatives),
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "results": results,
    }


def main() -> int:
    """Run the evaluation and print a human-readable report."""

    cases = load_dataset()
    report = evaluate_dataset(cases)

    print("Image Relevance Evaluation")
    print("=" * 32)
    print(f"Total cases:        {report['total_cases']}")
    print(f"Correct:            {report['correct']}")
    print(f"Incorrect:          {report['incorrect']}")
    print(f"Accuracy:           {report['accuracy']:.2%}")
    print(f"Predicted matches:  {report['predicted_matches']}")
    print(f"True positives:     {report['true_positives']}")
    print(f"Top-1 precision:    {report['top_1_precision']:.2%}")
    print(f"False positives:    {report['false_positive_count']}")
    print(f"False negatives:    {report['false_negative_count']}")

    if report["false_positives"]:
        print()
        print("False-positive analysis")
        print("-" * 24)

        for result in report["false_positives"]:
            print(f"- {result['id']}: {result['reason']}")

    print()
    print("Case results")
    print("-" * 24)

    for result in report["results"]:
        status = "PASS" if result["correct"] else "FAIL"

        print(
            f"{status}: {result['id']} "
            f"(expected={result['expected_match']}, "
            f"actual={result['actual_match']})"
        )

    return 0 if report["incorrect"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
