#!/usr/bin/env python3
"""verify_blueprint.py - mechanical checks for project-blueprint output.

Runs the automatable checks from references/verification.md over a docs/ tree and
prints a report. It does NOT judge semantic quality (that needs reading the docs);
it clears the mechanical checks and reports ID traceability (US/FR/REQ/Q)
so the semantic pass in references/verification.md is fast.

Mechanical scope: encoding (BOM, invalid UTF-8, typographic punctuation), links
(fenced blocks skipped, titles and <angle> targets handled), plan/feature/task size
and naming, frontmatter keys, header consistency, open BLOCKING markers in core and
generated docs, UI contract metadata/sections, orphan UI contracts, PRD guardrails
and evidence, TRD Verify by and test strategy, API contract fields, glossary and ADR
structure, and US/FR/REQ/Q traceability.

Usage:
    python verify_blueprint.py [docs_dir]            # default: docs
    python verify_blueprint.py docs                  # exit 1 on any FAIL
    python verify_blueprint.py docs --questions      # print all open questions as one table
    python verify_blueprint.py docs --file PRD.md    # verify only selected Markdown files
    Repeat --file to add paths relative to the docs directory.

Exit code: 0 if no FAIL (warnings allowed), 1 if any FAIL.
"""
import argparse
import os
from pathlib import Path
import re
import sys
import urllib.parse

DESIGN_SECTION_ALIASES = {
    "## 1. Art direction and design principles": ("## 1. Design principles",),
}
DESIGN_SEC1_HEADINGS = ("## 1. Art direction and design principles",
                        "## 1. Design principles")
FEATURE_KEYS = ["feature", "status", "depends-on", "owner", "priority", "estimate", "ui"]
TASK_KEYS = ["id", "feature", "status", "depends-on", "owner", "estimate", "verify"]
UI_KEYS = ["feature", "status", "design-contract", "app-flow", "viewports", "states"]
DESIGN_SECTIONS = [
    "## 1. Art direction and design principles",
    "## 2. Authoritative sources",
    "## 3. Visual rules",
    "## 4. Component selection",
    "## 5. Interaction and accessibility",
    "## 6. Modern web guidance",
    "## 7. Project-specific anti-patterns",
    "## 8. Exception process",
    "## 9. Verification handoff",
    "## 10. Open questions",
]
UI_CONTRACT_SECTIONS = [
    "## 1. User decision",
    "## 2. Content priority",
    "## 3. Layout contract",
    "## 4. Component plan",
    "## 5. State contract",
    "## 6. Content contract",
    "## 7. Accessibility contract",
    "## 8. Acceptance criteria",
    "## 9. Required evidence",
    "## 10. References",
    "## 11. Open questions",
    "## 12. Links",
]
REQ_ID = r"REQ-[A-Z0-9]+(?:-[A-Z0-9]+)*"
REQ_REFERENCE = re.compile(r"(?<![\w-])" + REQ_ID + r"(?![\w-])")
REQ_BULLET = re.compile(r"\s*[-+*]\s+\*\*(" + REQ_ID + r")\*\*(?=\s|:|$)")
REQ_ROW = re.compile(r"\s*\|\s*(`|\*\*|)(" + REQ_ID + r")\1\s*\|")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
LINK = re.compile(r"\]\(\s*(<[^>\n]*>|[^)\n]*?)\s*\)")
LINK_TITLE = re.compile(r"\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\))\s*$")
FEATURE_NAME = re.compile(r"^implementations/\d\d-[^/]+\.md$")
TASK_NAME = re.compile(r"^implementations/tasks/[^/]+/T\d+-[^/]+\.md$")
LAST_UPDATED_CELL = re.compile(r"(?m)^\|\s*Last updated\s*\|\s*([^|\n]+?)\s*\|")
VERSION_CELL = re.compile(r"(?m)^\|\s*Version\s*\|\s*([^|\n]+?)\s*\|")
VERSION_INLINE = re.compile(r"Version\s+(v[0-9][0-9A-Za-z.\-]*)")
CORE_DOCS = {
    "PRD.md", "TRD.md", "APP_FLOW.md", "DESIGN_BRIEF.md",
    "BACKEND_SCHEMA.md", "IMPLEMENTATION_PLAN.md", "DESIGN.md",
    "GLOSSARY.md", "DISCOVERY.md",
}
BLOCKING_PREFIXES = ("implementations/", "design/patterns/", "schema/", "decisions/")
ADR_KEYS = ["id", "title", "status", "date", "deciders"]
ADR_STATUSES = {"proposed", "accepted", "rejected", "deprecated", "superseded"}
VERIFY_METHODS = {"test", "inspection", "analysis", "demonstration"}

fails = []
warns = []
reported_blocking = set()


def fail(msg):
    fails.append(msg)


def warn(msg):
    warns.append(msg)


