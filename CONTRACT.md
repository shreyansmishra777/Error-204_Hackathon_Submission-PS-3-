# ProblemLens Integration Contract

## Tech stack

Python 3.12+, Flask, HTML, CSS, and vanilla JavaScript.

No React, Node.js, database, authentication, or mandatory AI API.

## File ownership

| Owner | Files |
| --- | --- |
| Member 1 | `templates/index.html`, `static/style.css`, `static/script.js` |
| Member 2 | `app.py`, `auditor.py`, `requirements.txt`, `tests/test_auditor.py` |
| Member 3 | `intelligence.py`, `sample_problems.json`, `tests/test_intelligence.py` |
| Integration lead | `README.md`, `CONTRACT.md`, `tests/test_integration.py` |

## API endpoints

- `GET /` renders `templates/index.html`.
- `GET /api/samples` returns an array of sample problem objects.
- `POST /api/audit` accepts a JSON problem object and returns an audit report.

## Input schema

All the following fields are strings.

- `title`
- `statement`
- `input_format`
- `output_format`
- `constraints`
- `sample_input`
- `sample_output`
- `sample_explanation`
- `intended_algorithm`
- `reference_solution`
- `editorial`
- `test_coverage`

Missing optional fields should default to an empty string. `statement` must not be empty. Invalid input should produce HTTP 400 with `{"error": "message"}`.

`sample_problems.json` contains a JSON array of objects using this exact input schema.

## Backend functions

`auditor.py` exposes `audit_problem(data: dict) -> dict` and returns the following structure.

```json
{
  "scores": {
    "clarity": 0,
    "constraints": 0,
    "samples": 0
  },
  "issues": [],
  "checks": []
}
```

`intelligence.py` exposes `analyze_intelligence(data: dict) -> dict` and returns the following structure.

```json
{
  "scores": {
    "editorial": 0,
    "edge_cases": 0,
    "test_coverage": 0
  },
  "difficulty": {
    "label": "Easy",
    "rating_min": 800,
    "rating_max": 1000,
    "reasoning": [],
    "confidence": "low"
  },
  "issues": [],
  "checks": []
}
```

## Issue and check schemas

All issue objects follow this schema.

```json
{
  "severity": "high",
  "category": "Constraints",
  "title": "Short issue title",
  "evidence": "Supporting text from the input",
  "recommendation": "Suggested improvement"
}
```

Allowed severity values are `high`, `medium`, and `low`.

All check objects follow this schema.

```json
{
  "name": "Name of check",
  "status": "pass",
  "detail": "Explanation of the outcome"
}
```

Allowed check statuses are `pass`, `fail`, and `unverified`.

## Audit response

Scores must be numbers from 0 to 100, or `null` when a category cannot be assessed.

The final `POST /api/audit` response must follow this schema.

```json
{
  "overall_score": 75,
  "scores": {
    "clarity": 80,
    "constraints": 70,
    "samples": 100,
    "editorial": 70,
    "edge_cases": 60,
    "test_coverage": 70
  },
  "difficulty": {
    "label": "Easy",
    "rating_min": 800,
    "rating_max": 1000,
    "reasoning": [],
    "confidence": "low"
  },
  "issues": [],
  "checks": [],
  "limitations": []
}
```

`overall_score` is the rounded arithmetic mean of assessed category scores. Exclude unverified categories with `null` scores. If no categories can be assessed, `overall_score` is `null`.

## Safety and honesty

- Never execute arbitrary user-submitted code.
- Never fabricate verification results.
- Distinguish verified checks, heuristic findings, and unverified claims.
- Difficulty ratings are estimates, not official Codeforces ratings.
- The app is intended for problem setters before publication, not assistance during live contests.

All members must preserve this contract.
