"""Offline review of manually coded, fictional transaction evidence."""

import argparse
from calendar import monthrange
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import sys

PRIMARY = {"lab", "startup", "participating_investor"}
KINDS = {"acquisition", "investment", "partnership", "team_move", "license", "joint_venture"}
STAGES = {"announced", "agreed", "closed"}
CANDIDATE = {
    "id", "scope", "lab", "startup", "is_ai_startup", "date", "kind",
    "stage", "activity", "business_model", "hypotheses", "sources"
}
SOURCE = {"ref", "publisher", "direct", "accessible", "names_parties", "kind", "stage", "published"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def period(value):
    """Return the possible date interval without inventing an announcement day."""
    require(text(value), "missing date")
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}", value):
        year, month = map(int, value.split("-"))
        return date(year, month, 1), date(year, month, monthrange(year, month)[1])
    require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value), "expected YYYY-MM or YYYY-MM-DD")
    day = date.fromisoformat(value)
    return day, day


def validate(candidate):
    require(type(candidate) is dict and candidate.keys() == CANDIDATE, "candidate fields")
    for key in ("id", "lab", "startup", "activity", "business_model"):
        require(text(candidate[key]), f"missing {key}")
    require(candidate["scope"] in ("core", "stretch"), "invalid scope")
    require(type(candidate["is_ai_startup"]) is bool, "invalid counterparty flag")
    require(candidate["kind"] in (*KINDS, "unclear"), "invalid deal kind")
    require(candidate["stage"] in STAGES, "invalid deal stage")
    hypotheses = candidate["hypotheses"]
    require(type(hypotheses) is list and 1 <= len(hypotheses) <= 3 and
            all(text(h) for h in hypotheses), "expected one to three hypotheses")
    sources = candidate["sources"]
    require(type(sources) is list, "sources must be a list")
    seen = set()
    for source in sources:
        require(type(source) is dict and source.keys() == SOURCE, "source fields")
        ref = source["ref"]
        require(text(ref) and ref not in seen, "missing or repeated source reference")
        seen.add(ref)
        require(source["publisher"] in (*PRIMARY, "news", "other"), "bad publisher")
        for key in ("accessible", "direct", "names_parties"):
            require(type(source[key]) is bool, f"invalid {key}")
        require(source["kind"] in (*KINDS, "unclear"), "invalid source kind")
        require(source["stage"] in STAGES, "invalid source stage")
        if source["published"] is not None:
            period(source["published"])


def classify(candidate, start, end):
    validate(candidate)
    if not candidate["is_ai_startup"]:
        return "excluded", "outside_counterparty_scope", []
    if candidate["date"] is None:
        return "held", "undated", []
    first, last = period(candidate["date"])
    if last < start or first > end:
        return "excluded", "outside_window", []
    if first < start or last > end:
        return "held", "date_crosses_boundary", []
    if candidate["kind"] == "unclear":
        return "held", "unclear_structure", []

    primary, news = [], []
    for source in candidate["sources"]:
        if not (source["direct"] and source["accessible"] and source["names_parties"]):
            continue
        if source["published"] is None or period(source["published"])[1] > end:
            continue
        # A team move cannot prove an acquisition. A signed agreement alone
        # cannot prove closing. Match the exact assertion under review.
        if any(source[k] != candidate[k] for k in ("kind", "stage")):
            continue
        if source["publisher"] in PRIMARY:
            primary.append(source["ref"])
        elif source["publisher"] == "news":
            news.append(source["ref"])

    if primary:
        return "confirmed", "participant_evidence", primary
    if news:
        return "unconfirmed", "report_only", news
    return "held", "no_matching_source", []


def audit(data, mode):
    require(mode in ("core", "expanded"), "invalid mode")
    require(type(data) is dict and data.keys() == {"start", "end", "candidates"}, "input fields")
    start, end = period(data["start"])[0], period(data["end"])[1]
    require(start <= end and type(data["candidates"]) is list, "window or candidate list")
    rows, identifiers, events = [], set(), set()
    for candidate in data["candidates"]:
        confidence, reason, refs = classify(candidate, start, end)
        key = candidate["id"]
        event = tuple(candidate[k] for k in ("lab", "startup", "date", "kind", "stage"))
        require(key not in identifiers and event not in events, "duplicate candidate")
        identifiers.add(key)
        events.add(event)
        if mode == "core" and candidate["scope"] == "stretch":
            continue
        if mode == "core" and confidence == "unconfirmed":
            confidence, reason = "held", "requires_participant_source"
        rows.append({"id": key, "scope": candidate["scope"], "confidence": confidence,
                     "reason": reason, "refs": refs, "kind": candidate["kind"]})
    counts = Counter(row["confidence"] for row in rows)
    patterns = Counter(row["kind"] for row in rows if row["confidence"] == "confirmed")
    return {"mode": mode, "counts": dict(counts), "confirmed_by_kind": dict(patterns), "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, default=Path(__file__).parent / "example.json")
    parser.add_argument("--mode", choices=("core", "expanded"), default="core")
    args = parser.parse_args()
    try:
        report = audit(json.loads(args.file.read_text(encoding="utf-8")), args.mode)
    except (OSError, TypeError, ValueError) as exc:
        print(f"Invalid evidence file: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
