import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

RANKING_DATASET_PATH = PROJECT_ROOT / "data" / "evaluation" / "ranking_dataset.json"


def load_ranking_dataset() -> list[dict]:
    """Load labeled ranking evaluation cases."""

    with RANKING_DATASET_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise TypeError("Ranking evaluation dataset must contain a JSON array.")

    return data


def evaluate_ranking(cases: list[dict]) -> dict:
    """Evaluate whether the top-ranked candidate is relevant."""

    results = []

    for case in cases:
        candidates = case["candidates"]

        if not candidates:
            raise ValueError(f"Ranking case has no candidates: {case['id']}")

        top_candidate = candidates[0]

        expected_image = case["expected_image"]
        actual_image = top_candidate["image"]

        top_1_correct = (
            actual_image == expected_image and top_candidate["relevant"] is True
        )

        results.append(
            {
                "id": case["id"],
                "expected_image": expected_image,
                "actual_top_1": actual_image,
                "top_1_correct": top_1_correct,
            }
        )

    total_queries = len(results)
    top_1_correct = sum(result["top_1_correct"] for result in results)

    precision_at_1 = top_1_correct / total_queries if total_queries else 0.0

    return {
        "total_queries": total_queries,
        "top_1_correct": top_1_correct,
        "top_1_incorrect": (total_queries - top_1_correct),
        "precision_at_1": precision_at_1,
        "results": results,
    }


def main() -> int:
    """Run the ranking evaluation and print the report."""

    cases = load_ranking_dataset()
    report = evaluate_ranking(cases)

    print("Image Relevance Ranking Evaluation")
    print("=" * 38)
    print(f"Total queries:      {report['total_queries']}")
    print(f"Top-1 correct:      {report['top_1_correct']}")
    print(f"Top-1 incorrect:    {report['top_1_incorrect']}")
    print(f"Precision@1:        {report['precision_at_1']:.2%}")

    print()
    print("Case results")
    print("-" * 24)

    for result in report["results"]:
        status = "PASS" if result["top_1_correct"] else "FAIL"

        print(
            f"{status}: {result['id']} "
            f"(expected={result['expected_image']}, "
            f"top-1={result['actual_top_1']})"
        )

    return 0 if report["top_1_incorrect"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