def read_text(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig", errors="replace")
    return text, bom


def collect_md(root):
    out = []
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if fn.lower().endswith(".md"):
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


TYPOGRAPHIC_RANGES = (
    (0x2000, 0x206F),  # general punctuation: dashes, curly quotes, ellipsis, spaces
    (0x2190, 0x21FF),  # arrows
    (0x2500, 0x257F),  # box drawing
    (0x25A0, 0x25FF),  # geometric shapes
    (0x2700, 0x27BF),  # dingbats and check marks
    (0x2900, 0x297F),  # supplemental arrows
    (0x1F300, 0x1FAFF),  # emoji
)
TYPOGRAPHIC_CHARS = {
    0x00A0, 0x00AD, 0x00B7, 0x00B0, 0x00A9, 0x00AE,
    0x00D7, 0x00F7, 0x2264, 0x2265, 0x2260, 0xFE0F, 0xFFFD,
}


def is_typographic(ch):
    """True for characters that garble in a console or mimic a plain ASCII symbol.

    Deliberately a blocklist: letters and punctuation in any script (CJK commas,
    Arabic marks, accented Latin) are valid prose, so they stay allowed.
    """
    cp = ord(ch)
    if cp in TYPOGRAPHIC_CHARS:
        return True
    return any(low <= cp <= high for low, high in TYPOGRAPHIC_RANGES)


def check_encoding(root, files):
    """Reject BOM, invalid UTF-8, and typographic punctuation.

    Letters in any script are allowed: prose follows the user's language. Only
    characters that break Windows consoles or substitute plain ASCII symbols are
    rejected.
    """
    for f in files:
        text, bom = read_text(f)
        rel = os.path.relpath(f, root)
        if bom:
            fail("[BOM] %s starts with a UTF-8 BOM (save UTF-8 without BOM)" % rel)
        bad = {}
        for ch in text:
            if ord(ch) > 127 and is_typographic(ch):
                bad[ch] = bad.get(ch, 0) + 1
        if bad:
            desc = ", ".join("'%s' U+%04X x%d" % (c, ord(c), n) for c, n in list(bad.items())[:8])
            if "\ufffd" in bad:
                fail("[ENCODING] %s is not valid UTF-8 (replacement character found)" % rel)
            else:
                fail("[ENCODING] %s has typographic or symbol characters: %s" % (rel, desc))


def normalize_link_target(raw):
    """Return a local path to test, or None for external, empty, or anchor links."""
    target = raw.strip()
    if not target:
        return None
    target = LINK_TITLE.sub("", target).strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1].strip()
    if not target or target.startswith(("http://", "https://", "mailto:", "#", "//")):
        return None
    path_part = urllib.parse.unquote(target.split("#")[0]).strip()
    return path_part or None


def check_links(root, files):
    for f in files:
        text, _ = read_text(f)
        base = os.path.dirname(f)
        rel = os.path.relpath(f, root)
        for number, line in unfenced_lines(text):
            for m in LINK.finditer(line):
                target = normalize_link_target(m.group(1))
                if target is None:
                    continue
                dest = os.path.normpath(os.path.join(base, target))
                if not os.path.exists(dest):
                    fail("[LINK] %s:%d -> %s (missing target)" % (rel, number, target))


def count_lines(path):
    text, _ = read_text(path)
    return len(text.splitlines())


def is_task_path(rel):
    return "/tasks/" in rel


def is_feature_path(rel):
    return rel.startswith("implementations/") and not is_task_path(rel)


