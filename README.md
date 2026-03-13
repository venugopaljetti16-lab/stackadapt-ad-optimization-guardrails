# StackAdapt Ad Optimization Guardrails

Production-ready guardrails for validating advertising bidding algorithms, ROI targets, budget constraints, and campaign performance with backtesting support.

## What It Demonstrates

- **ROI validation** against configurable minimum return targets
- **Budget enforcement** with overspend tolerance thresholds
- **CTR monitoring** ensuring click-through rates meet minimum quality
- **CPC controls** validating average cost-per-click stays within deviation bounds
- **Backtesting** across historical bid result series with confidence intervals
- **Stakeholder-readable reports** in markdown format with per-check breakdowns

## Quick Start

```bash
pip install pytest
pytest tests/ -v
```

## Architecture

```
src/guardrails.py          # Core evaluation logic, backtest engine, and reporting
tests/test_guardrails.py   # 5 tests covering ROI, budget, CTR, backtest, and confidence intervals
```

## Tech Stack

Python, pytest, dataclasses, statistical evaluation
