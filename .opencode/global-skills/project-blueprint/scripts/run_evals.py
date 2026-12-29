#!/usr/bin/env python3
"""run_evals.py - defect-corpus evaluation for project-blueprint.

The unit tests prove the verifier still works. This harness proves the skill still
*finds* defects: each case injects one known defect into a copy of `examples/full`,
and a reviewer scores that staged copy with references/review-rubric.md.

    python scripts/run_evals.py list
    python scripts/run_evals.py golden
    python scripts/run_evals.py mechanical
    python scripts/run_evals.py stage --case S1-phasing-contradiction --out .tmp/eval-S1
    python scripts/run_evals.py score --case S1-phasing-contradiction --report review.json
    python scripts/run_evals.py score --dir .tmp/reviews

`stage` writes the patched documents and prints the path to review. `score` reads
one reviewer JSON, or a folder of `<case-id>.json` plus an optional `golden.json`,
and compares it with the seeded defects. Exit code: 0 pass, 1 fail.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

SKILL = Path(__file__).resolve().parent.parent
VERIFIER = SKILL / "scripts" / "verify_blueprint.py"
CORPUS = SKILL / "evals" / "corpus.json"
EXAMPLE = SKILL / "examples" / "full"


def load_corpus():
    return json.loads(CORPUS.read_text(encoding="utf-8"))


def find_case(corpus, case_id):
    for group in ("mechanical", "semantic"):
        for case in corpus[group]:
            if case["id"] == case_id:
                return group, case
    raise SystemExit("unknown case: %s" % case_id)


def run_verifier(docs):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run(
        [sys.executable, str(VERIFIER), str(docs)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)


def apply_patches(root, patches):
    for patch in patches:
        path = root / patch["file"]
        text = path.read_text(encoding="utf-8")
        occurrences = text.count(patch["find"])
        if occurrences != 1:
            raise SystemExit("corpus out of date: %r occurs %d times in %s"
                             % (patch["find"], occurrences, patch["file"]))
        path.write_text(text.replace(patch["find"], patch["replace"]), encoding="utf-8")


def stage(case, out):
    out = Path(out)
    if out.exists():
        raise SystemExit("target exists, refusing to overwrite: %s" % out)
    shutil.copytree(EXAMPLE, out)
    apply_patches(out, case["patches"])
    return out


def cmd_list():
    corpus = load_corpus()
    for group in ("mechanical", "semantic"):
        for case in corpus[group]:
            expect = case.get("expects") or case.get("dim")
            print("%-30s %-6s %s" % (case["id"], group[:4], expect))
    print("\n%d mechanical, %d semantic"
          % (len(corpus["mechanical"]), len(corpus["semantic"])))
    return 0


def cmd_golden():
    failures = 0
    for rel in load_corpus()["golden"]:
        result = run_verifier(SKILL / rel)
        ok = result.returncode == 0
        print("%-18s %s" % (rel, "PASS" if ok else "FAIL"))
        if not ok:
            failures += 1
            print(result.stdout[-1500:])
    return 1 if failures else 0


def cmd_mechanical():
    corpus = load_corpus()
    caught = 0
    for case in corpus["mechanical"]:
        tmp = Path(tempfile.mkdtemp(prefix="blueprint-eval-"))
        try:
            docs = tmp / "docs"
            shutil.copytree(EXAMPLE, docs)
            apply_patches(docs, case["patches"])
            result = run_verifier(docs)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        hit = result.returncode == 1 and case["expects"] in result.stdout
        caught += hit
        print("%-30s %s %s" % (case["id"], "PASS" if hit else "FAIL", case["expects"]))
        if not hit:
            print("  exit=%d marker missing; tail:\n%s"
                  % (result.returncode, result.stdout[-800:]))
    total = len(corpus["mechanical"])
    print("\nmechanical recall: %d/%d" % (caught, total))
    return 0 if caught == total else 1


def normalize(text):
    return re.sub(r"\s+", " ", str(text or "")).strip().lower()


def case_found(case, report):
    """True when the report names the seeded dimension, document, and optional expect_any keyword."""
    if normalize(report.get("verdict")) == "pass":
        return False
    docs = [normalize(d) for d in case["docs"]]
    dim = normalize(case["dim"])
    keywords = [normalize(k) for k in (case.get("expect_any") or [])]
    for defect in report.get("defects") or []:
        defect_dim = normalize(defect.get("dim"))
        if not defect_dim.startswith(dim):
            continue
        defect_doc = normalize(defect.get("doc"))
        if not any(doc in defect_doc for doc in docs):
            continue
        if keywords:
            statement = normalize(defect.get("statement"))
            if not any(k in statement for k in keywords):
                continue
        return True
    return False


def golden_clean(report):
    return normalize(report.get("verdict")) == "pass" and not (report.get("defects") or [])


def load_report(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def cmd_score(args):
    corpus = load_corpus()
    if args.case:
        _, case = find_case(corpus, args.case)
        report = load_report(args.report)
        hit = case_found(case, report)
        print("%-30s %-4s %s" % (case["id"], case["dim"],
                                 "FOUND" if hit else "MISSED"))
        if not hit:
            print("  verdict=%s; expected dim %s on %s"
                  % (report.get("verdict"), case["dim"], ", ".join(case["docs"])))
            for defect in report.get("defects") or []:
                print("  reported: %s" % json.dumps(defect, ensure_ascii=False))
        return 0 if hit else 1

    folder = Path(args.dir)
    if not folder.is_dir():
        raise SystemExit("not a folder: %s" % folder)
    cases = corpus["semantic"]
    found, missing = 0, []
    for case in cases:
        path = folder / (case["id"] + ".json")
        if not path.is_file():
            missing.append(case["id"] + " (no report)")
            print("%-30s %-4s %s" % (case["id"], case["dim"], "NO REPORT"))
            continue
        hit = case_found(case, load_report(path))
        found += hit
        print("%-30s %-4s %s" % (case["id"], case["dim"], "FOUND" if hit else "MISSED"))
        if not hit:
            missing.append(case["id"])
    recall = found / len(cases) if cases else 1.0
    print("\nsemantic recall: %.0f%% (%d/%d)" % (recall * 100, found, len(cases)))

    golden_path = folder / "golden.json"
    if golden_path.is_file():
        clean = golden_clean(load_report(golden_path))
        print("golden review: %s" % ("CLEAN" if clean else "FALSE POSITIVES"))
        if not clean:
            for defect in load_report(golden_path).get("defects") or []:
                print("  false positive: %s" % json.dumps(defect, ensure_ascii=False))

    ok = recall >= args.min_recall
    print("threshold %.0f%% -> %s" % (args.min_recall * 100, "PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["list", "golden", "mechanical", "stage", "score"])
    parser.add_argument("--case", help="corpus case id")
    parser.add_argument("--out", help="`stage`: new folder for the patched docs")
    parser.add_argument("--report", help="`score --case`: reviewer JSON")
    parser.add_argument("--dir", help="`score`: folder of <case-id>.json reviews")
    parser.add_argument("--min-recall", type=float, default=0.9)
    args = parser.parse_args()

    if args.command == "list":
        return cmd_list()
    if args.command == "golden":
        return cmd_golden()
    if args.command == "mechanical":
        return cmd_mechanical()
    if args.command == "stage":
        if not (args.case and args.out):
            parser.error("stage needs --case and --out")
        _, case = find_case(load_corpus(), args.case)
        path = stage(case, args.out)
        print("staged %s -> %s" % (case["id"], path))
        print("review it with references/review-rubric.md, save the JSON, then run:")
        print("  python scripts/run_evals.py score --case %s --report <review.json>" % case["id"])
        return 0
    if args.case:
        if not args.report:
            parser.error("score --case needs --report")
        return cmd_score(args)
    if not args.dir:
        parser.error("score needs --case/--report or --dir")
    return cmd_score(args)


if __name__ == "__main__":
    sys.exit(main())