def unfenced_lines(text):
    """Yield numbered lines outside fenced code blocks."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        match = FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = None
            continue
        if match:
            fence = match[1]
            continue
        yield number, line


def parse_frontmatter(text):
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    return text[3:end]


def check_structure(root, files):
    for f in files:
        rel = os.path.relpath(f, root).replace("\\", "/")
        n = count_lines(f)
        text = read_text(f)[0]
        if rel == "IMPLEMENTATION_PLAN.md" and n > 80:
            warn("[SIZE] IMPLEMENTATION_PLAN.md is %d lines (target <= 1 page / ~80)" % n)
        if is_task_path(rel):
            if not TASK_NAME.match(rel):
                warn("[LAYOUT] task %s is not implementations/tasks/<feature>/TNN-<task>.md" % rel)
            if n > 100:
                fail("[SIZE] task %s is %d lines (>100, split it)" % (rel, n))
            fm = parse_frontmatter(text)
            if fm is None:
                fail("[FM] task %s has no frontmatter" % rel)
            else:
                missing = [k + ":" for k in TASK_KEYS if frontmatter_value(fm, k) is None]
                if missing:
                    fail("[FM] task %s missing keys: %s" % (rel, ", ".join(missing)))
                if not frontmatter_value(fm, "verify"):
                    fail("[FM] task %s has empty verify" % rel)
        elif is_feature_path(rel):
            named = FEATURE_NAME.match(rel) is not None
            if not named:
                warn("[LAYOUT] %s is not implementations/NN-<feature>.md; checked anyway" % rel)
            if n > 200:
                fail("[SIZE] feature %s is %d lines (>200, split it)" % (rel, n))
            fm = parse_frontmatter(text)
            if fm is None:
                if named:
                    fail("[FM] feature %s has no frontmatter" % rel)
                else:
                    warn("[FM] %s has no frontmatter; not reviewed as a feature spec" % rel)
            else:
                missing = [k + ":" for k in FEATURE_KEYS if frontmatter_value(fm, k) is None]
                if missing:
                    fail("[FM] feature %s missing keys: %s" % (rel, ", ".join(missing)))


def frontmatter_value(fm, key):
    """Return a top-level frontmatter scalar, or None when the key is absent."""
    if fm is None:
        return None
    match = re.search(r"(?m)^" + re.escape(key) + r"\s*:\s*(.*?)\s*$", fm)
    if not match:
        return None
    value = re.split(r"\s+#", match.group(1), maxsplit=1)[0].strip()
    if value in ("", "[]", '""', "''"):
        return ""
    return value.strip("\"'")


def resolve_docs_path(root, value):
    """Resolve a docs-root relative file path, rejecting escapes and externals."""
    if not value or value.upper() == "N/A":
        return None
    value = value.strip().strip("\"'")
    if not value or "://" in value or value.startswith(("#", "mailto:")):
        return None
    rel = Path(value.split("#")[0])
    if rel.anchor:
        return None
    root_path = Path(root).resolve()
    target = (root_path / rel).resolve()
    if target != root_path and root_path not in target.parents:
        return None
    return target


def missing_headings(text, required, aliases=None):
    aliases = aliases or {}
    lines = {line.strip() for line in text.splitlines()}
    missing = []
    for heading in required:
        accepted = (heading,) + tuple(aliases.get(heading, ()))
        if not any(alt in lines for alt in accepted):
            missing.append(heading)
    return missing


def check_open_blocking(rel, text):
    for number, line in unfenced_lines(text):
        if re.search(r"\b(?:RESOLVED|ANSWERED|CLOSED)\b", line, re.I):
            continue
        if re.search(r"\bno\s+BLOCKING\b", line, re.I):
            continue
        blocking = re.search(r"\bBLOCKING\b", line, re.I)
        open_marker = (re.search(r"\b(?:TBD|UNRESOLVED)\b", line, re.I)
                       or re.search(r"(?:\bstatus\s*[:=]\s*|\|\s*)OPEN\b", line, re.I))
        if blocking and open_marker and (rel, number) not in reported_blocking:
            reported_blocking.add((rel, number))
            fail("[BLOCKING] %s:%d has an open BLOCKING question" % (rel, number))


def is_blocking_doc(rel):
    return rel in CORE_DOCS or rel.startswith(BLOCKING_PREFIXES)


def check_blocking(root, files):
    for f in files:
        rel = os.path.relpath(f, root).replace("\\", "/")
        if is_blocking_doc(rel):
            check_open_blocking(rel, read_text(f)[0])


def header_facts(text):
    """Return (last_updated, version) from a template header table, or Nones."""
    updated = version = None
    match = LAST_UPDATED_CELL.search(text)
    if match:
        cell = match.group(1)
        inline = VERSION_INLINE.search(cell)
        if inline:
            version = inline.group(1)
        updated = re.split(r"\s+-\s+", cell)[0].strip()
    match = VERSION_CELL.search(text)
    if match:
        version = match.group(1).strip()
    return updated, version


def is_placeholder(value):
    return not value or value.startswith("<") or "<" in value


def check_headers(root, files):
    """Warn when docs from one run disagree on Last updated / Version."""
    facts = {}
    for f in files:
        rel = os.path.relpath(f, root).replace("\\", "/")
        updated, version = header_facts(read_text(f)[0])
        if updated or version:
            facts[rel] = (updated, version)
    for index, label in ((0, "Last updated"), (1, "Version")):
        values = {rel: fact[index] for rel, fact in facts.items() if not is_placeholder(fact[index])}
        distinct = sorted(set(values.values()))
        if len(distinct) > 1:
            detail = ", ".join("%s=%s" % (rel, values[rel]) for rel in sorted(values))
            warn("[HEADER] %s differs across the checked docs (%s)" % (label, detail))


def section_body(text, heading):
    match = re.search(r"(?m)^" + re.escape(heading) + r"\s*$", text)
    if not match:
        return ""
    rest = text[match.end():]
    next_heading = re.search(r"(?m)^##\s", rest)
    return rest[:next_heading.start()] if next_heading else rest


def section_match(text, pattern):
    """Body of the first heading matching a regex, or None when absent."""
    match = re.search(r"(?m)^" + pattern + r"\s*$", text, re.I)
    if not match:
        return None
    rest = text[match.end():]
    next_heading = re.search(r"(?m)^##\s", rest)
    return rest[:next_heading.start()] if next_heading else rest


def split_table_row(line):
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    return cells if cells else []


def first_table(text):
    """Return (header_cells, data_rows) for the first Markdown table, or (None, [])."""
    lines = text.splitlines()
    header = None
    rows = []
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith("|"):
            if header is not None:
                break
            continue
        cells = split_table_row(stripped)
        if header is None:
            header = cells
            continue
        if all(re.match(r"^:?-{3,}:?$", cell.replace(" ", "")) for cell in cells):
            continue
        rows.append(cells)
    return header, rows


def column_index(header, name):
    for index, cell in enumerate(header or []):
        if name.lower() in cell.lower():
            return index
    return None


def check_prd_contract(root, files):
    """Metric guardrails and evidence line for a generated PRD."""
    path = os.path.join(root, "PRD.md")
    if not os.path.isfile(path):
        return
    rel = "PRD.md"
    text = read_text(path)[0]

    metrics = section_match(text, r"##\s*3\.\s*Goals\s*&\s*success\s*metrics")
    if metrics is not None:
        header, rows = first_table(metrics)
        guard = column_index(header, "guardrail")
        if guard is None:
            fail("[PRD-GUARDRAIL] %s Sec. 3 metrics table needs a Guardrail column" % rel)
        else:
            for row in rows:
                if guard >= len(row) or not row[guard].strip():
                    fail("[PRD-GUARDRAIL] %s Sec. 3 has a metric row with no guardrail "
                         "(use none (new) when the product is new)" % rel)
                    break

    problem = section_match(text, r"##\s*2\.\s*Problem\s+statement")
    if problem is not None and "evidence" not in problem.lower():
        fail("[PRD-EVIDENCE] %s Sec. 2 needs an Evidence line (source, date, sample) "
             "or TBD with a validation plan" % rel)

    compact = section_match(text, r"##\s*Goal\s+and\s+users")
    if compact is not None:
        low = compact.lower()
        if "evidence" not in low:
            fail("[PRD-EVIDENCE] %s Goal and users needs an Evidence line or TBD with a "
                 "validation plan" % rel)
        if "guardrail" not in low:
            fail("[PRD-GUARDRAIL] %s Goal and users needs a guardrail metric" % rel)


def check_trd_contract(root, files):
    """Verify method per FR, a test strategy, and the API contract essentials."""
    path = os.path.join(root, "TRD.md")
    if not os.path.isfile(path):
        return
    rel = "TRD.md"
    text = read_text(path)[0]

    functional = section_match(text, r"##\s*3\.\s*Functional\s+requirements")
    if functional is not None:
        header, rows = first_table(functional)
        verify = column_index(header, "verify")
        if verify is None:
            fail("[TRD-VERIFY] %s Sec. 3 needs a Verify by column" % rel)
        else:
            for row in rows:
                value = row[verify].lower() if verify < len(row) else ""
                if not any(method in value for method in VERIFY_METHODS):
                    fail("[TRD-VERIFY] %s Sec. 3 has an FR with no Verify by method "
                         "(test, inspection, analysis, demonstration)" % rel)
                    break

        strategy = section_match(text, r"##\s*\d+\.\s*(?:Verification\s+and\s+)?Test\s+strategy")
        if strategy is None:
            fail("[TRD-TEST] %s has functional requirements but no numbered test "
                 "strategy section" % rel)
        else:
            header, rows = first_table(strategy)
            if column_index(header, "level") is None or column_index(header, "gate") is None:
                fail("[TRD-TEST] %s test strategy needs a Level and Gate table" % rel)
            low = strategy.lower()
            for area in ("accessibility", "performance", "security", "migration"):
                if area not in low:
                    fail("[TRD-TEST] %s test strategy does not cover %s" % (rel, area))

    interfaces = section_match(text, r"##\s*8\.\s*Interfaces[^\n]*")
    if interfaces is not None:
        low = interfaces.lower()
        for token, label in (("error model", "error model"),
                             ("versioning", "versioning"),
                             ("idempotency", "idempotency"),
                             ("pagination", "pagination")):
            if token not in low:
                fail("[TRD-API] %s Sec. 8 does not state the %s policy" % (rel, label))


def check_glossary(root, files):
    path = os.path.join(root, "GLOSSARY.md")
    if not os.path.isfile(path):
        return
    rel = "GLOSSARY.md"
    text = read_text(path)[0]
    if count_lines(path) > 200:
        warn("[SIZE] %s is over 200 lines; split by domain" % rel)
    header, rows = first_table(text)
    if header is None:
        fail("[GLOSSARY] %s has no terms table" % rel)
        return
    term = column_index(header, "term")
    definition = column_index(header, "definition")
    source = column_index(header, "source")
    if term is None or definition is None or source is None:
        fail("[GLOSSARY] %s terms table needs Term, Definition, and Source columns" % rel)
        return
    seen = {}
    for row in rows:
        name = row[term].strip() if term < len(row) else ""
        if not name or name.lower() in ("term", "-"):
            continue
        key = re.sub(r"\s+", " ", name.lower())
        if key in seen:
            fail("[GLOSSARY] %s defines '%s' more than once" % (rel, name))
        seen[key] = row
        if definition >= len(row) or not row[definition].strip():
            fail("[GLOSSARY] %s term '%s' has no definition" % (rel, name))
        if source >= len(row) or not row[source].strip():
            fail("[GLOSSARY] %s term '%s' has no source of truth" % (rel, name))


def check_adrs(root, files):
    decision_dir = os.path.join(root, "decisions")
    if not os.path.isdir(decision_dir):
        return
    for name in sorted(os.listdir(decision_dir)):
        if not name.lower().endswith(".md"):
            continue
        path = os.path.join(decision_dir, name)
        rel = "decisions/" + name
        if not re.match(r"^ADR-\d{3}-[a-z0-9-]+\.md$", name):
            fail("[ADR] %s must be named ADR-NNN-<slug>.md" % rel)
        text, _ = read_text(path)
        if count_lines(path) > 120:
            warn("[SIZE] %s is over 120 lines; an ADR is one page" % rel)
        fm = parse_frontmatter(text)
        if fm is None:
            fail("[ADR] %s has no frontmatter" % rel)
            continue
        missing = [key + ":" for key in ADR_KEYS if frontmatter_value(fm, key) is None]
        if missing:
            fail("[ADR] %s missing keys: %s" % (rel, ", ".join(missing)))
            continue
        adr_id = frontmatter_value(fm, "id")
        match = re.match(r"^(ADR-\d{3})-", name)
        if match and adr_id != match.group(1):
            fail("[ADR] %s id %s does not match the file name" % (rel, adr_id))
        status = frontmatter_value(fm, "status").lower()
        if status not in ADR_STATUSES:
            fail("[ADR] %s status must be one of %s" % (rel, ", ".join(sorted(ADR_STATUSES))))
        if status == "accepted" and not frontmatter_value(fm, "deciders"):
            fail("[ADR] %s is accepted but names no deciders" % rel)
        if status == "superseded" and not frontmatter_value(fm, "superseded-by"):
            fail("[ADR] %s is superseded but names no replacement" % rel)
        for heading, label in ((r"##\s*Context", "Context"),
                               (r"##\s*Decision", "Decision"),
                               (r"##\s*Consequences", "Consequences")):
            if section_match(text, heading) is None:
                fail("[ADR] %s needs a %s section" % (rel, label))


def check_optional_links(root, files):
    """Warn when an optional artifact exists but no core document points at it."""
    glossary = os.path.join(root, "GLOSSARY.md")
    if os.path.isfile(glossary):
        for name in ("PRD.md", "TRD.md"):
            path = os.path.join(root, name)
            if os.path.isfile(path) and "GLOSSARY.md" not in read_text(path)[0]:
                warn("[GLOSSARY-LINK] %s exists but %s does not link it" % ("GLOSSARY.md", name))
    decision_dir = os.path.join(root, "decisions")
    if os.path.isdir(decision_dir) and any(name.endswith(".md") for name in os.listdir(decision_dir)):
        path = os.path.join(root, "TRD.md")
        if os.path.isfile(path):
            text = read_text(path)[0]
            if "decisions/" not in text and "ADR-" not in text:
                warn("[ADR-LINK] decisions/ has records but TRD.md links none")


def check_discovery(root, files):
    path = os.path.join(root, "DISCOVERY.md")
    if not os.path.isfile(path):
        return
    rel = "DISCOVERY.md"
    if count_lines(path) > 300:
        warn("[SIZE] %s is over 300 lines; split by study" % rel)
    text = read_text(path)[0]
    low = text.lower()
    if "confidence" not in low:
        fail("[DISCOVERY] %s needs a confidence level per finding" % rel)
    if "evidence" not in low:
        fail("[DISCOVERY] %s needs an evidence source per finding" % rel)


def has_evidence_content(text):
    for line in section_body(text, "## 9. Required evidence").splitlines():
        value = line.strip()
        if not value.startswith("|"):
            continue
        cells = [cell.strip() for cell in value.strip("|").split("|")]
        if len(cells) != 4 or any(not cell for cell in cells):
            continue
        if cells[0].lower() in ("acceptance id", "id"):
            continue
        if all(re.match(r"^:?-{3,}:?$", cell.replace(" ", "")) for cell in cells):
            continue
        empty_markers = ("n/a", "na", "none", "-", "--", "?", "tbd", "pending", "placeholder")
        if any(cell.lower() in empty_markers for cell in cells):
            continue
        if any(re.search(r"<[^>]+>|\b(?:TBD|PENDING|PLACEHOLDER)\b", cell, re.I)
               for cell in cells):
            continue
        return True
    return False


VIEWPORT_ENTRY = re.compile(
    r"^[A-Za-z0-9_-]+\s*=\s*\d+(?:\.\d+)?"
    r"(?:px|rem|em|vw|vh|dvw|dvh|%)?"
    r"(?:x\d+(?:\.\d+)?(?:px|rem|em|vw|vh|dvw|dvh|%)?)?$")
STATE_REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*(?:\s+[A-Za-z0-9_-]+)*$")
CANVAS_KEYS = ["canvas-question", "canvas-fallback", "motion-policy"]
CANVAS_SECTION = re.compile(r"^## \d+\. (?:3D|Canvas)", re.M)
PLACEHOLDER_VALUES = {
    "tbd", "tba", "todo", "-", "--", "?", "none", "n/a", "na", "pending", "placeholder",
}
VAGUE_STATE_TOKENS = {
    "all", "any", "semua", "seluruh", "various", "berbagai", "etc", "and", "dan",
    "state", "states", "penting", "important", "relevant", "relevan", "general",
    "umum", "standard", "standar", "tbd", "tba", "none",
}


def concrete_viewports(value):
    entries = [entry.strip() for entry in (value or "").split(";") if entry.strip()]
    return bool(entries) and all(VIEWPORT_ENTRY.match(entry) for entry in entries)


def concrete_states(value):
    entries = [entry.strip() for entry in (value or "").split(";") if entry.strip()]
    if not entries:
        return False
    for entry in entries:
        if not STATE_REF.match(entry):
            return False
        tokens = entry.lower().split()
        if len(tokens) > 2 or VAGUE_STATE_TOKENS.intersection(tokens):
            return False
    return True


DESIGN_VAGUE_TOKENS = (
    "modern", "sleek", "beautiful", "elegant", "stunning", "premium",
    "delightful", "seamless", "world-class", "sophisticated", "luxurious",
    "vibrant", "frictionless", "cutting-edge", "state-of-the-art",
    "next-generation", "polished", "gorgeous", "eye-catching", "trendy",
)
TYPE_ROLE = re.compile(r"\b\d{2}(?:\.\d+)?\s*/\s*[1-9]00\b")
CONTRAST_RATIO = re.compile(r"\b\d+(?:\.\d+)?\s*:\s*1\b")
DURATION_VALUE = re.compile(r"\b\d+(?:\.\d+)?\s?(?:ms|s)\b")
SUBSECTION_STOP = re.compile(r"(?m)^#{2,3}\s")


def subsection_by_keyword(text, keyword):
    """Body of a ### subsection whose title contains the keyword."""
    match = re.search(r"(?mi)^###[^\n]*" + re.escape(keyword) + r"[^\n]*$", text)
    if not match:
        return None
    rest = text[match.end():]
    stop = SUBSECTION_STOP.search(rest)
    return rest[:stop.start()] if stop else rest


