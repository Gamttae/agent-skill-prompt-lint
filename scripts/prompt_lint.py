"""Lint a prompt before saving it or sending it to a model.

Reads a prompt text file (system prompt, Custom GPT instruction, or
task prompt) and checks for the things that make AI output vague,
off-format, or off-scope: no output format, vague verbs with no
object, no constraints, no example, a prompt too short to be
specific or too long to follow, and contradictory instructions.
Each finding carries a rule id (PL001-PL006), a severity, and a
line.

Exit codes: 0 = clean, 2 = findings, 1 = usage error.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

# Words that state the shape of the answer. Checked with word
# boundaries so "list" does not match "listing".
FORMAT_WORDS = (
    "format",
    "json",
    "markdown",
    "table",
    "list",
    "bullet",
    "bullets",
    "numbered",
    "headings",
)

CONSTRAINT_WORDS = (
    "must",
    "must not",
    "never",
    "only",
    "limit",
    "max",
    "at most",
)

EXAMPLE_WORDS = ("example", "e.g.", "for instance")

# Vague verbs that say nothing about what to do. Each phrase is
# object-less by construction: "improve the draft" is fine and is
# not flagged, "improve it" is.
VAGUE_PHRASES = (
    "make it better",
    "do it well",
    "handle it",
    "improve it",
    "improve this",
    "fix it",
    "make it good",
    "do your best",
)

BRIEF_MARKERS = ("be brief", "keep it short", "be concise", "keep it brief")
DETAILED_MARKERS = (
    "be detailed",
    "explain in detail",
    "go into detail",
    "be thorough",
    "in great detail",
)

MIN_WORDS = 30
MAX_WORDS = 1500


def _has_word(text: str, word: str) -> bool:
    # Lookarounds, not \b: \b fails after punctuation, so "e.g."
    # followed by a space would never match with a trailing \b.
    return re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", text) is not None


def _has_phrase(text: str, phrase: str) -> bool:
    return phrase in text


def _has_fenced_block(text: str) -> bool:
    return "```" in text


def check_prompt(text: str) -> list[dict]:
    findings: list[dict] = []
    lowered = text.lower()

    if not any(_has_word(lowered, word) for word in FORMAT_WORDS):
        findings.append(
            {
                "id": "PL001",
                "severity": "error",
                "line": 1,
                "message": "No output format: say what should come back (JSON, Markdown, table, list).",
            }
        )

    if not any(_has_word(lowered, word) for word in CONSTRAINT_WORDS):
        findings.append(
            {
                "id": "PL003",
                "severity": "warn",
                "line": 1,
                "message": "No constraints: say what it must or must not do, and what the limits are.",
            }
        )

    if not (
        any(_has_word(lowered, word) for word in EXAMPLE_WORDS)
        or _has_fenced_block(text)
    ):
        findings.append(
            {
                "id": "PL004",
                "severity": "warn",
                "line": 1,
                "message": "No example: show one input and the answer you want.",
            }
        )

    words = text.split()
    if len(words) < MIN_WORDS or len(words) > MAX_WORDS:
        findings.append(
            {
                "id": "PL005",
                "severity": "warn",
                "line": 1,
                "message": (
                    f"Prompt is {len(words)} words: "
                    f"under {MIN_WORDS} is too short to be specific, "
                    f"over {MAX_WORDS} is too long to follow reliably."
                ),
            }
        )

    if any(p in lowered for p in BRIEF_MARKERS) and any(
        p in lowered for p in DETAILED_MARKERS
    ):
        findings.append(
            {
                "id": "PL006",
                "severity": "warn",
                "line": 1,
                "message": "Contradictory instructions: it asks for both brief and detailed. Pick one.",
            }
        )

    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not stripped or stripped.startswith("#"):
            continue
        line_lower = stripped.lower()
        for phrase in VAGUE_PHRASES:
            if phrase in line_lower:
                findings.append(
                    {
                        "id": "PL002",
                        "severity": "warn",
                        "line": number,
                        "message": f"Vague verb: {phrase!r} says nothing about what to do -- name the change.",
                    }
                )
                break
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="prompt-lint",
        description="Lint a prompt for missing format, vague verbs and contradictions.",
    )
    parser.add_argument("prompt", help="path to the prompt text file")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)

    path = pathlib.Path(args.prompt)
    if not path.is_file():
        print(f"prompt-lint: not a file: {args.prompt}", file=sys.stderr)
        return 1
    findings = check_prompt(path.read_text(errors="ignore"))

    if args.format == "json":
        print(json.dumps(findings, indent=2))
    else:
        for finding in findings:
            print(f"{finding['id']} [{finding['severity']}] line {finding['line']}: {finding['message']}")
        if findings:
            errors = sum(1 for f in findings if f["severity"] == "error")
            print(f"{len(findings)} finding(s), {errors} error(s)")
        else:
            print("Prompt is clean.")
    return 2 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
