"""Tests for prompt-lint: every rule, positive and negative."""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from prompt_lint import check_prompt  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"

CLEAN_PROMPT = """You are a code review assistant. Review the Python code below and return the answer as a Markdown table with three columns: file, line, and issue. You must not invent problems that are not in the code. Only report real bugs, style violations, and security issues. Keep each issue under 20 words. Example: if a function opens a file without closing it, report it as a resource leak. Input: the code is pasted after this prompt. Output: the table, nothing else."""


def ids(findings):
    return sorted(f["id"] for f in findings)


def test_clean_prompt_has_no_findings():
    assert check_prompt(CLEAN_PROMPT) == []


def test_missing_format_is_pl001_error():
    findings = check_prompt(
        "You are a helpful assistant. You must only use the notes. Example: x. "
        + "Answer the question about the notes in full sentences, one paragraph at a time, "
        + "and make sure every claim is backed by the notes provided."
    )
    pl001 = [f for f in findings if f["id"] == "PL001"]
    assert len(pl001) == 1
    assert pl001[0]["severity"] == "error"


def test_each_format_word_counts():
    for word in ("format", "JSON", "Markdown", "table", "list", "bullet"):
        findings = check_prompt(f"Return the answer in this {word}.")
        assert "PL001" not in ids(findings), word


def test_vague_phrase_flagged_with_line():
    findings = check_prompt(
        "You are an editor. Read the draft below.\n"
        "Make it better.\n"
        "Return the result as a list. You must only change the draft. Example: x."
    )
    pl002 = [f for f in findings if f["id"] == "PL002"]
    assert len(pl002) == 1
    assert pl002[0]["line"] == 2


def test_each_vague_phrase_flagged():
    for phrase in (
        "make it better",
        "do it well",
        "handle it",
        "improve it",
        "improve this",
        "fix it",
        "make it good",
        "do your best",
    ):
        findings = check_prompt(f"Here is the text. {phrase.capitalize()}.")
        assert "PL002" in ids(findings), phrase


def test_vague_verb_with_object_not_flagged():
    findings = check_prompt("Improve the draft before sending it back as a list.")
    assert "PL002" not in ids(findings)


def test_vague_phrase_in_fenced_block_not_flagged():
    findings = check_prompt(
        "Return the answer as a list. You must only use the notes. Example:\n"
        "```\nfix it\n```\n"
    )
    assert "PL002" not in ids(findings)


def test_vague_phrase_in_heading_not_flagged():
    findings = check_prompt("# Make it better\n\nReturn the answer as a list.")
    assert "PL002" not in ids(findings)


def test_missing_constraints_is_pl003():
    findings = check_prompt(
        "Return the answer as a JSON object. Example: {\"a\": 1}. "
        "Summarize the notes below in your own words, covering every point."
    )
    assert "PL003" in ids(findings)


def test_must_counts_as_constraint():
    findings = check_prompt("You must return the answer as a list. Example: x.")
    assert "PL003" not in ids(findings)


def test_missing_example_is_pl004():
    findings = check_prompt(
        "Return the answer as a JSON object. You must only use the notes. "
        "Summarize the notes below in your own words, covering every point."
    )
    assert "PL004" in ids(findings)


def test_eg_counts_as_example():
    findings = check_prompt(
        "Return the answer as a list. You must only use the notes. "
        "Summarize, e.g. one line per point."
    )
    assert "PL004" not in ids(findings)


def test_fenced_block_counts_as_example():
    findings = check_prompt(
        "Return the answer as a list. You must only use the notes.\n"
        "```\ninput -> output\n```\n"
    )
    assert "PL004" not in ids(findings)


def test_too_short_prompt_is_pl005():
    findings = check_prompt("Return JSON.")
    assert "PL005" in ids(findings)


def test_too_long_prompt_is_pl005():
    long_prompt = CLEAN_PROMPT + " filler" * (1501 - len(CLEAN_PROMPT.split()))
    assert len(long_prompt.split()) == 1501
    findings = check_prompt(long_prompt)
    assert "PL005" in ids(findings)
    assert "PL001" not in ids(findings)


def test_exactly_thirty_words_is_not_pl005():
    words = (
        "Return the answer as JSON. You must only use the notes. "
        "Example: input x, output y."
    ).split()
    words += ["filler"] * (30 - len(words))
    assert len(words) == 30
    findings = check_prompt(" ".join(words))
    assert "PL005" not in ids(findings)


def test_brief_and_detailed_is_pl006():
    findings = check_prompt(
        "Be brief. Explain in detail how it works. "
        "Return the answer as a list. You must only use the notes. Example: x."
    )
    assert "PL006" in ids(findings)


def test_brief_alone_is_not_pl006():
    findings = check_prompt(
        "Be brief. Return the answer as a list. You must only use the notes. Example: x."
    )
    assert "PL006" not in ids(findings)


def test_detailed_alone_is_not_pl006():
    findings = check_prompt(
        "Explain in detail how it works. Return the answer as a list. "
        "You must only use the notes. Example: x."
    )
    assert "PL006" not in ids(findings)


def test_cli_clean_prompt_exits_zero(tmp_path):
    prompt = tmp_path / "prompt.md"
    prompt.write_text(CLEAN_PROMPT)
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "prompt_lint.py"), str(prompt)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "Prompt is clean." in result.stdout


def test_cli_findings_exit_two(tmp_path):
    prompt = tmp_path / "prompt.md"
    prompt.write_text("Write something good.")
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "prompt_lint.py"), str(prompt)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "PL001" in result.stdout


def test_cli_json_output(tmp_path):
    prompt = tmp_path / "prompt.md"
    prompt.write_text("Write something good.")
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "prompt_lint.py"), str(prompt), "--format", "json"],
        capture_output=True,
        text=True,
    )
    data = json.loads(result.stdout)
    assert any(f["id"] == "PL001" for f in data)


def test_cli_missing_file_exits_one(tmp_path):
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "prompt_lint.py"), str(tmp_path / "nope.md")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