def vague_words(block):
    """Scan rule prose and table cells, ignoring code spans, links, and fences."""
    clean = re.sub(r"`[^`]*`", " ", block)
    clean = re.sub(r"\]\([^)]*\)", "] ", clean)
    hits = []
    in_fence = False
    for line in clean.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not stripped:
            continue
        low = stripped.lower()
        for word in DESIGN_VAGUE_TOKENS:
            if re.search(r"\b" + re.escape(word) + r"\b", low):
                hits.append(word)
    return sorted(set(hits))


def design_sec1(text):
    for heading in DESIGN_SEC1_HEADINGS:
        block = section_body(text, heading)
        if block:
            return block
    return ""


def check_design_rules(rel, text):
    """Reject design rules that cannot be observed, measured, or executed."""
    rules = section_body(text, "## 3. Visual rules")
    for label, block in (("Sec. 1", design_sec1(text)),
                         ("Sec. 3", rules)):
        hits = vague_words(block)
        if hits:
            fail("[DESIGN-VAGUE] %s %s uses unobservable wording: %s"
                 % (rel, label, ", ".join(hits)))
    if not rules:
        return

    typography = subsection_by_keyword(rules, "typography")
    if typography is None:
        fail("[DESIGN-TYPE] %s Sec. 3 needs a Typography subsection" % rel)
    else:
        if not (TYPE_ROLE.search(typography) or re.search(r"\d+px", typography)
                or re.search(r"token", typography, re.I)):
            fail("[DESIGN-TYPE] %s Typography needs size/weight roles (16/400) or a token source" % rel)
        if not re.search(r"tabular|N/A", typography, re.I):
            fail("[DESIGN-NUMERALS] %s Typography must declare tabular figures for numbers or N/A" % rel)

    color = subsection_by_keyword(rules, "colour")
    if color is None:
        color = subsection_by_keyword(rules, "color")
    if color is None:
        fail("[DESIGN-CONTRAST] %s Sec. 3 needs a Color subsection with contrast targets" % rel)
    else:
        if not (CONTRAST_RATIO.search(color) or re.search(r"\bAA\b|WCAG", color)
                or "N/A" in color):
            fail("[DESIGN-CONTRAST] %s Color needs contrast numbers (4.5:1) or N/A" % rel)
        if not re.search(r"accent", color, re.I):
            fail("[DESIGN-ACCENT] %s Color must declare the accent budget or N/A" % rel)
        elif not re.search(r"\b(one|single|no|none)\b", color, re.I):
            fail("[DESIGN-ACCENT] %s Color must bound the accent count (one accent)" % rel)

    spacing = subsection_by_keyword(rules, "spacing")
    if spacing is None:
        fail("[DESIGN-SPACING] %s Sec. 3 needs a Spacing subsection" % rel)
    else:
        if not (re.search(r"\b\d+px\b", spacing) or re.search(r"token", spacing, re.I)):
            fail("[DESIGN-SPACING] %s Spacing needs a base unit in px or a token source" % rel)
        if not re.search(r"shadow", spacing, re.I):
            fail("[DESIGN-SPACING] %s Spacing must state the shadow rule or 'no shadow'" % rel)

    motion = subsection_by_keyword(rules, "motion")
    if motion is None:
        fail("[DESIGN-MOTION] %s Sec. 3 needs a Motion subsection" % rel)
    else:
        if not (DURATION_VALUE.search(motion) or "N/A" in motion):
            fail("[DESIGN-MOTION] %s Motion needs a duration in ms or N/A" % rel)
        if "N/A" not in motion and not re.search(r"reduced", motion, re.I):
            fail("[DESIGN-MOTION] %s Motion must state the reduced-motion behavior" % rel)

    anti = section_body(text, "## 7. Project-specific anti-patterns")
    rows = []
    for line in anti.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|") or re.match(r"\|\s*-", stripped):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if cells and cells[0].lower() not in ("pattern", ""):
            rows.append(cells)
    if len(rows) < 2:
        fail("[DESIGN-ANTIPATTERN] %s needs at least two product-specific anti-patterns" % rel)


