"""Each category scores the rounded percentage of passed applicable checks.
Every applicable check has equal weight. Unknowns are excluded, empty sets score None.
"""
import re

NUMBER = r"-?[0-9]{1,18}(?:\^(?:[0-9]|1[0-8]))?"
VAR = r"[a-zA-Z]\w*(?:\[\w+\])?"
CHAIN = re.compile(fr"({NUMBER}) *(<=|<|>=|>) *({VAR}) *(<=|<|>=|>) *({NUMBER})")
INTEGER = re.compile(r"[+-]?[0-9]{1,64}")


def number(s):
    base, _, power = s.partition("^")
    return (-1 if base.startswith("-") else 1) * abs(int(base)) ** int(power or 1)


def intervals(text):
    """Parse standalone inequalities, avoiding partial matches inside formulas."""
    for part in re.split(r"[,;\n]", text.replace("≤", "<=").replace("≥", ">=")):
        part = " ".join(part.split()).rstrip(".")
        part = re.sub(r" for every 1 <= i <= n$", "", part)
        match = CHAIN.fullmatch(part)
        if match:
            a, left, var, right, b = match.groups()
            if left[0] != right[0]:
                continue
            if left.startswith(">"):
                a, b, left, right = b, a, right, left
            # After ordering endpoints, either strict operator excludes its endpoint.
            yield var, number(a) + (len(left) == 1), number(b) - (len(right) == 1), part
            continue
        match = re.fullmatch(fr"({VAR}) *(<=|<|>=|>) *({NUMBER})", part)
        if match:
            var, op, val = match.groups()
            if op.startswith("<"):
                yield var, None, number(val) - (op == "<"), part
            else:
                yield var, number(val) + (op == ">"), None, part



def partition_result(statement, fmt, out, raw, answer):
    """Recognize only the documented partition objectives and input layouts."""
    task, layout, output = (" ".join(x.lower().split()) for x in (statement, fmt, out))
    first = task.endswith("if multiple cuts attain the same minimum, choose the smallest cut index.")
    prefix = ("a row of lantern controllers reports a signed load adjustment for each position. "
              "place a cut between two neighboring controllers to split the row into two nonempty parts. "
              "minimize the absolute difference between the sums of the two parts.")
    split = task in (prefix, prefix + " if multiple cuts attain the same minimum, choose the smallest cut index.")
    relay = task == ("a relay must process n queued telemetry batches in their original order. "
                     "split the queue into at most k nonempty contiguous blocks. each block is assigned to one relay window, "
                     "and its processing time is the sum of the durations of its batches. find the smallest possible value "
                     "of the maximum block processing time.")
    if split:
        if not re.fullmatch(r"the first line contains (?:an integer )?n, the length of the array\. the second line contains n signed integers a_1, \.\.\., a_n in their original order\.", layout):
            return None
        if output not in ("print the cut index (the number of controllers in the left part), then the minimum absolute difference.",
                          "print two integers c and d. here c is the number of controllers in the left part and d is the minimum absolute difference. if there is a tie, print the smallest such c."):
            return None
        first = first or "smallest" in output
    elif not (relay and layout == "the first line contains n and k. the second line contains the array of batch durations a_1, ..., a_n."
              and output == "print one integer: the minimum possible maximum block processing time."):
        return None
    if not raw or not answer or len(raw.splitlines()) != 2:
        return None
    head, row = [line.split() for line in raw.splitlines()]
    result = answer.split()
    if any(len(t) > 64 for t in head + row + result):
        return None
    if (len(head) != (1 if split else 2) or len(result) != (2 if split else 1)
            or not all(map(INTEGER.fullmatch, head + row + result)) or int(head[0]) != len(row)):
        return False, "Sample token counts or integer formats disagree with the declared layout."
    a = list(map(int, row))
    if split:
        if len(a) < 2:
            return False, "Two nonempty parts require at least two entries."
        c, d = map(int, result)
        total, running = sum(a), 0
        best = None
        for i, value in enumerate(a[:-1], 1):
            running += value
            candidate = (abs(total - 2 * running), i)
            if best is None or candidate < best:
                best = candidate
        diff, index = best
        ok = (0 < c < len(a) and abs(total - 2 * sum(a[:c])) == d == diff
              and (not first or c == index))
        return ok, f"Earliest optimal cut {index}, minimum difference {diff}. Submitted {c} {d}."
    k = int(head[1])
    if not 1 <= k <= len(a) or min(a) < 0:
        return None
    # Greedy longest blocks minimize the block count for a fixed nonnegative cap.
    low, high = max(a), sum(a)
    while low < high:
        cap = (low + high) // 2
        blocks, load = 1, 0
        for value in a:
            if load + value > cap:
                blocks += 1
                load = 0
            load += value
        if blocks <= k:
            high = cap
        else:
            low = cap + 1
    return int(answer) == low, f"Minimum maximum block sum for at most {k} blocks is {low}. Submitted {answer}."


