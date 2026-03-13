"""Ad Optimization Guardrails.

Production-ready guardrails for validating advertising bidding
algorithms, ROI targets, budget constraints, and campaign performance
with backtesting support and stakeholder-readable decision reporting.
"""

from dataclasses import dataclass, field
from typing import List
import math


@dataclass
class CampaignConfig:
    """Configuration for an advertising campaign."""
    campaign_id: str
    daily_budget: float
    target_roi: float  # e.g. 2.0 = 200% return
    max_cpc: float  # max cost per click
    min_impressions: int = 1000


@dataclass
class BidResult:
    """Result from a bidding algorithm evaluation."""
    campaign_id: str
    impressions: int
    clicks: int
    spend: float
    revenue: float
    avg_cpc: float


@dataclass
class GuardrailThresholds:
    """Configurable thresholds for ad optimization guardrails."""
    min_roi: float = 1.5
    max_budget_overspend_pct: float = 0.10  # 10% over budget tolerance
    min_ctr: float = 0.005  # 0.5% click-through rate
    max_cpc_deviation_pct: float = 0.20  # 20% above target CPC


@dataclass
class Verdict:
    """Result of a single guardrail check."""
    check_name: str
    passed: bool
    actual: float
    threshold: float
    message: str


@dataclass
class CampaignReport:
    """Full guardrail report for a campaign."""
    campaign_id: str
    verdicts: List[Verdict] = field(default_factory=list)

    @property
    def all_passed(self) -> bool:
        return all(v.passed for v in self.verdicts)

    @property
    def summary(self) -> str:
        status = "PASS" if self.all_passed else "FAIL"
        passed = sum(1 for v in self.verdicts if v.passed)
        return f"[{status}] Campaign {self.campaign_id}: {passed}/{len(self.verdicts)} checks passed"


def check_roi(result: BidResult, config: CampaignConfig, thresholds: GuardrailThresholds) -> Verdict:
    """Check if campaign ROI meets minimum target."""
    roi = result.revenue / result.spend if result.spend > 0 else 0.0
    passed = roi >= thresholds.min_roi
    return Verdict(
        check_name="roi",
        passed=passed,
        actual=round(roi, 3),
        threshold=thresholds.min_roi,
        message=f"ROI {roi:.2f}x {'meets' if passed else 'below'} minimum {thresholds.min_roi:.2f}x",
    )


def check_budget(result: BidResult, config: CampaignConfig, thresholds: GuardrailThresholds) -> Verdict:
    """Check if spend stays within budget tolerance."""
    max_allowed = config.daily_budget * (1 + thresholds.max_budget_overspend_pct)
    passed = result.spend <= max_allowed
    return Verdict(
        check_name="budget",
        passed=passed,
        actual=round(result.spend, 2),
        threshold=round(max_allowed, 2),
        message=f"Spend ${result.spend:.2f} {'within' if passed else 'exceeds'} budget ${max_allowed:.2f}",
    )


def check_ctr(result: BidResult, thresholds: GuardrailThresholds) -> Verdict:
    """Check if click-through rate meets minimum."""
    ctr = result.clicks / result.impressions if result.impressions > 0 else 0.0
    passed = ctr >= thresholds.min_ctr
    return Verdict(
        check_name="ctr",
        passed=passed,
        actual=round(ctr, 4),
        threshold=thresholds.min_ctr,
        message=f"CTR {ctr:.2%} {'meets' if passed else 'below'} minimum {thresholds.min_ctr:.2%}",
    )


def check_cpc(result: BidResult, config: CampaignConfig, thresholds: GuardrailThresholds) -> Verdict:
    """Check if average CPC stays within acceptable deviation from target."""
    max_cpc = config.max_cpc * (1 + thresholds.max_cpc_deviation_pct)
    passed = result.avg_cpc <= max_cpc
    return Verdict(
        check_name="cpc",
        passed=passed,
        actual=round(result.avg_cpc, 3),
        threshold=round(max_cpc, 3),
        message=f"Avg CPC ${result.avg_cpc:.3f} {'within' if passed else 'exceeds'} cap ${max_cpc:.3f}",
    )


def evaluate_campaign(
    result: BidResult,
    config: CampaignConfig,
    thresholds: GuardrailThresholds,
) -> CampaignReport:
    """Run all guardrail checks for a single campaign."""
    report = CampaignReport(campaign_id=result.campaign_id)
    report.verdicts.append(check_roi(result, config, thresholds))
    report.verdicts.append(check_budget(result, config, thresholds))
    report.verdicts.append(check_ctr(result, thresholds))
    report.verdicts.append(check_cpc(result, config, thresholds))
    return report


def backtest_algorithm(
    results: List[BidResult],
    config: CampaignConfig,
    thresholds: GuardrailThresholds,
) -> List[CampaignReport]:
    """Run guardrails across multiple historical bid results (backtest)."""
    return [evaluate_campaign(r, config, thresholds) for r in results]


def confidence_interval(values: List[float], confidence: float = 0.95) -> tuple:
    """Compute mean and confidence interval for a metric series."""
    n = len(values)
    if n == 0:
        return 0.0, 0.0, 0.0
    mean = sum(values) / n
    if n == 1:
        return mean, mean, mean
    variance = sum((v - mean) ** 2 for v in values) / (n - 1)
    std_err = math.sqrt(variance / n)
    z = 1.96 if confidence == 0.95 else 1.645
    return round(mean, 4), round(mean - z * std_err, 4), round(mean + z * std_err, 4)


def generate_markdown_report(reports: List[CampaignReport]) -> str:
    """Generate a stakeholder-readable markdown report."""
    lines = ["# Ad Optimization Guardrail Report", ""]
    for report in reports:
        status = "PASS" if report.all_passed else "FAIL"
        lines.append(f"## Campaign {report.campaign_id} \u2014 {status}")
        lines.append("")
        lines.append("| Check | Result | Actual | Threshold | Detail |")
        lines.append("|-------|--------|--------|-----------|--------|")
        for v in report.verdicts:
            icon = "PASS" if v.passed else "FAIL"
            lines.append(f"| {v.check_name} | {icon} | {v.actual} | {v.threshold} | {v.message} |")
        lines.append("")
    return "\n".join(lines)
