# agent-skill-prompt-lint

A portable agent skill for linting a prompt (system prompt, Custom
GPT instruction, or task prompt) for the things that make AI output
vague, off-format, or off-scope: missing output format, vague verbs,
no constraints, no examples, and contradictions. It works in Claude
Code, Codex, and Gemini CLI as a skill, and in ChatGPT or Gemini
chat as a pasted playbook.

A prompt without an output format is a wish. A prompt that says
"make it better" is not an instruction.

## Install

```bash
git clone https://github.com/Gamttae/agent-skill-prompt-lint.git
```

Then copy the directory into your agent's skills folder (same `SKILL.md`
format works in all of them):

| Tool | Skills folder |
| --- | --- |
| Claude Code | `~/.claude/skills/prompt-lint` |
| Codex | `~/.codex/skills/prompt-lint` |
| Gemini CLI | `~/.gemini/skills/prompt-lint` |
| ChatGPT / Gemini chat | paste `SKILL.md` into a Custom GPT's or Gem's instructions, or attach it and say "follow this skill" |

`SKILL.md` at the repo root is the skill; `scripts/` holds its tool.

## Use the script directly

No Claude needed — the script is plain Python 3.9+, zero dependencies.

```bash
python scripts/prompt_lint.py prompt.md
python scripts/prompt_lint.py prompt.md --format json
```

It prints one line per finding (`PL001 [error] line 1: ...`) and a
summary. Exit codes: `0` clean, `2` findings, `1` usage error.

Example — a prompt that only says "Write something good." gets:

```
PL001 [error] line 1: No output format: say what should come back (JSON, Markdown, table, list).
PL003 [warn] line 1: No constraints: say what it must or must not do, and what the limits are.
PL004 [warn] line 1: No example: show one input and the answer you want.
PL005 [warn] line 1: Prompt is 3 words: under 30 is too short to be specific, over 1500 is too long to follow reliably.
4 finding(s), 1 error(s)
```

## The five prompt questions

The linter catches what is missing. These catch what is wrong —
answer each in one line before saving the prompt:

1. What exactly should come back?
2. What must it never do?
3. What does good look like — show one example?
4. What is out of scope?
5. How will you judge the answer?

If any answer is "I don't know", the prompt is not ready.

## Development

Tests need pytest (`pip install pytest`); `python -m unittest` finds
0 tests because the suite is plain test functions, not unittest.TestCase classes.

```bash
python -m pytest          # 23 tests
```

## License

MIT
