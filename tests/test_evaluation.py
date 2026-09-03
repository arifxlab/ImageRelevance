from scripts.evaluate import evaluate_dataset, load_dataset


def test_evaluation_dataset_loads():
    cases = load_dataset()

    assert len(cases) == 9
    assert all("id" in case for case in cases)
    assert all("expected_match" in case for case in cases)


def test_evaluation_dataset_matches_production_guard():
    cases = load_dataset()

    report = evaluate_dataset(cases)

    assert report["total_cases"] == 9
    assert report["correct"] == 9
    assert report["incorrect"] == 0
    assert report["accuracy"] == 1.0


def test_top_1_precision_is_perfect_for_labeled_dataset():
    cases = load_dataset()

    report = evaluate_dataset(cases)

    assert report["predicted_matches"] == 3
    assert report["true_positives"] == 3
    assert report["top_1_precision"] == 1.0


def test_evaluation_has_no_false_positives_or_false_negatives():
    cases = load_dataset()

    report = evaluate_dataset(cases)

    assert report["false_positive_count"] == 0
    assert report["false_negative_count"] == 0
    assert report["false_positives"] == []
    assert report["false_negatives"] == []


def test_every_labeled_case_passes():
    cases = load_dataset()

    report = evaluate_dataset(cases)

    assert all(result["correct"] for result in report["results"])


def test_evaluation_detects_false_positive():
    cases = load_dataset()

    cases[0]["expected_match"] = False

    report = evaluate_dataset(cases)

    assert report["false_positive_count"] == 1
    assert len(report["false_positives"]) == 1
    assert report["false_positives"][0]["id"] == "fox-correct"


from scripts.evaluate_ranking import (
    evaluate_ranking,
    load_ranking_dataset,
)


def test_ranking_dataset_loads():
    cases = load_ranking_dataset()

    assert len(cases) == 4
    assert all("id" in case for case in cases)
    assert all("expected_image" in case for case in cases)
    assert all("candidates" in case for case in cases)


def test_ranking_evaluation_calculates_precision_at_1():
    cases = load_ranking_dataset()

    report = evaluate_ranking(cases)

    assert report["total_queries"] == 4
    assert report["top_1_correct"] == 3
    assert report["top_1_incorrect"] == 1
    assert report["precision_at_1"] == 0.75


def test_ranking_evaluation_identifies_incorrect_top_1():
    cases = load_ranking_dataset()

    report = evaluate_ranking(cases)

    incorrect = [result for result in report["results"] if not result["top_1_correct"]]

    assert len(incorrect) == 1
    assert incorrect[0]["id"] == "fox-second"
    assert incorrect[0]["expected_image"] == "fox.jpg"
    assert incorrect[0]["actual_top_1"] == "wolf.jpg"