def audit_problem(data: dict) -> dict:
    issues, checks = [], []
    marks = dict(clarity=[], constraints=[], samples=[])

    def check(group, name, ok, detail, advice="", severity="medium"):
        status = "unverified" if ok is None else ("pass" if ok else "fail")
        checks.append(dict(name=name, status=status, detail=detail))
        if ok is not None:
            marks[group].append(bool(ok))
            if not ok:
                issues.append(dict(severity=severity, category=group.capitalize(),
                                   title=name, evidence=detail, recommendation=advice))

    def get(key):
        return data.get(key, "").strip()

    statement = get("statement")
    fmt, out = get("input_format"), get("output_format")
    raw, answer = get("sample_input"), get("sample_output")
    bounds = get("constraints")
    for key in ("title", "statement", "input_format", "output_format", "sample_input", "sample_output"):
        group = "samples" if key.startswith("sample") else "clarity"
        label = key.replace("_", " ")
        check(group, label.capitalize() + " present", bool(get(key)),
              f"{key} is populated." if get(key) else f"{key} is empty.",
              f"Provide the {label}.", "low" if key == "title" else "high")
    check("clarity", "Possible incomplete task", len(statement.split()) >= 5,
          f"Statement has {len(statement.split())} words.", "Describe the given data and requested result.")

    ranges = list(intervals(bounds))
    numeric = bool(re.search(r"[0-9]", bounds))
    check("constraints", "Numerical bounds", True if ranges else (None if numeric else False),
          f"Parsed {len(ranges)} inequalities." if ranges else
          ("Unsupported notation: " + bounds[:120] if numeric else "No digits in constraints."),
          "Specify limits such as 1 <= n <= 10^5.", "high")
    # Intersect separate inequalities for the same case-sensitive variable.
    lower, upper = {}, {}
    for var, lo, hi, _ in ranges:
        if lo is not None:
            lower[var] = max(lo, lower.get(var, lo))
        if hi is not None:
            upper[var] = min(hi, upper.get(var, hi))
    paired = lower.keys() & upper.keys()
    bad = {v for v in paired if lower[v] > upper[v]}
    evidence = [s for v, _, _, s in ranges if v in bad]
    check("constraints", "Integer range consistency", not bad if paired else None,
          "; ".join(evidence[:4]) or ("Parsed integer ranges overlap." if paired else "No paired limits."),
        "Correct the endpoints so at least one integer is allowed.", "high")
    names = set(re.findall(r"\b[a-zA-Z]\w*\b", statement + " " + fmt))
    variables = {re.split(r"[_\[]", v)[0] for v, *_ in ranges}
    names.update(name.split("_")[0] for name in list(names) if "_" in name)
    missing = sorted(variables - names)
    check("clarity", "Possible undefined variables", not missing if variables else None,
          "Only in constraints: " + ", ".join(missing[:6]) if missing else
          "Only parsed variable names are compared with statement and input.",
          "Define each variable and use consistent capitalization.")

    alg = re.sub(r"\s", "", get("intended_algorithm").lower()).replace("²", "^2").replace("³", "^3")
    degree = re.fullmatch(r"(?:.*?:)?o\(n\^([23])\)", alg)
    limits = [h for v, h in upper.items() if v.lower() == "n" and v not in bad]
    risk = degree and len(limits) == 1 and limits[0] > 0 and limits[0] ** int(degree[1]) > 10**8
    check("constraints", "Possible runtime risk", False if risk else None,
          f"n={limits[0]} gives n^{degree[1]} above 10^8, a rough growth threshold." if risk
          else "Runtime not established from declared complexity and bounds.",
          "Benchmark the largest case or reduce the complexity.")

    count = bool(re.fullmatch(
        r"(?:the )?first line contains (?:an integer )?n[.]? (?:the )?(?:second|next) line contains n integers[.]?",
        " ".join(fmt.lower().split())))
    single = bool(re.fullmatch(r"(?:(?:print|output|return)\s+)?(?:a |an )?(?:single |one )?integer[.]?", out, re.I))
    tokens = raw.split()
    ints = bool(tokens and all(map(INTEGER.fullmatch, tokens)))
    n = int(tokens[0]) if ints else -1
    lines = raw.splitlines()
    valid = (count and ints and n == len(tokens) - 1 and len(lines) == 2
             and len(lines[0].split()) == 1 and len(lines[1].split()) == n)
    oversized = any(len(t.lstrip("+-")) > 64 for t in tokens)
    check("samples", "Possible array format mismatch", valid if count and raw and not oversized else None,
          "Values over 64 digits are unsupported." if count and oversized else
          f"First token {tokens[0][:40]}, followed by {len(tokens)-1} tokens across {len(lines)} total lines."
          if count and raw else "No supported count-prefixed sample.",
          "Put n alone on line one and exactly n integers on line two.")
    size = re.search(r"\b[nN]\b", fmt) if count else None
    if size and valid:
        key = size[0]
        lo, hi = lower.get(key), upper.get(key)
        if key not in bad and (lo is not None or hi is not None):
            check("samples", "Sample size within bounds",
                  (lo is None or n >= lo) and (hi is None or n <= hi),
                  f"Sample {key}={n}. Constraints include " +
                  ", ".join(s for v, _, _, s in ranges if v == key)[:160],
                  "Choose a sample size within the declared limits.", "high")
    scalar = bool(INTEGER.fullmatch(answer))
    check("samples", "Single integer output", bool(re.fullmatch(r"[+-]?[0-9]+", answer)) if single and answer else None,
          f"Expected one integer, received {answer[:80]}" if single and answer else "Output shape unverified.",
          "Match the declared output format.")
    task = re.fullmatch(
        r"(?:given an array(?: [a-z])? of n integers[,.:]?\s+)?(?:find|print|calculate|compute|return) "
        r"(?:the )?(sum|maximum)(?: value| element)? (?:of|in) (?:all )?(?:the )?"
        r"(?:array(?: elements)?|elements(?: in the array)?|n integers|integers)[.!]?",
        " ".join(statement.lower().split()))
    expected = None
    lines = raw.splitlines()
    if task and valid and single and scalar and n > 0:
        values = list(map(int, tokens[1:]))
        expected = (sum if task[1] == "sum" else max)(values)
    computed = partition_result(statement, fmt, out, raw, answer)
    if task and expected is not None:
        computed = int(answer) == expected, f"Computed {task[1]} = {expected}, sample gives {answer}."
    ok, detail = computed or (None, "Task or format outside supported array and partition patterns.")
    check("samples", "Computed sample result", ok, detail,
          "Recalculate the sample and correct the input or output.", "high")
    claim = re.fullmatch(r"(?:the )?(?:answer|output|result) (?:is |equals )?([+-]?[0-9]{1,64})[.]?",
                         get("sample_explanation"), re.I)
    check("samples", "Explanation agreement", int(claim[1]) == int(answer) if claim and scalar else None,
          f"Explanation states {claim[1]}, output is {answer}." if claim and scalar
          else "No directly comparable single answer claim.", "Align the explanation and output.")
    scores = {k: round(100 * sum(v) / len(v)) if v else None for k, v in marks.items()}
    return dict(scores=scores, issues=issues, checks=checks)
