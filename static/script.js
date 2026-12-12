"use strict";

const inputFields = [
  "title", "statement", "input_format", "output_format", "constraints",
  "sample_input", "sample_output", "sample_explanation", "intended_algorithm",
  "reference_solution", "editorial", "test_coverage",
];

const categories = {
  clarity: "Clarity",
  constraints: "Constraints",
  samples: "Samples",
  editorial: "Editorial",
  edge_cases: "Edge cases",
  test_coverage: "Test coverage",
};

// Fixed fixtures are available only with the explicit development flag.
const mockMode = new URLSearchParams(window.location.search).get("mock") === "1";
const mockSample = {
  title: "Balanced Prefixes",
  statement: "Given a sequence of n integers, count its non-empty prefixes whose elements sum to zero.",
  input_format: "The first line contains n. The second line contains n integers a₁ through aₙ.",
  output_format: "Print the number of non-empty prefixes with sum zero.",
  constraints: "1 ≤ n ≤ 200000",
  sample_input: "5\n2 -2 1 -1 3",
  sample_output: "2",
  sample_explanation: "The prefix sums are 2, 0, 1, 0, and 3. Two of them equal zero.",
  intended_algorithm: "Keep a running sum and increment the count whenever it equals zero. O(n) time and O(1) extra space.",
  reference_solution: "import sys\n\nvalues = iter(map(int, sys.stdin.buffer.read().split()))\nn = next(values)\ntotal = count = 0\nfor _ in range(n):\n    total += next(values)\n    count += total == 0\nprint(count)",
  editorial: "Maintain the current prefix sum while scanning from left to right. Count each prefix with sum zero.",
  test_coverage: "",
};

const mockReport = {
  overall_score: 75,
  scores: { clarity: 80, constraints: 65, samples: 100, editorial: 70, edge_cases: 60, test_coverage: null },
  difficulty: {
    label: "Easy",
    rating_min: 800,
    rating_max: 1000,
    reasoning: ["A single pass and a running total are enough to solve the example problem."],
    confidence: "low",
  },
  issues: [
    {
      severity: "high", category: "Constraints", title: "Element values have no stated bounds",
      evidence: mockSample.constraints,
      recommendation: "Specify the allowed range for each element so contestants can choose a safe integer type.",
    },
    {
      severity: "medium", category: "Editorial", title: "Editorial omits the complexity analysis",
      evidence: mockSample.editorial,
      recommendation: "State the O(n) time bound and O(1) extra space used by the scan.",
    },
    {
      severity: "low", category: "Samples", title: "Add a sample with no balanced prefix",
      evidence: "The only sample has two prefixes with a zero sum.",
      recommendation: "Include an all-positive array with expected output 0.",
    },
  ],
  checks: [
    { name: "Sample fields present", status: "pass", detail: "The fixture includes both sample input and sample output." },
    { name: "Element bounds documented", status: "fail", detail: "The fixture only states the bounds for n." },
    { name: "Reference solution correctness", status: "unverified", detail: "The submitted solution was not executed." },
  ],
  limitations: ["This is a fixed development fixture. No audit was performed."],
};

const byId = (id) => document.getElementById(id);
const form = byId("problem-form");
const statementField = form.elements.namedItem("statement");
const runButton = byId("run-audit");
const loadButton = byId("load-example");
const examplePicker = byId("example");
const severityFilter = byId("severity-filter");
const copyButton = byId("copy-report");
const exportButton = byId("export-report");

let samples = [];
let report = null;
let auditedTitle = "";
let reportIsStale = false;
let pending = false;

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function setStatus(id, message, kind = "info") {
  const status = byId(id);
  status.dataset.kind = kind;
  status.textContent = message;
}

function setPending(action) {
  pending = Boolean(action);
  byId("problem-fields").disabled = pending;
  byId("clear-inputs").disabled = pending;
  examplePicker.disabled = pending;
  loadButton.disabled = pending;
  runButton.disabled = pending;
  loadButton.textContent = action === "sample" ? "Loading example…" : "Load example";
  byId("run-label").textContent = action === "audit" ? "Running audit…" : "Run Audit";
  byId("dashboard-content").setAttribute("aria-busy", String(action === "audit"));
  updateReportState(action === "audit");
}