def check_ui_scope(root, files):
    """Check selected UI contracts and companions reached through feature metadata."""
    queue = list(files)
    processed = set()
    referenced_contracts = set()
    features_seen = False
    expected_design = (Path(root) / "DESIGN.md").resolve()

    def enqueue(companion):
        queue.append(companion)
        if companion not in files:
            files.append(companion)

    while queue:
        path = queue.pop()
        if path in processed:
            continue
        processed.add(path)
        rel = os.path.relpath(path, root).replace("\\", "/")
        text, _ = read_text(path)
        fm = parse_frontmatter(text)

        if rel.lower() == "design/design.md":
            fail("[UI-LOCATION] %s is not allowed; use docs-root DESIGN.md" % rel)
        if rel == "DESIGN.md":
            check_open_blocking(rel, text)
            missing = missing_headings(text, DESIGN_SECTIONS, DESIGN_SECTION_ALIASES)
            if missing:
                fail("[UI-DESIGN] %s missing sections: %s" % (rel, ", ".join(missing)))
            else:
                check_design_rules(rel, text)

        if rel.startswith("design/patterns/") and rel.lower().endswith(".md"):
            if count_lines(path) > 200:
                fail("[SIZE] UI contract %s is over 200 lines; split it" % rel)
            if fm is None:
                fail("[UI-FM] %s has no frontmatter" % rel)
            else:
                missing_keys = [key + ":" for key in UI_KEYS
                                if frontmatter_value(fm, key) is None]
                if missing_keys:
                    fail("[UI-FM] %s missing keys: %s" % (rel, ", ".join(missing_keys)))
                for key in ("feature", "status"):
                    if not frontmatter_value(fm, key):
                        fail("[UI-FM] %s has empty %s" % (rel, key))

                design_value = frontmatter_value(fm, "design-contract")
                design_path = resolve_docs_path(root, design_value)
                if not design_value:
                    fail("[UI-FM] %s has empty design-contract" % rel)
                elif design_path != expected_design or not expected_design.is_file():
                    fail("[UI-DESIGN] %s design-contract must resolve to existing docs-root DESIGN.md" % rel)
                else:
                    enqueue(str(expected_design))

                flow_value = frontmatter_value(fm, "app-flow")
                flow_path = resolve_docs_path(root, flow_value)
                if not flow_value:
                    fail("[UI-FM] %s has empty app-flow (use N/A only with a reason)" % rel)
                elif flow_value.upper() != "N/A" and (flow_path is None or not flow_path.is_file()):
                    fail("[UI-FLOW] %s app-flow does not resolve to an existing docs file" % rel)
                elif flow_path is not None:
                    enqueue(str(flow_path))

                viewports = frontmatter_value(fm, "viewports")
                states = frontmatter_value(fm, "states")
                if not concrete_viewports(viewports):
                    fail("[UI-FM] %s needs concrete viewports (name=size; name=size)" % rel)
                if not concrete_states(states):
                    fail("[UI-FM] %s needs concrete states (state-ref; state-ref)" % rel)

                canvas = frontmatter_value(fm, "canvas")
                if canvas is not None and canvas.lower() not in ("true", "false"):
                    fail("[CANVAS-FM] %s canvas must be true or false" % rel)
                if canvas is not None and canvas.lower() == "true":
                    for key in CANVAS_KEYS:
                        value = (frontmatter_value(fm, key) or "").strip()
                        if not value or value.lower() in PLACEHOLDER_VALUES:
                            fail("[CANVAS-FM] %s canvas: true needs a concrete %s" % (rel, key))
                    if not CANVAS_SECTION.search(text):
                        fail("[CANVAS-SECTION] %s canvas: true needs a numbered 3D or canvas section" % rel)

            check_open_blocking(rel, text)
            missing = missing_headings(text, UI_CONTRACT_SECTIONS)
            if missing:
                fail("[UI-SECTION] %s missing sections: %s" % (rel, ", ".join(missing)))
            if not has_evidence_content(text):
                fail("[UI-EVIDENCE] %s Required evidence has no check or artifact row" % rel)

        if is_feature_path(rel) and fm is not None:
            features_seen = True
            ui = frontmatter_value(fm, "ui")
            if ui is not None and ui.lower() not in ("true", "false"):
                fail("[UI-FM] %s ui must be true or false" % rel)
            if ui and ui.lower() == "true":
                check_open_blocking(rel, text)
                contract_value = frontmatter_value(fm, "ui-contract")
                contract_path = resolve_docs_path(root, contract_value)
                if not contract_value:
                    fail("[UI-FM] %s has ui: true but empty ui-contract" % rel)
                elif contract_path is None or not contract_path.is_file():
                    fail("[UI-LINK] %s ui-contract does not resolve to an existing docs file" % rel)
                else:
                    contract_rel = os.path.relpath(contract_path, root).replace("\\", "/")
                    if not contract_rel.startswith("design/patterns/"):
                        fail("[UI-LINK] %s ui-contract must be under design/patterns/" % rel)
                    else:
                        referenced_contracts.add(os.path.normcase(str(contract_path)))
                        enqueue(str(contract_path))

    if features_seen:
        for path in sorted(processed):
            rel = os.path.relpath(path, root).replace("\\", "/")
            if rel.startswith("design/patterns/") and os.path.normcase(path) not in referenced_contracts:
                warn("[UI-ORPHAN] %s is not referenced by any checked feature ui-contract" % rel)


