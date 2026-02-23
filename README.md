# Credit Increase Decider — an AI Orchestrator

This is a simple demo to explore how an AI Orchestrator might work.

We've built an automated, multi-agent decisioning system that evaluates credit limit increase, powered by Google Gemini 2.5 Flash. This demo uses a state machine architecture to evaluate requests through various stages of validation, policy compliance, and risk assessment.

## Overview

The **Credit Increase Decider** simulates a regulated financial decision-making process. It combines deterministic Python rules with qualitative AI reasoning to provide auditable and defendable credit decisions.

### Key Features

- **Multi-Agent Orchestration**: AI agents that specialize in Policy Auditing, Underwriting, and Risk Management.
- **Deterministic Guardrails**: "Hard" rules (e.g., tenure, max increase %) are handled in Python for speed and reliability.
- **Human in the Loop**: Low-confidence scores are routed to humans for the final say.
- **Audit Trails**: Generates audit trails and customer letters for every decision.

Built with Python 3.13, FastAPI, and `google-genai`.

## Architecture

The orchestrator manages a sequence of specialized states:

1.  **INITIAL_VALIDATION**: Python-based checks for "Hard Rules" (e.g., minimum 6 months account age).
2.  **POLICY_COMPLIANCE**: An AI Auditor checks the request against a `POLICY_DB`.
3.  **UNDERWRITER_REASONING**: Qualitative assessment of the customer's stated reason.
4.  **RISK_OFFICER_AUDIT**: An "adversarial" agent critiques the Underwriter's decision.
5.  **EXPLAIN**: Creates a professional "Plain English" letter and an audit trail.

## Setup

### Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) (recommended)
- Google Gemini API Key

### Installation

Clone the repo and install dependencies:

```bash
uv sync
```
Configure your environment by creating a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_api_key_here
```

## Usage

Start the FastAPI server: `uv run main.py`. The server will start at `http://localhost:8000`. You can explore the interactive docs at `http://localhost:8000/docs`.

### Running Tests and Scenarios

**Core Tests**: `uv run test_orchestrator.py`
**Comprehensive Scenarios**: `uv run test_scenarios.py`

## Project Structure

- `main.py`: FastAPI entry point and endpoint definitions.
- `orchestrator.py`: The core state machine logic.
- `models.py`: Pydantic data models for requests and responses.
- `prompts.py`: System prompts for the different AI agents.
- `config.py`: Client initialization and simulated Policy Database.
- `templates/`: Jinja2 templates for audit certificates and customer letters.
- `audit/`: (Generated) Markdown decision certificates.
