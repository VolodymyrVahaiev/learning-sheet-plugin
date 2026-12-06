# learning-sheet

A Claude skill that builds an interactive interview or study sheet for any technology: React, C#/.NET, Azure, SQL, Kubernetes, system design, or your own codebase.

Ask Claude for a sheet in plain words, for example *"I have a React interview on Friday, make me a study sheet"* or *"I'm interviewing a senior .NET developer tomorrow"*. You get one HTML page with:

- 10–45 questions ordered by difficulty, each with a short answer, a full answer, follow-ups, and red flags or common mistakes
- search, a difficulty filter, Expand all, and Quiz mode (study sheets)
- marks and notes saved in your browser, dark mode, and a phone-friendly layout
- **Ask Claude**: a button on every card, on any text you select, and for the whole sheet. Claude answers in the context of the sheet's topic and the card you're on, takes follow-up questions, and lets you save an answer under its card or copy it as a request to update the sheet.

## Install

In Claude Code:

```
/plugin marketplace add <git URL or local path of this repository>
/plugin install learning-sheet@learning-sheet
```

To use it without the plugin system, copy `skills/learning-sheet` into `~/.claude/skills/`.

## How Ask Claude works

| Where the sheet is opened | What Ask Claude does |
|---|---|
| Published as a Claude artifact | Answers in the page, streamed. The skill gives the artifact the `sample` capability; the first question asks you to allow it. |
| As a plain HTML file | Copies a ready prompt (your question, the card's text and the sheet's context) and links to claude.ai so you can paste it there. |

Tune it per sheet with the optional `ask` block in the sheet's content JSON: who the reader is, extra instructions, one-click starter questions, answer length and model tier. See [content-format.md](skills/learning-sheet/references/content-format.md#ask-claude-optional).

## Repository layout

| Path | What it holds |
|---|---|
| `skills/learning-sheet/SKILL.md` | The workflow Claude follows |
| `skills/learning-sheet/references/` | Content format, writing guide, topic maps |
| `skills/learning-sheet/assets/template.html` | The page template |
| `skills/learning-sheet/assets/ask.html` | The Ask Claude add-on, inlined by the build |
| `skills/learning-sheet/scripts/build_sheet.py` | Turns content JSON into the page (Python 3, standard library only) |

Build a sheet by hand:

```
python skills/learning-sheet/scripts/build_sheet.py content.json -o sheet.html
```