def requirement_lines(path):
    """Yield numbered lines, excluding fenced Markdown examples and diagrams."""
    fence = None
    for number, line in enumerate(read_text(path)[0].splitlines(), 1):
        match = FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = None
        elif match:
            fence = match[1]
        else:
            yield number, line


def check_requirements(root, files):
    definitions = {}
    for name in ("PRD.md", "TRD.md"):
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            continue
        for number, line in requirement_lines(path):
            bullet = REQ_BULLET.match(line)
            row = REQ_ROW.match(line)
            if bullet or row:
                rid = bullet[1] if bullet else row[2]
                definitions.setdefault(rid, []).append("%s:%d" % (name, number))

    references = {}
    for path in files:
        rel = os.path.relpath(path, root).replace("\\", "/")
        for number, line in requirement_lines(path):
            for rid in sorted(set(REQ_REFERENCE.findall(line))):
                references.setdefault(rid, []).append("%s:%d" % (rel, number))

    if not definitions and not references:
        return
    print("\nREQ defined in PRD/TRD: %s" % (", ".join(sorted(definitions)) or "(none)"))
    for rid, locations in sorted(references.items()):
        cited_at = ", ".join(locations[:4])
        origins = definitions.get(rid, [])
        if not definitions:
            warn("[REQ-MANUAL] %s (at %s): no recognized PRD/TRD definitions; verify its source manually"
                 % (rid, cited_at))
        elif not origins:
            fail("[REQ-ORPHAN] %s referenced but not defined in PRD/TRD (at %s)" % (rid, cited_at))
        elif len(origins) > 1:
            fail("[REQ-DUPLICATE] %s defined more than once (%s); cited at %s"
                 % (rid, ", ".join(origins[:4]), cited_at))


