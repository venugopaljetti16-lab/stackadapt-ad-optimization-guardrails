"""Tests for Ad Optimization Guardrails."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from guardrails import (
    BidResult,
    CampaignConfig,
    GuardrailThresholds,
    backtest_algorithm,
    confidence_interval,
    evaluate_campaign,
    generate_markdown_report,
)


def _make_config():
    return CampaignConfig(
        campaign_id="camp-001",
        daily_budget=500.0,
        target_roi=2.0,
        max_cpc=1.50,
    )


def _make_result(spend=400.0, revenue=900.0, impressions=10000, clicks=80, avg_cpc=1.20):
    return BidResult(
        campaign_id="camp-001",
        impressions=impressions,
        clicks=clicks,
        spend=spend,
        revenue=revenue,
        avg_cpc=avg_cpc,
    )


def test_healthy_campaign_passes():
    """A campaign within all thresholds should pass all checks."""
    config = _make_config()
    result = _make_result(spend=400.0, revenue=900.0, impressions=10000, clicks=80, avg_cpc=1.20)
    thresholds = GuardrailThresholds()
    report = evaluate_campaign(result, config, thresholds)
    assert report.all_passed
    assert len(report.verdicts) == 4


def test_overspend_fails_budget():
    """A campaign spending over budget tolerance should fail the budget check."""
    config = _make_config()
    result = _make_result(spend=600.0)
    thresholds = GuardrailThresholds(max_budget_overspend_pct=0.10)
    report = evaluate_campaign(result, config, thresholds)
    budget_verdict = [v for v in report.verdicts if v.check_name == "budget"][0]
    assert not budget_verdict.passed


def test_low_ctr_fails():
    """A campaign with CTR below minimum should fail."""
    config = _make_config()
    result = _make_result(impressions=100000, clicks=10)  # 0.01% CTR
    thresholds = GuardrailThresholds(min_ctr=0.005)
    report = evaluate_campaign(result, config, thresholds)
    ctr_verdict = [v for v in report.verdicts if v.check_name == "ctr"][0]
    assert not ctr_verdict.passed


def test_backtest_returns_reports():
    """Backtesting across multiple periods should return a report per period."""
    config = _make_config()
    results = [
        _make_result(spend=300.0, revenue=700.0),
        _make_result(spend=450.0, revenue=1000.0),
        _make_result(spend=550.0, revenue=400.0),
    ]
    thresholds = GuardrailThresholds()
    reports = backtest_algorithm(results, config, thresholds)
    assert len(reports) == 3
    md = generate_markdown_report(reports)
    assert "# Ad Optimization Guardrail Report" in md


def test_confidence_interval():
    """Confidence interval should bracket the mean."""
    values = [2.1, 2.3, 2.0, 2.5, 2.2]
    mean, lower, upper = confidence_interval(values)
    assert lower <= mean <= upper
    assert mean > 0