async function requestJson(path, options = {}) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15000);
  try {
    const response = await fetch(path, { ...options, signal: controller.signal });
    const payload = await response.json().catch(() => null);
    if (!response.ok) {
      const message = typeof payload?.error === "string" && payload.error.trim();
      throw new Error(message || `The server returned HTTP ${response.status}.`);
    }
    if (payload === null) throw new Error("The server did not return a JSON response.");
    return payload;
  } catch (error) {
    if (controller.signal.aborted) throw new Error("The request timed out. Please try again.");
    if (error instanceof TypeError) throw new Error("Could not reach the server. Check your connection and try again.");
    throw error;
  } finally {
    clearTimeout(timeout);
  }
}

function clearStatementError() {
  statementField.removeAttribute("aria-invalid");
  byId("statement-error").hidden = true;
}

function setSample(sample) {
  for (const name of inputFields) {
    form.elements.namedItem(name).value = typeof sample[name] === "string" ? sample[name] : "";
  }
  clearStatementError();
  resetReport();
}

loadButton.addEventListener("click", async () => {
  if (pending) return;
  setPending("sample");
  setStatus("form-status", "Loading sample problems…");
  try {
    const data = mockMode ? [mockSample] : await requestJson("/api/samples");
    if (!Array.isArray(data)) throw new Error("The server did not return a sample list.");
    // Skip unusable entries without overwriting any values currently in the form.
    const availableSamples = data.filter((sample) => typeof sample?.statement === "string" && sample.statement.trim());
    if (!availableSamples.length) throw new Error("No sample problems are available.");

    samples = availableSamples;
    const options = samples.map((sample, index) => {
      const title = typeof sample.title === "string" ? sample.title.trim() : "";
      const option = element("option", "", title || `Example ${index + 1}`);
      option.value = String(index);
      return option;
    });
    examplePicker.replaceChildren(...options);
    examplePicker.value = "0";
    byId("example-picker").hidden = false;
    setSample(samples[0]);
    setStatus("form-status", `${mockMode ? "Mock example" : "Example"} loaded.`);
  } catch (error) {
    setStatus("form-status", `Could not load examples. ${error.message}`, "error");
  } finally {
    setPending(null);
  }
});

examplePicker.addEventListener("change", () => {
  const sample = samples[Number(examplePicker.value)];
  if (!sample) return;
  setSample(sample);
  setStatus("form-status", `${mockMode ? "Mock example" : "Example"} loaded.`);
});

byId("clear-inputs").addEventListener("click", () => {
  form.reset();
  form.querySelectorAll(".optional-group").forEach((group) => { group.open = false; });
  byId("example-picker").hidden = true;
  clearStatementError();
  resetReport();
  setStatus("form-status", "Inputs cleared.");
  statementField.focus();
});

form.addEventListener("input", () => {
  if (statementField.value.trim()) clearStatementError();
  setStatus("form-status", "");
  if (report && !reportIsStale) {
    reportIsStale = true;
    updateReportState();
    setStatus("report-status", "Inputs changed. Run a new audit to update this report.");
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (pending) return;

  const input = Object.fromEntries(inputFields.map((name) => [name, form.elements.namedItem(name).value]));
  if (!input.statement.trim()) {
    statementField.setAttribute("aria-invalid", "true");
    byId("statement-error").hidden = false;
    setStatus("form-status", "Enter a problem statement to run an audit.", "error");
    statementField.focus();
    return;
  }

  setPending("audit");
  setStatus("form-status", "Running audit…");
  setStatus("report-status", "");
  try {
    const result = mockMode ? mockReport : await requestJson("/api/audit", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(input),
    });
    if (!isAuditReport(result)) throw new Error("The server returned an invalid audit report.");

    report = result;
    auditedTitle = input.title;
    reportIsStale = false;
    severityFilter.value = "all";
    renderReport();
    setStatus("form-status", mockMode ? "Mock report loaded. No audit was performed." : "Audit report ready.");
    if (window.matchMedia("(max-width: 760px)").matches) {
      byId("audit-dashboard").scrollIntoView({ block: "start" });
      byId("dashboard-heading").focus({ preventScroll: true });
    } else {
      byId("dashboard-heading").focus();
    }
  } catch (error) {
    const previousReport = report ? " The dashboard still shows the previous report." : "";
    setStatus("form-status", `Audit could not be completed. ${error.message}${previousReport}`, "error");
  } finally {
    setPending(null);
  }
});