def defined_ids(files, root):
    """Collect US/FR ids that are DEFINED (in a definition position)."""
    us_defined = set()
    fr_defined = set()
    prd = os.path.join(root, "PRD.md")
    if os.path.exists(prd):
        for line in read_text(prd)[0].splitlines():
            m = (re.match(r"\s*-\s*\*\*(US\d+)\*\*", line)
                 or re.match(r"\s*\|\s*\*{0,2}(US\d+)\*{0,2}\s*\|", line))
            if m:
                us_defined.add(m.group(1))
    trd = os.path.join(root, "TRD.md")
    if os.path.exists(trd):
        for line in read_text(trd)[0].splitlines():
            m = (re.match(r"\s*\|\s*\*{0,2}(FR\d+)\*{0,2}\s*\|", line)
                 or re.match(r"\s*-\s*\*\*(FR\d+)\*\*", line))
            if m:
                fr_defined.add(m.group(1))
    return us_defined, fr_defined
    return us_defined, fr_defined


def check_id_origin(root, files):
    us_defined, fr_defined = defined_ids(files, root)
    us_ref = {}
    fr_ref = {}
    for f in files:
        text, _ = read_text(f)
        rel = os.path.relpath(f, root).replace("\\", "/")
        for i, line in unfenced_lines(text):
            # A segment inside a stable ID is not a legacy ID reference.
            line = REQ_REFERENCE.sub(" ", line)
            for m in re.finditer(r"\bUS(\d+)\b", line):
                us_ref.setdefault("US" + m.group(1), []).append("%s:%d" % (rel, i))
            for m in re.finditer(r"\bFR(\d+)\b", line):
                fr_ref.setdefault("FR" + m.group(1), []).append("%s:%d" % (rel, i))
    # orphans = referenced but not defined (only meaningful if a PRD/TRD exists)
    if us_defined:
        for uid in sorted(us_ref, key=lambda x: int(x[2:])):
            if uid not in us_defined:
                locs = ", ".join(us_ref[uid][:4])
                fail("[US-ORPHAN] %s referenced but not defined in PRD Sec.6 (at %s)" % (uid, locs))
    if fr_defined:
        for fid in sorted(fr_ref, key=lambda x: int(x[2:])):
            if fid not in fr_defined:
                locs = ", ".join(fr_ref[fid][:4])
                fail("[FR-ORPHAN] %s referenced but not defined in TRD Sec.3 (at %s)" % (fid, locs))
    # dangling open-question refs, per file. Only meaningful when the file has its
    # OWN Open Questions table: then any Q# it cites that its table omits is dangling.
    # Files without an Open Questions table cite Q# from other docs on purpose - skip.
    for f in files:
        text, _ = read_text(f)
        rel = os.path.relpath(f, root).replace("\\", "/")
        plain = "\n".join(line for _, line in unfenced_lines(text))
        q_defined = set(re.findall(r"\|\s*(Q\d+)\s*\|", plain))
        if not q_defined:
            continue
        q_used = set(re.findall(r"\b(Q\d+)\b", plain))
        dangling = sorted(q_used - q_defined, key=lambda x: int(x[1:]))
        if dangling:
            warn("[Q-DANGLING] %s has an Open Questions table but cites undefined %s"
                 % (rel, ", ".join(dangling)))
    print("\nID summary:")
    print("  US defined in PRD: %s" % (", ".join(sorted(us_defined, key=lambda x: int(x[2:]))) or "(none)"))
    print("  FR defined in TRD: %s" % (", ".join(sorted(fr_defined, key=lambda x: int(x[2:]))) or "(none)"))
    if us_defined:
        print("  US referenced not defined: %s" % (", ".join(
            sorted([u for u in us_ref if u not in us_defined], key=lambda x: int(x[2:]))) or "none"))
    if fr_defined:
        print("  FR referenced not defined: %s" % (", ".join(
            sorted([f for f in fr_ref if f not in fr_defined], key=lambda x: int(x[2:]))) or "none"))


