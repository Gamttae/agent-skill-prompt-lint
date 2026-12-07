---
name: prompt-lint
description: "Lint a prompt (system prompt, Custom GPT instruction, or task prompt) for the things that make AI output vague, off-format, or off-scope: missing output format, vague verbs, no constraints, no examples, and contradictions. Works in Claude Code, Codex, and Gemini CLI as a skill, and in ChatGPT or Gemini chat as a pasted playbook. Use before saving a Custom GPT or Gem instruction, when the AI keeps missing the format, or when a prompt keeps growing."
---

# Prompt lint

A prompt without an output format is a wish. A prompt that says
"make it better" is not an instruction. This skill lints the prompt
itself -- before it is saved, before it is sent -- so the answer
comes back in the shape you asked for instead of the shape the
model guessed.

## When to use it

- Before saving a Custom GPT or Gem instruction.
- When the AI keeps missing the format.
- When a prompt keeps growing and the answers keep getting worse.
- When a prompt you inherited produces vague or off-scope answers.

## How it works

### 1. Write the prompt

Write it the way you would say it to a person. Then save it as a
text file, for example `prompt.md`.

### 2. Lint it

```bash
python scripts/prompt_lint.py prompt.md
```

The linter checks six rules:

| Rule | What it catches | Severity |
| --- | --- | --- |
| PL001 | No output format (no format, JSON, Markdown, table, list, or bullet) | error |
| PL002 | Vague verb with no object: make it better, do it well, handle it, improve it, fix it, do your best | warn |
| PL003 | No constraints or limits (no must, must not, never, only, limit, max, at most) | warn |
| PL004 | No example (no example, e.g., for instance, and no fenced code block) | warn |
| PL005 | Under 30 words (too short to be specific) or over 1500 words (too long to follow reliably) | warn |
| PL006 | Contradictory instructions (asks for both brief and detailed) | warn |

Exit codes: `0` clean, `2` findings, `1` usage error.
`--format json` prints the findings as JSON.

### 3. Add the missing piece the linter names

Each finding names exactly what is missing. Add that one thing --
the format, the constraint, the example -- and nothing else. Do not
fix a vague verb by deleting it; replace it with the exact change
you want.

### 4. Test it on one real task

Run the prompt on a real input and judge the answer against the
five prompt questions below. A linter-clean prompt can still be a
bad prompt; the test is the answer it produces.

### 5. Re-lint after edits

```bash
python scripts/prompt_lint.py prompt.md
```

Prompts drift. Re-lint whenever the prompt changes, the same way
you re-run tests after changing code.

## The five prompt questions

The linter catches what is missing. These questions catch what is
wrong. Answer each in one line before saving the prompt:

1. **What exactly should come back?** The shape, not the topic.
2. **What must it never do?** The one thing it keeps doing wrong.
3. **What does good look like?** Show one example, not a paragraph
   of adjectives.
4. **What is out of scope?** The thing it should not touch.
5. **How will you judge the answer?** One check you can run on the
   output.

If any answer is "I don't know", the prompt is not ready.

## Rules

- A prompt without an output format is a wish. State the format
  first, the task second.
- "Make it better" is not an instruction. Name the change.
- One example beats a paragraph of adjectives.
- Contradictions are resolved by the model, not by you. Remove
  them -- do not leave both and hope.
- A prompt under 30 words is a slogan. A prompt over 1500 words
  is a manual. Aim between them.

## Scripts

- `scripts/prompt_lint.py` -- stdlib-only prompt linter, rules
  PL001-PL006, `--format json`, exit `0`/`2`/`1`.

Runs on Python 3.9+ with no dependencies. Tests live in `tests/`
and use pytest.

## Using this skill outside Claude Code

The skill is plain Markdown plus one standalone script, so it works
anywhere:

- **Claude Code:** copy this directory to `~/.claude/skills/prompt-lint/`
- **Codex:** copy it to `~/.codex/skills/prompt-lint/`
- **Gemini CLI:** copy it to `~/.gemini/skills/prompt-lint/`
- **ChatGPT / Gemini chat:** paste this file into a Custom GPT's or a
  Gem's instructions (or attach it and say "follow this skill"), then
  run the script in a terminal.
