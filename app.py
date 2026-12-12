import json
import math
from importlib.util import find_spec
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from auditor import audit_problem

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
SAMPLES = Path(__file__).with_name("sample_problems.json")
FIELDS = ("title statement input_format output_format constraints sample_input "
          "sample_output sample_explanation intended_algorithm reference_solution "
          "editorial test_coverage").split()
EXTRA = ("editorial", "edge_cases", "test_coverage")


@app.errorhandler(HTTPException)
def http_error(error):
    return jsonify(error=error.description), error.code


@app.errorhandler(500)
def internal_error(error):
    # Flask logs the original exception and traceback.
    return jsonify(error="Internal server error. Check the Flask log."), 500


@app.after_request
def response_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; "
        "base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
    )
    if request.path == "/api/audit":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/samples")
def samples():
    if not SAMPLES.exists():
        return jsonify([])
    items = json.loads(SAMPLES.read_text(encoding="utf-8-sig"))
    if not isinstance(items, list) or not all(isinstance(x, dict) for x in items):
        raise ValueError("Expected an array of problems")
    return jsonify(items)


def intelligence(data):
    if find_spec("intelligence") is None:
        return None
    from intelligence import analyze_intelligence
    result = analyze_intelligence(data)
    if not isinstance(result, dict):
        raise TypeError("Invalid intelligence response")
    return result


@app.post("/api/audit")
def audit():
    try:
        body = request.get_json(silent=True)
    except RecursionError:
        body = None
    if not isinstance(body, dict):
        return jsonify(error="Expected a JSON object."), 400
    if any(k not in FIELDS or not isinstance(v, str) for k, v in body.items()):
        return jsonify(error="Use only documented fields with string values."), 400
    for key, value in body.items():
        if key != "reference_solution" and len(value) > 32000:
            return jsonify(error=f"{key} exceeds 32,000 characters."), 413
    data = {key: body.get(key, "").strip() for key in FIELDS}
    if not data["statement"]:
        return jsonify(error="A non-empty statement is required."), 400

    report = audit_problem(data)
    limitations = [
        "Wording, notation and runtime checks use heuristics. Review flagged assumptions.",
        "Only matched sample patterns are computed. Submitted code is never run.",
        "Difficulty estimates are unofficial. Coverage scores measure written evidence only, not executed tests."
    ]
    extra: dict | None = intelligence(data)
    if extra is None:
        message = "Intelligence module temporarily unavailable."
        limitations.append(message)
        extra = dict(scores=dict.fromkeys(EXTRA), issues=[],
                     checks=[dict(name="Intelligence", status="unverified", detail=message)],
                     difficulty=dict(label="Unavailable", rating_min=None, rating_max=None,
                                     reasoning=[message], confidence="low"))
    scores = report["scores"]
    scores.update({key: extra["scores"][key] for key in EXTRA})
    values = [v for v in scores.values() if v is not None]
    if any(type(v) not in (int, float) or not 0 <= v <= 100 for v in values):
        raise ValueError("Invalid category score")
    report.update(overall_score=round(math.fsum(values) / len(values)) if values else None,
                  difficulty=extra["difficulty"], limitations=limitations)
    for key in ("issues", "checks"):
        report[key].extend(extra[key])
    return jsonify(report)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
