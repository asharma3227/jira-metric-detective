import pytest

from jira_metric_detective.analytics import percentile, summarize_distribution


def test_summarizes_mean_median_and_p85() -> None:
    summary = summarize_distribution([1.0, 2.0, 3.0, 4.0, 10.0])
    assert summary.count == 5
    assert summary.mean == 4
    assert summary.median == 3
    assert summary.p85 == pytest.approx(6.4)
    assert summary.minimum == 1
    assert summary.maximum == 10


def test_handles_empty_samples_and_invalid_percentiles() -> None:
    assert summarize_distribution([]).median is None
    assert percentile([], 85) is None
    with pytest.raises(ValueError):
        percentile([1.0], 101)