function isAuditReport(value) {
  return value && (value.overall_score === null || isScore(value.overall_score))
    && value.scores && Object.keys(categories).every((key) => value.scores[key] === null || isScore(value.scores[key]))
    && value.difficulty && typeof value.difficulty === "object"
    && Array.isArray(value.issues) && Array.isArray(value.checks) && Array.isArray(value.limitations);
}

function isScore(value) {
  return Number.isFinite(value) && value >= 0 && value <= 100;
}

function updateReportState(auditing = false) {
  const state = byId("report-state");
  if (auditing) {
    state.dataset.state = "running";
    state.textContent = "Running audit";
  } else if (!report) {
    state.dataset.state = "waiting";
    state.textContent = "Awaiting audit";
  } else if (reportIsStale) {
    state.dataset.state = "stale";
    state.textContent = mockMode ? "Previous mock report" : "Previous inputs";
  } else {
    state.dataset.state = mockMode ? "mock" : "ready";
    state.textContent = mockMode ? "Mock report" : "Report ready";
  }
}

function resetReport() {
  report = null;
  auditedTitle = "";
  reportIsStale = false;
  severityFilter.value = "all";
  setStatus("report-status", "");
  renderReport();
}

function renderScores() {
  const total = byId("overall-score");
  const overall = report?.overall_score;
  const assessed = isScore(overall);
  total.classList.toggle("is-unassessed", Boolean(report) && !assessed);
  total.textContent = assessed ? overall : report ? "Not assessed" : "—";
  total.setAttribute("aria-label", assessed ? `${overall} out of 100` : report ? "Not assessed" : "No score yet");
  if (assessed) total.append(element("small", "", "/ 100"));

  const assessedCount = Object.keys(categories).filter((key) => isScore(report?.scores[key])).length;
  byId("score-summary").textContent = report
    ? `${assessedCount} of ${Object.keys(categories).length} categories assessed`
    : "Run an audit to see how the problem scores.";

  const rows = Object.entries(categories).map(([key, label]) => {
    const score = report?.scores[key];
    const track = element("span", "score-track");
    track.setAttribute("aria-hidden", "true");
    if (isScore(score)) {
      const fill = element("span", "score-fill");
      fill.style.width = `${score}%`;
      track.append(fill);
    }

    const value = element("dd", "score-value", isScore(score) ? `${score} / 100` : report ? "Not assessed" : "—");
    value.prepend(track);
    const row = element("div", "score-row");
    row.append(element("dt", "", label), value);
    return row;
  });
  byId("category-scores").replaceChildren(...rows);
}

function textList(items) {
  return items.filter((item) => typeof item === "string" && item.trim()).map((item) => element("li", "", item));
}

function renderDifficulty() {
  const target = byId("difficulty-content");
  const difficulty = report?.difficulty;
  if (!difficulty) {
    target.replaceChildren(element("p", "muted", "Available after an audit."));
    return;
  }

  const line = element("div", "difficulty-line");
  line.append(element("strong", "", difficulty.label || "Not assessed"));
  if (Number.isFinite(difficulty.rating_min) && Number.isFinite(difficulty.rating_max)) {
    line.append(element("span", "difficulty-range", `${difficulty.rating_min}–${difficulty.rating_max}`));
  }
  if (difficulty.confidence) line.append(element("span", "status-tag", `Confidence: ${difficulty.confidence}`));
  target.replaceChildren(line);

  const reasons = Array.isArray(difficulty.reasoning) ? textList(difficulty.reasoning) : [];
  if (reasons.length) {
    const list = element("ul", "detail-list");
    list.setAttribute("aria-label", "Difficulty reasoning");
    list.append(...reasons);
    target.append(list);
  }
}

function statusTag(value, fallback, allowed) {
  const tone = allowed.includes(value) ? value : fallback;
  const label = tone.charAt(0).toUpperCase() + tone.slice(1);
  const tag = element("span", "status-tag", label);
  tag.dataset.tone = tone;
  return tag;
}

