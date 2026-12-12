"""Heuristic problem-setter checks. Submitted reference code is never run."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Concept:
    name: str
    pattern: str
    rating: int
    rationale: str


_DIRECT_ARITHMETIC = (
    r"\b(?:add|subtract|multiply|divide) (?:the )?(?:two )?(?:integers|numbers|values)\b|"
    r"\b(?:compute|print|return|find) (?:the )?(?:sum|difference|product|quotient) of (?:the )?two (?:integers|numbers)\b"
)
_CONCEPTS = (
    Concept("arithmetic", r"\barithmetic\b|\b(?:using|compute|apply) (?:a |the )?(?:closed.form )?formula\b|" + _DIRECT_ARITHMETIC,
            850, "A direct calculation usually takes few steps to derive and implement."),
    Concept("array scan", r"\b(?:linear|single|one.pass) (?:scan|traversal|pass)\b|\b(?:scan|iterate (?:over|through)|loop (?:over|through)|traverse|sum) (?:the |each |an )?(?:array|list|sequence)\b",
            900, "A scan generally needs a loop and a small amount of state."),
    Concept("sorting", r"\bsorting\b|\bsort (?:the|all|each|by|\w+ in)\b",
            1050, "Sorting requires identifying an order that makes the remaining work easier."),
    Concept("prefix sums", r"\bprefix (?:sum|sums|totals?)\b|\brunning (?:sum|total)\b",
            1200, "Prefix sums require relating a running total to a split or range query."),
    Concept("greedy", r"\bgreedy\b|\bgreedily\b",
            1400, "A greedy choice needs a reason it preserves an optimal answer."),
    Concept("binary search", r"\bbinary[ -]search(?:ing)?\b|\bbisect(?:ion)?\b",
            1400, "Binary search needs valid bounds and a monotone comparison or predicate."),
    Concept("graph traversal", r"\b(?:bfs|dfs|breadth.first search|depth.first search|graph traversal)\b",
            1400, "Traversal needs state for visited vertices and a correct treatment of components."),
    Concept("shortest paths", r"\b(?:dijkstra(?:'s)?|bellman.ford|floyd.warshall|shortest.path algorithm)\b",
            1650, "Shortest-path algorithms require a graph model and assumptions about edge weights."),
    Concept("dynamic programming", r"\bdynamic programming\b|\bdp\b|\bmemoiz\w+\b",
            1650, "Dynamic programming requires choosing states, transitions, and an evaluation order."),
    Concept("segment tree", r"\bsegment trees?\b",
            1900, "A segment tree requires choosing a merge operation and implementing range boundaries."),
)

_WORD = re.compile(r"\b\w+\b")
_CLAUSES = re.compile(r"[!?;\n]+|\.(?=\s|$)|\s+\b(?:but|however)\b[:,]?\s+")
_ACTION = re.compile(r"\b(?:apply|build|compute|expand|maintain|perform|run|scan|split|update|use|using)\b")
_OPERATIONS = re.compile(r"\b(?:array|candidates?|capacity|graph|intervals?|limits?|queries|ranges?|states?|values?)\b")
_PROOF = re.compile(
    r"\b(?:invariant|induction|exchange argument|contradiction|if and only if|cannot improve|"
    r"(?:optimal|correct|feasible) because)\b"
)
_PROOF_CANDIDATES = re.compile(r"\b(?:every|all|each) (?:valid |possible |legal |nonempty )?"
                               r"(?:cuts?|splits?|solutions?|partitions?|positions?|candidates?|states?)\b")
_PROOF_LINK = re.compile(r"\b(?:because|exactly|so|therefore|thus|hence|ensures?|implies?|guarantees?)\b")
_GUIDANCE = re.compile(
    r"\b(?:initializ\w*|base cases?|midpoint|inclusive|exclusive|sentinel|index(?:ing)?|"
    r"0-based|1-based|64-bit|use (?:an? )?(?:stack|queue|long long)|"
    r"update (?:only|when|if)|tie.break\w*|off.by.one)\b"
)
_ASSUMPTION = re.compile(
    r"\b(?:assume|suppose|requires?|rel(?:y|ies) on)(?: that)?\b|\bwithout loss of generality\b"
)
_TIME = re.compile(r"\b(?:running\s*time|time\s+complexity|time)\b|\b(?:runs? in|takes)\b")
_SPACE = re.compile(r"\b(?:space|memory)\b")
_BIG_O = re.compile(r"\bo\s*\(\s*[^)\n]+\)")
_ARRAY = re.compile(r"\b(?:arrays?|sequences?|permutations?|n (?:signed |positive |non[ -]?negative )?integers)\b|\b(?:a_\{?i\}?|a\[\s*i\s*\])(?!\w)")
_GRAPH = re.compile(
    r"\b(?:graph|tree|network) (?:has|of|with|contains|consists)|\b(?:vertices|nodes) and (?:\w+ )?edges\b|"
    r"\b(?:directed|undirected|connected|disconnected|weighted|unweighted) graph\b|\b(?:a|the) graph\b"
)
_CONNECTED = re.compile(
    r"\b(?:a|an|the) (?:\w+ ){0,2}connected (?:undirected |directed )?graph\b|"
    r"\bgraph (?:is|must be|will be|is guaranteed to be) (?:strongly )?connected\b|"
    r"\b(?:a|the) (?:rooted |unrooted |weighted )?tree\b|\bguaranteed to be (?:strongly )?connected\b"
)
_DISTINCT = re.compile(
    r"\b(?:distinct|unique|pairwise distinct) (?:values|elements|integers|numbers)\b|"
    r"\b(?:values|elements|integers|numbers) (?:are|must be|are all) (?:pairwise )?(?:distinct|unique)\b|"
    r"\b(?:no (?:duplicate|repeated) (?:values|elements)|permutation of)\b"
)
_VALUE_WORDS = r"(?:values|elements|integers|numbers|weights|durations)"
_NONNEGATIVE = re.compile(rf"\bnon[ -]?negative {_VALUE_WORDS}\b|\b{_VALUE_WORDS} (?:are|must be) non[ -]?negative\b")
_POSITIVE = re.compile(rf"\b(?:strictly )?positive {_VALUE_WORDS}\b|\b{_VALUE_WORDS} (?:are|must be) (?:strictly )?positive\b")
_SIGNED = re.compile(r"\bnegative values (?:are allowed|are permitted|may occur)\b|\bcan be negative\b")
_ZERO_ALLOWED = re.compile(r"\b(?:zero|0) (?:values? )?(?:is|are) (?:allowed|permitted)\b")
_ZERO_EXCLUDED = re.compile(r"\b(?:non[ -]?zero|non[ -]?zero-valued) (?:values|elements|integers|numbers|weights)\b|\bzero is (?:excluded|forbidden)\b")
_STRICT_ORDER = re.compile(r"\bstrictly (?:increasing|decreasing|ascending|descending)\b")
_INPUT_ORDER = re.compile(
    r"\b(?:array|list|sequence|values|elements)(?: of \w+){0,2} "
    r"(?:is|are|must be|will be|is already|are given in) (?:already |strictly )?"
    r"(?:sorted|ascending|descending|increasing|decreasing|non[ -]?decreasing|non[ -]?increasing)\b"
)
_SUM = re.compile(r"\b(?:sum|sums|running total|total (?:cost|weight|load|time|duration))\b")
_PRODUCT = re.compile(r"\b(?:product|multiply)\b")
_NUMBER = r"[+-]?[ \t]*(?:\d{1,3}(?:,\d{3})+|\d[\d_]*)(?:[ \t]*(?:\^[ \t]*\d+|e\+?\d+))?"
_SIZE = r"(?<!\w)n(?![\w\[])"
_VALUE = r"(?<!\w)(?:a(?:_\{?i\}?|\[\s*i\s*\]|i)|(?:arr|values?)\[\s*i\s*\])(?!\w)"


def _check(name, status, detail):
    return {"name": name, "status": status, "detail": detail}


def _issue(severity, category, title, evidence, recommendation):
    return {"severity": severity, "category": category, "title": title,
            "evidence": evidence, "recommendation": recommendation}


def _clauses(text):
    return [part.strip() for part in _CLAUSES.split(text) if part.strip()]


def _snippet(text):
    normalized = " ".join(text.split())
    return normalized if len(normalized) <= 160 else normalized[:157] + "..."


def _normalize_bounds(text):
    superscripts = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    text = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda match: "^" + match[0].translate(superscripts), text)
    return text.replace("≤", "<=").replace("≥", ">=").replace("−", "-")


def _integer(token):
    token = re.sub(r"[\s,_]", "", token)
    base, separator, exponent = re.split(r"([\^e])", token) if re.search(r"[\^e]", token) else (token, "", "0")
    if len(base) > 24 or len(exponent) > 2 or int(exponent) > 24:
        return None
    if separator == "^":
        return (-1 if base.startswith("-") else 1) * abs(int(base)) ** int(exponent)
    return int(base) * 10 ** int(exponent)


def _bounds(text, variable):
    """Intersect recognized literal bounds for an integer problem variable."""
    lower, upper = [], []
    text = _normalize_bounds(text)
    number = rf"({_NUMBER})(?![\w^*/]|\.\d|[ \t]*[+*/^×-])"
    operator = r"(<=|>=|<|>|=(?!=))"
    for pattern, reversed_order in (
        (rf"{variable}\s*{operator}\s*{number}", False),
        (rf"(?<![\w.,^*/+-]){number}\s*{operator}\s*{variable}", True),
    ):
        for match in re.finditer(pattern, text):
            op, token = match.groups()
            if reversed_order:
                token, op = op, token.translate(str.maketrans("<>", "><"))
            value = _integer(token)
            if value is None:
                continue
            if op in {">=", ">", "="}:
                lower.append(value + (op == ">"))
            if op in {"<=", "<", "="}:
                upper.append(value - (op == "<"))
    for match in re.finditer(rf"{variable}\s*(?:in\b|∈)\s*\[\s*({_NUMBER})\s*,\s*({_NUMBER})\s*\]", text):
        lo, hi = map(_integer, match.groups())
        if lo is not None and hi is not None:
            lower.append(lo)
            upper.append(hi)
    lo, hi = max(lower, default=None), min(upper, default=None)
    return (None, None) if lo is not None and hi is not None and lo > hi else (lo, hi)


def _input_bounds(data, variable):
    """Prefer dedicated fields. Use a statement range only when both bounds are explicit."""
    domain = data["constraints"] + "\n" + data["input_format"]
    lower, upper = _bounds(domain, variable)
    if lower is not None and upper is not None:
        return lower, upper
    for clause in _clauses(data["statement"]):
        if re.search(r"\b(?:example|if|suppose|when)\b", clause):
            continue
        lo, hi = _bounds(clause, variable)
        if lo is None or hi is None or lo == hi:
            continue
        combined_lo = lower if lower is not None else lo
        combined_hi = upper if upper is not None else hi
        if combined_lo <= combined_hi:
            return combined_lo, combined_hi
    return lower, upper


def _negated_before(clause, start):
    before = clause[max(0, start - 55):start]
    return bool(re.search(
        r"\b(?:no|never|without|instead of|rather than|avoid(?:ing|s)?|skip(?:s|ping)?|does not|do not|not)"
        r"\s+(?:\w+[ -]+){0,3}$", before
    ))


def _has_affirmative_match(pattern, text):
    return any(not _negated_before(clause, match.start())
               for clause in _clauses(text) for match in pattern.finditer(clause))


def _concept_evidence(text, *, declared=False):
    evidence = {}
    for clause in _clauses(text):
        for concept in _CONCEPTS:
            match = re.search(concept.pattern, clause)
            if match is None or _negated_before(clause, match.start()):
                continue
            if declared or (_ACTION.search(clause) and _OPERATIONS.search(clause)):
                evidence.setdefault(concept.name, clause)
    return evidence


def _solution_steps(editorial):
    return any(_ACTION.search(part) and len(_WORD.findall(part)) >= 7 for part in _clauses(editorial))


def _correctness_argument(editorial):
    return any(len(_WORD.findall(part)) >= 8 and (
        _PROOF.search(part) or (_PROOF_CANDIDATES.search(part) and _PROOF_LINK.search(part))
    ) for part in _clauses(editorial))


_FOUNDATIONAL_CONCEPTS = {"arithmetic", "array scan"}


def _algorithm_conflict(declaration, explanation):
    intended = declaration.keys() - _FOUNDATIONAL_CONCEPTS
    described = explanation.keys() - _FOUNDATIONAL_CONCEPTS
    return bool(intended and described and intended.isdisjoint(described))


def _difficulty(data, size, declaration, explanation):
    reason = ["Heuristic estimate for setter review. The rating scale is approximate and unofficial."]
    concepts = declaration | explanation
    statement_evidence = {}
    if not concepts:
        for clause in _clauses(data["statement"]):
            if _ARRAY.search(clause) or re.search(r"\b(?:after|before|unless|subject to|exactly|at most|at least)\b", clause):
                continue
            match = re.search(_DIRECT_ARITHMETIC, clause)
            if match and "two" in match[0] and not _negated_before(clause, match.start()):
                statement_evidence["arithmetic"] = clause
                concepts.update(statement_evidence)
                break
    if not concepts:
        reason.append("Insufficient algorithmic evidence. Input bounds and data types alone do not establish the solution technique.")
        return {"label": "Unknown", "rating_min": None, "rating_max": None,
                "reasoning": reason, "confidence": "low"}

    recognized = [concept for concept in _CONCEPTS if concept.name in concepts]
    strongest = max(recognized, key=lambda concept: concept.rating)
    rating = strongest.rating
    for concept in recognized:
        sources = [source for source, evidence in (("algorithm declaration", declaration), ("editorial", explanation),
                                                   ("statement", statement_evidence)) if concept.name in evidence]
        verb = "indicates" if len(sources) == 1 else "indicate"
        reason.append(f"The {' and '.join(sources)} {verb} {concept.name}. {concept.rationale} "
                      f"Recognized wording includes “{_snippet(concepts[concept.name])}”.")

    conflict = _algorithm_conflict(declaration, explanation)
    combined = [concept.name for concept in recognized if concept.name not in _FOUNDATIONAL_CONCEPTS]
    if conflict:
        reason.append("The declaration and editorial describe different techniques. The estimate uses the more demanding technique as a provisional starting point.")
    elif len(combined) > 1:
        increase = min(250, 125 * (len(combined) - 1))
        rating += increase
        reason.append(f"Combining {', '.join(combined)} adds {increase} heuristic points for coordinating multiple techniques.")
    solution_text = data["editorial"] + " " + data["intended_algorithm"]
    if "binary search" in concepts and re.search(r"\b(?:feasib\w*|monoton\w*|search (?:on|over) (?:the )?answer)\b", solution_text):
        rating += 150
        reason.append("Searching over candidate answers adds reasoning about why feasibility changes monotonically.")
    if "segment tree" in concepts and re.search(r"\blazy propagation\b", solution_text):
        rating += 200
        reason.append("Lazy propagation adds implementation work for combining and pushing deferred updates.")
    if size[1] is not None:
        reason.append(f"A declared maximum of n = {size[1]:,} informs performance expectations. It corroborates context without assigning points by itself.")
    else:
        reason.append("A numeric maximum for n was unavailable, so the performance demands are uncertain.")

    corroborated = strongest.name in declaration and strongest.name in explanation
    has_steps = _solution_steps(data["editorial"])
    confidence = "low"
    if corroborated and has_steps and size[1] is not None and _correctness_argument(data["editorial"]):
        confidence = "high"
    elif not conflict and has_steps and (corroborated or size[1] is not None):
        confidence = "medium"
    reason.append(f"Confidence is {confidence}, based on agreement between the algorithm declaration and editorial, concrete steps, reasoning cues, and a numeric maximum for n.")
    width = {"low": 300, "medium": 225, "high": 150}[confidence]
    label = "Easy" if rating < 1300 else "Medium" if rating < 1800 else "Hard"
    return {"label": label, "rating_min": max(800, (rating - width) // 100 * 100),
            "rating_max": (rating + width + 99) // 100 * 100, "reasoning": reason,
            "confidence": confidence}


def _complexity(editorial):
    """Look for Big-O bounds tied to time and space labels in the same clause."""
    found = set()
    for clause in _clauses(editorial):
        matches = [(match, kind) for kind, pattern in (("time", _TIME), ("space", _SPACE))
                   for match in pattern.finditer(clause)]
        for bound in _BIG_O.finditer(clause):
            distances = [(max(bound.start() - label.end(), label.start() - bound.end()), kind)
                         for label, kind in matches]
            if distances and min(distances)[0] < 35:
                found.add(min(distances)[1])
    return found


def _editorial(data, declaration, explanation, values, checks, issues):
    editorial = data["editorial"]
    if not editorial:
        checks.append(_check("Editorial presence", "fail", "The editorial field is empty."))
        issues.append(_issue("high", "Editorial", "Missing editorial", "No editorial text was supplied.",
                             "Add solution steps, a correctness argument, time and space complexity, and any implementation details."))
        return 0

    checks.append(_check("Editorial presence", "pass", "Editorial text was supplied."))
    weight_earned = weight_available = 0

    def assess(name, weight, present, found, missing, recommendation):
        nonlocal weight_earned, weight_available
        weight_available += weight
        if present:
            weight_earned += weight
        else:
            severity = "high" if name == "Solution explanation" else "medium"
            issues.append(_issue(severity, "Editorial", f"Missing or unclear {name.lower()}",
                                 missing, recommendation))
        checks.append(_check(name, "pass" if present else "fail", found if present else missing))

    proof = _correctness_argument(editorial)
    complexity = _complexity(editorial)
    assess("Solution explanation", 35, _solution_steps(editorial), "Detected concrete solution steps.",
           "No concrete sequence of algorithmic steps was recognized in the editorial.",
           "Describe what to compute, in what order, and how the answer is produced.")
    assess("Correctness justification", 25, proof,
           "Detected a correctness argument cue. This check only assesses structure.",
           "No explicit correctness argument was recognized in the editorial.",
           "Explain why each step preserves the answer and why the final answer is optimal or correct.")
    for kind in ("time", "space"):
        assess(f"{kind.capitalize()} complexity", 10, kind in complexity,
               f"Recognized a labeled Big-O bound for {kind}.",
               f"No labeled Big-O bound for {kind} was recognized in the editorial.",
               f"State the {kind} complexity and explain what each variable and dominant term represent.")
    if complexity:
        explained = any(_BIG_O.search(part) and re.search(r"\b(?:because|since|as each|per (?:step|query|element))\b", part)
                        for part in _clauses(editorial))
        assess("Complexity explanation", 10, explained, "Recognized a reason for a stated complexity bound.",
               "The editorial states complexity bounds without a recognized derivation.",
               "Explain how the number and cost of operations lead to the bounds and what counts toward auxiliary memory.")

    advanced = [concept.name for concept in _CONCEPTS if concept.rating >= 1400
                and concept.name in (declaration | explanation)]
    if advanced:
        assess("Implementation guidance", 10, bool(_GUIDANCE.search(editorial)),
               "Found an implementation cue for initialization, indexing, bounds, or another coding detail.",
               f"The solution uses {', '.join(advanced)}, but no practical implementation detail was recognized.",
               "Describe the relevant initialization, boundary handling, or update order.")

    assumptions = [part for part in _clauses(editorial) if _ASSUMPTION.search(part)
                   and not ("induction" in editorial and part.startswith(("suppose", "assume"))
                            and re.search(r"\b(?:after|for) [a-z] (?:blocks|steps|iterations|elements)\b", part))]
    if assumptions:
        problem = "\n".join(data[key] for key in ("statement", "input_format", "constraints"))
        for assumption in assumptions:
            property_patterns = (_NONNEGATIVE, _POSITIVE, _CONNECTED, _DISTINCT, _INPUT_ORDER)
            properties = [pattern for pattern in property_patterns if pattern.search(assumption)]
            linked = re.search(r"\b(?:because|since|guaranteed by|follows from|given in)\b", assumption)
            inferred = set()
            if values[0] is not None and values[0] >= 0:
                inferred.add(_NONNEGATIVE)
                if values[0] > 0:
                    inferred.add(_POSITIVE)
            if not linked and (not properties or any(pattern not in inferred and not _has_affirmative_match(pattern, problem)
                                                       for pattern in properties)):
                issues.append(_issue("medium", "Editorial", "Possible unexplained assumption",
                                     _snippet(assumption), "Link the assumption to an input guarantee or justify why it holds."))
        unresolved = any(issue["title"] == "Possible unexplained assumption" for issue in issues)
        checks.append(_check("Editorial assumptions", "unverified" if unresolved else "pass",
                             "Review the flagged assumptions against the input guarantees." if unresolved
                             else "Recognized assumptions were linked to a guarantee or given a justification."))
    else:
        checks.append(_check("Editorial assumptions", "unverified", "No explicit assumption wording was recognized."))

    if declaration and explanation:
        if _algorithm_conflict(declaration, explanation):
            intended = next(text for name, text in declaration.items() if name not in _FOUNDATIONAL_CONCEPTS)
            described = next(text for name, text in explanation.items() if name not in _FOUNDATIONAL_CONCEPTS)
            evidence = f"The declaration says “{_snippet(intended)}”. The editorial says “{_snippet(described)}”."
            issues.append(_issue("medium", "Editorial", "Possible algorithm mismatch", evidence,
                                 "Align the declared algorithm with the editorial or explain the alternative approach."))
            checks.append(_check("Algorithm alignment", "unverified", "Different techniques were recognized. Confirm whether either text omits a step or describes an alternative."))
        elif set(declaration) & set(explanation):
            matches = ", ".join(sorted(set(declaration) & set(explanation)))
            checks.append(_check("Algorithm alignment", "pass", f"Both texts mention {matches}. Full equivalence remains unverified."))
        else:
            checks.append(_check("Algorithm alignment", "unverified", "The techniques differ in specificity. Review the declared and described steps together."))
    else:
        checks.append(_check("Algorithm alignment", "unverified", "Comparable technique descriptions were unavailable in one or both fields."))

    checks.append(_check("Mathematical proof verification", "unverified",
                         "The audit checks whether a correctness argument is documented. It cannot validate that argument."))
    checks.append(_check("Editorial scoring", "pass",
                         f"Structural criteria earned {weight_earned} of {weight_available} applicable points. Solution steps weigh 35, proof cues 25, time and space 10 each, complexity explanation 10 when a bound is detected, and advanced implementation guidance 10 when applicable."))
    return round(100 * weight_earned / weight_available)


@dataclass(frozen=True)
class EdgeCase:
    name: str
    mention: str
    recommendation: str


def _edge_profile(data, size, values):
    """Suggest boundaries that are compatible with the recognized input domain."""
    domain = "\n".join(data[key] for key in ("statement", "input_format", "constraints"))
    array = bool(_ARRAY.search(domain))
    graph = bool(_GRAPH.search(domain))
    cases = []
    if array or graph or any(bound is not None for bound in size):
        for name, aliases, bound in (
            ("Minimum input size", r"min(?:imum)?|smallest|lower.bound(?:ary)?", size[0]),
            ("Maximum input size", r"max(?:imum)?|largest|upper.bound(?:ary)?", size[1]),
        ):
            mention = (rf"\b(?:{aliases})[ -](?:legal |allowed )?(?:input(?: size)?|n|size|length|vertices|nodes)\b"
                       rf"|\b(?:input size|n|length)\s*(?:at|=)\s*(?:the )?(?:{aliases})\b")
            if bound is not None:
                mention += rf"|\bn\s*=\s*(?:{bound}|{re.escape(f'{bound:,}')})(?![\d_,]|\.\d)"
            recommendation = f"Test n = {bound:,}, the declared size boundary." if bound is not None else (
                f"State the {name.lower()} explicitly, then test that boundary."
            )
            if not (name == "Maximum input size" and bound is not None and bound == size[0]):
                cases.append(EdgeCase(name, mention, recommendation))

    if array:
        lo, hi = values
        sorted_input = _INPUT_ORDER.search(domain)
        if size[1] != 1 and not (_DISTINCT.search(domain) or (sorted_input and _STRICT_ORDER.search(domain))):
            cases.append(EdgeCase("Duplicate values", r"\b(?:duplicate\w*|repeated values|all.equal|equal (?:elements|values))\b",
                                  "Test repeated values and check how the solution handles equal candidates."))
        positive = bool(_POSITIVE.search(domain))
        nonnegative = positive or bool(_NONNEGATIVE.search(domain))
        if not nonnegative and ((lo is not None and lo < 0) or (lo is None and _SIGNED.search(domain))):
            cases.append(EdgeCase("Negative values", r"\b(?:negative|signed) (?:values|inputs|numbers|cases|elements|integers)\b|\bmixed.sign\b|\ball.negative\b",
                                  "Include allowed negative values and check the effect on the answer or intermediate totals."))
        zero_in_range = lo <= 0 if lo is not None else nonnegative or _ZERO_ALLOWED.search(domain)
        if not positive and not _ZERO_EXCLUDED.search(domain) and (hi is None or hi >= 0) and zero_in_range:
            cases.append(EdgeCase("Zero values", r"\b(?:zero(?:es|s)?|all.zero)\b|\b(?:a_i|a\[i\])\s*=\s*0\b",
                                  "Include zero values and check any effects on totals, ties, or boundaries."))
        fixed_value = lo is not None and lo == hi
        if not sorted_input and not fixed_value and size[1] not in (0, 1):
            cases.extend((
                EdgeCase("Sorted input", r"(?<!reverse )(?<!reverse-)\bsorted (?:input|arrays?|sequences?|order|values)\b|\b(?:ascending|increasing) (?:input|order)\b",
                         "Test an array in ascending order."),
                EdgeCase("Reverse-sorted input", r"\breverse[ -]sorted\b|\b(?:descending|decreasing) (?:input|order)\b",
                         "Test an array in descending order."),
            ))

    if graph and not _has_affirmative_match(_CONNECTED, domain):
        cases.append(EdgeCase("Disconnected graph", r"\bdisconnected\b|\bisolated (?:vertices|nodes)\b|\bmultiple components\b",
                              "If connectivity is optional, test multiple components and an isolated vertex when allowed."))

    # Only recommend overflow tests when the stated magnitudes and operations support the risk.
    magnitude = max(abs(bound) for bound in values if bound is not None) if any(
        bound is not None for bound in values) else None
    operations = data["statement"] + " " + data["intended_algorithm"]
    sum_risk = size[1] is not None and magnitude is not None and _SUM.search(operations) and size[1] * magnitude > 2**31 - 1
    product_risk = size[1] != 1 and magnitude is not None and _PRODUCT.search(operations) and magnitude**2 > 2**31 - 1
    if array and (sum_risk or product_risk):
        cases.append(EdgeCase("Integer overflow", r"\boverflow\b|\b64.bit (?:case|stress|test)\b|\b(?:huge|large|maximum) (?:sums|totals|products)\b",
                              "Test allowed extreme values together and check that intermediate results fit the chosen integer type."))
    if re.search(r"\bat most k\b", data["statement"]) and re.search(r"\b(?:blocks|groups|segments)\b", data["statement"]):
        cases.append(EdgeCase("Partition-count extremes", r"\bk\s*=\s*1\b.*\bk\s*=\s*n\b|\bk\s*=\s*n\b.*\bk\s*=\s*1\b|\bboth k boundaries\b",
                              "Test both k = 1 and k = n if the constraints permit them."))
    return cases


_OMISSION = re.compile(r"\b(?:omit\w*|exclud\w*|skip\w*|miss(?:ing|es)?|lacks?|without|not|no)\b")
_FUTURE = re.compile(r"\b(?:plan(?:ned)? to|should|todo|to add|to test|will add|will test|proposed)\b")
_COVERAGE_CLAUSE_BREAK = re.compile(
    r",\s*(?:and\s+)?(?=(?:includes?|covers?|tests?|omits?|excludes?|skips?|no|not)\s)"
)
_INPUT_RULE_TAIL = re.compile(
    r"\s+(?:(?:values?|cases?|inputs?|numbers?|elements?)\s+)?(?:is|are)(?:\s+(?:not|also))?\s+"
    r"(?:allowed|permitted|legal|valid|possible|forbidden)\b"
)
_STRESS = EdgeCase("Performance stress", r"\bstress(?: tests?| testing)?\b|\bperformance tests?\b|\bworst.case (?:tests?|cases?|inputs?)\b",
                   "Document a performance test with a large legal input designed to exercise the slowest path.")


def _mention(case, text, *, coverage_notes=False):
    included = omitted = ""
    if coverage_notes:
        text = _COVERAGE_CLAUSE_BREAK.sub(". ", text)
    for clause in _clauses(text):
        for match in re.finditer(case.mention, clause):
            before = clause[:match.start()]
            after = clause[match.end():]
            if coverage_notes and _INPUT_RULE_TAIL.match(after):
                continue
            suffix = re.match(r"\s*(?::\s*)?(?:\w+[ -]+){0,3}(?:untested|not (?:tested|covered|included)|"
                              r"omitted|missing|excluded|planned|to be added)\b", after)
            if _OMISSION.search(before) or suffix or _FUTURE.search(before):
                omitted = omitted or clause
            else:
                included = included or clause
    return included, omitted


def _edge_documentation(data, cases, checks, issues):
    if not cases:
        checks.append(_check("Edge-case documentation", "unverified", "No input domain with a recognized edge-case profile was found."))
        return None

    documented = 0
    for case in cases:
        sources = [_mention(case, data[field])[0] for field in ("editorial", "test_coverage", "sample_explanation")]
        evidence = next((source for source in sources if source), "")
        if evidence:
            documented += 1
            checks.append(_check(f"Edge case: {case.name}", "pass", f"Documented in the supplied notes: {_snippet(evidence)}"))
        else:
            checks.append(_check(f"Edge case: {case.name}", "unverified", case.recommendation))
            issues.append(_issue("low", "Edge Cases", f"Consider {case.name.lower()}",
                                 "This relevant case was not recognized in the editorial, sample explanation, or coverage notes.",
                                 case.recommendation))
    checks.append(_check("Edge-case scoring", "pass", f"Recognized documentation for {documented} of {len(cases)} applicable edge cases. Each case has equal weight."))
    return round(100 * documented / len(cases))


def _test_coverage(data, cases, size, checks, issues):
    coverage = data["test_coverage"]
    checks.append(_check("Test suite verification", "unverified", "The input provides coverage notes only. Actual test files are unavailable for independent verification."))
    if not coverage:
        checks.append(_check("Coverage description", "unverified", "No test coverage description was provided."))
        issues.append(_issue("medium", "Test Coverage", "Missing test coverage description", "The test coverage field is empty.",
                             "List the cases exercised and describe performance stress tests where relevant."))
        return None

    candidates = list(cases)
    if (size[1] is not None and size[1] >= 1000) or (cases and re.search(_STRESS.mention, coverage)):
        candidates.append(_STRESS)
    if not candidates:
        checks.append(_check("Coverage description", "unverified", "Coverage notes exist, but a relevant checklist could not be inferred from the input domain."))
        return None

    documented = 0
    for case in candidates:
        included, omitted = _mention(case, coverage, coverage_notes=True)
        name = f"Coverage: {case.name}"
        if included and omitted:
            checks.append(_check(name, "unverified", f"The notes describe this case in conflicting or qualified terms. {case.recommendation}"))
            issues.append(_issue("medium", "Test Coverage", f"Clarify coverage of {case.name.lower()}",
                                 f"{_snippet(included)} / {_snippet(omitted)}", case.recommendation))
        elif omitted:
            checks.append(_check(name, "fail", f"The notes indicate an omission or a future test: {_snippet(omitted)}"))
            issues.append(_issue("medium", "Test Coverage", f"Documented gap for {case.name.lower()}",
                                 _snippet(omitted), case.recommendation))
        elif included:
            documented += 1
            checks.append(_check(name, "pass", f"The notes describe coverage: {_snippet(included)}"))
        else:
            checks.append(_check(name, "unverified", f"The notes do not identify this case. {case.recommendation}"))
    checks.append(_check("Test coverage scoring", "pass", f"Specific coverage was reported for {documented} of {len(candidates)} applicable cases. Each case has equal weight. The score measures the description."))
    return round(100 * documented / len(candidates))


def _unintended_risks(data, size, concepts, checks, issues):
    before = len(issues)
    problem = " ".join(data[key] for key in ("statement", "input_format", "constraints"))
    if _ARRAY.search(problem) and re.search(r"\bn\b", data["input_format"]) and size[1] is None:
        issues.append(_issue("medium", "Unintended Solutions", "Array size limit is unclear",
                             "The input format names n, but no numeric upper bound for n was recognized.",
                             "State the maximum size and benchmark a slower baseline against the intended solution."))

    scalable = {"prefix sums", "binary search", "segment tree"} & concepts.keys()
    if _ARRAY.search(problem) and scalable and size[1] is not None and 1 <= size[1] <= 100:
        issues.append(_issue("medium", "Unintended Solutions", "Possible slower alternative under small bounds",
                             f"The maximum n is {size[1]} and the intended techniques include {', '.join(sorted(scalable))}.",
                             "Try a simple baseline such as rescanning candidate ranges. Check its time against the intended limits before accepting it as a valid alternative."))

    needs_tie_rule = re.search(
        r"\b(?:index|position|cut)\b", data["output_format"]
    ) and re.search(r"\bminimi[sz]\w*|\bmaximi[sz]\w*|\b(?:optimal|smallest|largest|minimum|maximum)\b",
                    data["statement"] + " " + data["output_format"])
    tie_rule = re.search(
        r"\b(?:ties?|equally good|any (?:valid|optimal|minimum|maximum)|unique (?:answer|optimal)|"
        r"(?:smallest|largest|first|last|earliest|latest) (?:valid |optimal )?(?:index|position|cut)|"
        r"all (?:indices|positions|cuts))\b", data["statement"] + " " + data["output_format"]
    )
    if _ARRAY.search(problem) and needs_tie_rule and not tie_rule:
        issues.append(_issue("medium", "Unintended Solutions", "Possible ambiguity when optimum candidates tie",
                             _snippet(data["output_format"]),
                             "Specify which position to print in a tie, or state that any optimal position is accepted."))

    count = len(issues) - before
    detail = f"Flagged {count} potential risk(s) for setter review." if count else "No supported risk emerged from the recognized bounds and output wording."
    checks.append(_check("Unintended solution risks", "unverified", detail))


def analyze_intelligence(data: dict) -> dict:
    """Return difficulty and evidence-based checks in the integration contract schema."""
    fields = ("statement", "input_format", "output_format", "constraints", "sample_explanation",
              "intended_algorithm", "editorial", "test_coverage")
    normalized = {field: (data.get(field) or "").strip().lower() for field in fields}
    issues, checks = [], []
    if not normalized["statement"]:
        checks.append(_check("Problem context", "unverified", "A problem statement is required to assess the problem."))
        return {"scores": {"editorial": None, "edge_cases": None, "test_coverage": None},
                "difficulty": _difficulty(normalized, (None, None), {}, {}),
                "issues": issues, "checks": checks}

    size = _input_bounds(normalized, _SIZE)
    values = _input_bounds(normalized, _VALUE)
    declaration = _concept_evidence(normalized["intended_algorithm"], declared=True)
    explanation = _concept_evidence(normalized["editorial"])
    cases = _edge_profile(normalized, size, values)
    editorial = _editorial(normalized, declaration, explanation, values, checks, issues)
    edge_cases = _edge_documentation(normalized, cases, checks, issues)
    coverage = _test_coverage(normalized, cases, size, checks, issues)
    _unintended_risks(normalized, size, declaration | explanation, checks, issues)
    return {
        "scores": {"editorial": editorial, "edge_cases": edge_cases, "test_coverage": coverage},
        "difficulty": _difficulty(normalized, size, declaration, explanation),
        "issues": issues,
        "checks": checks,
    }