def print_questions(root, files):
    """Print every Open Questions row across docs as one table (for Workflow step 7)."""
    print("Open questions across all docs (offer these to the user once, with a recommendation each):\n")
    print("  %-4s %-28s %-55s %-14s %-10s" % ("Q#", "Doc", "Question", "Owner", "Needed by"))
    print("  " + "-" * 116)
    total = 0
    for f in files:
        text, _ = read_text(f)
        rel = os.path.relpath(f, root).replace("\\", "/")
        lines = text.splitlines()
        # locate the "Open questions" heading, read the first table under it
        idx = None
        for i, line in enumerate(lines):
            if re.match(r"\s*#+\s*.*open questions", line, re.I):
                idx = i
                break
        if idx is None:
            continue
        for line in lines[idx:idx + 40]:
            if re.match(r"\s*#+\s", line) and idx is not None and line is not lines[idx]:
                break
            m = re.match(r"\s*\|\s*(Q\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|", line)
            if m:
                q, question, owner, needed = m.group(1), m.group(2), m.group(3), m.group(4)
                q = question[:53]
                print("  %-4s %-28s %-55s %-14s %-10s" % (m.group(1), rel[:28], q, owner[:14], needed[:10]))
                total += 1
    print("\n  total open questions: %d (TBD items inside docs count too)" % total)


def make_output_safe():
    """Keep the report printable on any console.

    Documents may contain prose in any script. A cp1252 or cp936 console would
    otherwise crash the run while printing a filename or a question. Replace the
    unprintable characters instead of failing.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    make_output_safe()
    parser = argparse.ArgumentParser(description="Check blueprint Markdown files under docs/.")
    parser.add_argument("docs_dir", nargs="?", default="docs")
    parser.add_argument("--file", action="append", default=[], metavar="PATH",
                        help="Markdown path relative to docs_dir; repeat to select multiple files")
    parser.add_argument("--strict", action="store_true",
                        help="deprecated no-op; any FAIL already exits 1")
    parser.add_argument("--questions", action="store_true", help="list open questions only")
    args = parser.parse_args()
    docs = Path(args.docs_dir).resolve()
    if not docs.is_dir():
        parser.error("docs dir not found: %s" % docs)
    root = str(docs)
    if args.file:
        selected = set()
        for name in args.file:
            rel = Path(name)
            target = (docs / rel).resolve()
            if rel.anchor or docs not in target.parents or target.suffix.lower() != ".md":
                parser.error("--file must name a Markdown file inside docs_dir: %s" % name)
            if not target.is_file():
                parser.error("--file not found: %s" % name)
            selected.add(str(target))
        files = sorted(selected)
    else:
        files = collect_md(root)
    if not files:
        parser.error("no Markdown files found in docs_dir: %s" % docs)
    if args.questions:
        print("verify_blueprint --questions: %d markdown files under %s" % (len(files), root))
        print_questions(root, files)
        return 0
    check_ui_scope(root, files)
    files = sorted(set(files))
    print("verify_blueprint: %d markdown files under %s" % (len(files), root))
    check_encoding(root, files)
    check_links(root, files)
    check_structure(root, files)
    check_headers(root, files)
    check_blocking(root, files)
    check_prd_contract(root, files)
    check_trd_contract(root, files)
    check_glossary(root, files)
    check_adrs(root, files)
    check_discovery(root, files)
    check_optional_links(root, files)
    check_id_origin(root, files)
    check_requirements(root, files)

    print("\n==== RESULT ====")
    if warns:
        print("WARN (%d):" % len(warns))
        for w in warns:
            print("  - " + w)
    if fails:
        print("FAIL (%d):" % len(fails))
        for f in fails:
            print("  - " + f)
        print("\nSTATUS: FAIL - fix the items above or record an accepted WAIVED reason.")
        return 1
    print("PASS: no mechanical failures.")
    print("STATUS: PASS - mechanical only. Now score R1-R7 with "
          "references/review-rubric.md through an independent reviewer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