function issueCard(issue) {
  const card = element("article", "issue");
  const meta = element("div", "issue-meta");
  meta.append(statusTag(issue.severity, "unknown", ["high", "medium", "low"]), element("span", "muted", issue.category || "Uncategorized"));

  const details = element("dl", "issue-details");
  for (const [label, text] of [["Evidence", issue.evidence], ["Recommendation", issue.recommendation]]) {
    const pair = element("div");
    pair.append(element("dt", "", label), element("dd", "", text || "Not provided."));
    details.append(pair);
  }

  card.append(meta, element("h4", "", issue.title || "Untitled finding"), details);
  return card;
}

function renderIssues() {
  const target = byId("issues");
  const summary = byId("findings-summary");
  if (!report) {
    summary.textContent = "No audit has been run.";
    target.replaceChildren(element("p", "empty-message", "Run an audit to review findings and supporting evidence."));
    return;
  }

  const issues = report.issues.filter((issue) => issue && typeof issue === "object");
  const visible = issues.filter((issue) => severityFilter.value === "all" || issue.severity === severityFilter.value);
  const noun = issues.length === 1 ? "finding" : "findings";
  summary.textContent = severityFilter.value === "all"
    ? `${issues.length} ${noun} in this report`
    : `${visible.length} of ${issues.length} ${noun} shown`;
  if (visible.length) {
    target.replaceChildren(...visible.map(issueCard));
  } else {
    const message = issues.length ? "No findings match this severity." : "This report contains no findings.";
    target.replaceChildren(element("p", "empty-message", message));
  }
}

function renderChecks() {
  const target = byId("checks");
  const checks = report?.checks.filter((check) => check && typeof check === "object") || [];
  if (!checks.length) {
    target.replaceChildren(element("p", "muted", report ? "This report contains no check results." : "Check results will appear here."));
    return;
  }

  const list = element("ul", "check-list");
  for (const check of checks) {
    const item = element("li", "check");
    item.append(
      element("strong", "", check.name || "Unnamed check"),
      statusTag(check.status, "unverified", ["pass", "fail", "unverified"]),
      element("p", "muted", check.detail || "No detail provided."),
    );
    list.append(item);
  }
  target.replaceChildren(list);
}

function renderReport() {
  updateReportState();
  renderScores();
  renderDifficulty();
  renderIssues();
  renderChecks();
  const limitations = report ? textList(report.limitations) : [];
  byId("limitations").replaceChildren(...limitations);
  byId("limitations-section").hidden = !limitations.length;
  severityFilter.disabled = !report?.issues.length;
  copyButton.disabled = !report;
  exportButton.disabled = !report;
}

function copyWithSelection(text) {
  const field = element("textarea");
  field.value = text;
  field.readOnly = true;
  field.style.position = "fixed";
  field.style.left = "-10000px";
  const active = document.activeElement;
  document.body.append(field);
  try {
    field.select();
    if (!document.execCommand("copy")) throw new Error("Clipboard unavailable.");
  } finally {
    field.remove();
    active?.focus({ preventScroll: true });
  }
}

copyButton.addEventListener("click", async () => {
  if (!report) return;
  const text = JSON.stringify(report, null, 2);
  try {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      copyWithSelection(text);
    }
    setStatus("report-status", `${mockMode ? "Mock report" : "Report"} copied as JSON.`);
  } catch {
    setStatus("report-status", "The browser blocked clipboard access. Use Export JSON to save the report.", "error");
  }
});

exportButton.addEventListener("click", () => {
  if (!report) return;
  const title = auditedTitle.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 64);
  const name = title || "problem";
  const url = URL.createObjectURL(new Blob([`${JSON.stringify(report, null, 2)}\n`], { type: "application/json" }));
  const link = element("a");
  link.href = url;
  link.download = `${name}-${mockMode ? "mock-" : ""}audit.json`;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  setStatus("report-status", `Download requested for ${link.download}.`);
});

severityFilter.addEventListener("change", renderIssues);
byId("mock-notice").hidden = !mockMode;
renderReport();
