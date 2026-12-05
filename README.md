# MarketPulse AI

**Evidence-grounded financial policy intelligence with Grok**

[![Tests](https://github.com/Jinhua626/marketpulse-ai/actions/workflows/test.yml/badge.svg)](https://github.com/Jinhua626/marketpulse-ai/actions/workflows/test.yml)

MarketPulse is an experimental reasoning layer for Traditional Chinese financial policy events, built on experience maintaining a private cloud-native market-monitoring application. Its goal is to distinguish policy discussion, formal decisions, actual implementation and exit — without turning rumors or historical statements into current facts.

**Current status:** offline evaluation harness and mocked API tests; live Grok evaluation is pending API access. No model accuracy or production AI deployment is claimed.

## Why this problem matters

Financial news often uses language such as "may intervene", "authorized to intervene", or "has intervened". These statements have materially different meanings. MarketPulse uses structured model output with source evidence to make these distinctions inspectable.

| Input (synthetic) | Expected policy stage | Evidence |
|---|---|---|
| 官員：不排除召開臨時會議 | Discussion | 不排除召開臨時會議 |
| 委員會決議授權執行安定任務 | Decision | 決議授權執行安定任務 |
| 官員：最終將退場，尚未決定日期 | Discussion | 尚未決定日期 |

These are manually authored references, not Grok-generated results or real news.

## Architecture

```mermaid
flowchart LR
  A[Policy event JSON] --> B[Field allowlist and provenance]
  B --> C[Grok Responses API]
  C --> D[Schema and exact quote validation]
  D --> E[Analysis report]
  D --> F[Evaluation metrics]
```

The adapter sends only selected source fields, does not execute trades or modify the original monitoring system, and requires an explicit live-mode flag. Media provenance is preserved by application code rather than trusted to the model. Quote matching is not factual verification.

## Quick start — no API key required

Python 3.11 or 3.12.

```bash
git clone https://github.com/Jinhua626/marketpulse-ai.git
cd marketpulse-ai
python -m pip install -r requirements.txt
python -m pytest -q
python -m twstock_bot.grok_demo evaluations/policy_cases.json --limit 20
```

Offline mode previews all 20 synthetic cases and validates human-authored reference outputs. It does not call Grok and does not calculate model accuracy. [See example cases](evaluations/policy_cases.json).

## Live Grok evaluation

Set `XAI_API_KEY` securely in your local environment and `XAI_MODEL` to a structured-output-capable model available to your xAI API team. Do not commit credentials.

```bash
python -m twstock_bot.grok_demo evaluations/policy_cases.json --live --limit 3
```

This is potentially billable and makes up to three requests. Increase the limit to 20 for the full evaluation only after reviewing your budget. Outputs include latency, available token usage, valid-output rate, stage agreement including failures and confusion counts.

The seven stage labels are discussion, decision, implementation, continuation, exit, clarification and unknown. The fixture set includes ambiguous statements, media provenance, historical context and an adversarial instruction embedded in a source.

## Project layout

| Path | Purpose |
|---|---|
| [twstock_bot/grok_policy.py](twstock_bot/grok_policy.py) | Responses API adapter and output checks |
| [twstock_bot/grok_demo.py](twstock_bot/grok_demo.py) | Offline preview and live evaluation CLI |
| [evaluations/policy_cases.json](evaluations/policy_cases.json) | 20 labeled synthetic cases |
| [tests/test_grok_policy.py](tests/test_grok_policy.py) | Offline unit and mocked API tests |
| [docs/EVALUATION.md](docs/EVALUATION.md) | Evaluation protocol and limitations |
| [ROADMAP.md](ROADMAP.md) | Development milestones |

## Development direction

The underlying private monitoring application collects exchange data, corporate disclosures, government announcements and media headlines with automated cloud scheduling, persistent state and Telegram notifications. This public repository contains only the standalone experimental AI layer, not its operational configuration or private data.

The next milestones are live model validation, a reviewed public-source evaluation set, read-only market data tools, and X Search for discovery with official-source verification. The project aims to contribute reproducible Traditional Chinese model failure cases and actionable technical feedback.

## Safety and scope

Informational research prototype, not investment advice or an automated trading system. Synthetic examples are not real events. No affiliation with or endorsement by xAI is implied.

[xAI developer documentation](https://docs.x.ai/) · [Report an issue](https://github.com/Jinhua626/marketpulse-ai/issues)
