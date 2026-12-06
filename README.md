# learning-sheet

![A study sheet: expand a card, mark it, then ask Claude for a KQL query about it](docs/demo.gif)

A Claude skill that builds an interactive interview or study sheet for any technology: React, C#/.NET, Azure, SQL, Kubernetes, system design, or your own codebase.

Ask Claude for a sheet in plain words, for example *"I have a React interview on Friday, make me a study sheet"* or *"I'm interviewing a senior .NET developer tomorrow"*. You get one HTML page with:

- 10–45 questions ordered by difficulty, each with a short answer, a full answer, follow-ups, and red flags or common mistakes
- search, a difficulty filter, Expand all, and Quiz mode (study sheets)
- marks and notes saved in your browser, dark mode, and a phone-friendly layout
- **Ask Claude**: a button on every card, on any text you select, and for the whole sheet. Claude answers in the context of the sheet's topic and the card you're on, takes follow-up questions, and lets you save an answer under its card or copy it as a request to update the sheet.

## Install

In Claude Code:

```
/plugin marketplace add VolodymyrVahaiev/learning-sheet-plugin
/plugin install learning-sheet@learning-sheet
```

To use it without the plugin system, copy `skills/learning-sheet` into `~/.claude/skills/`.

## How Ask Claude works

| Where the sheet is opened | What Ask Claude does |
|---|---|
| Published as a Claude artifact | Answers in the page, streamed. The skill gives the artifact the `sample` capability; the first question asks you to allow it. |
| As a plain HTML file | Copies a ready prompt (your question, the card's text and the sheet's context) and links to claude.ai so you can paste it there. If the browser blocks copying, it shows the prompt in a box to copy by hand. |

## What works where

| You use Claude in | Building a sheet | Ask Claude answers in the page |
|---|---|---|
| claude.ai or the Claude desktop app, with artifacts | Yes, published as a private artifact | Yes |
| Claude Code without artifact tools | Yes, as an HTML file in `~/learning-sheets/<slug>/` | No: it copies a prompt instead |

The content JSON is saved beside the HTML (`~/learning-sheets/<slug>/content.json`) so the sheet can be updated later.

## Data and privacy

- **In the browser:** marks, scores, notes and saved Claude answers are kept in the browser's localStorage for that page, with no expiry. Reset marks clears marks, scores and notes, not saved Claude answers (each has its own Remove). On a shared computer, clear the site data when you're done.
- **Interviewers:** don't type a candidate's name or personal details into notes; use the sheet for questions, and keep candidate records in your hiring tool.
- **Sent to Claude:** each question sends the sheet's title, intro, section list, primer and the card you're on. In a shared artifact this runs under the account of the person asking, not the author's.
- **Copied prompts:** the plain-file fallback puts that same text, and the conversation so far, on your clipboard.

Tune it per sheet with the optional `ask` block in the sheet's content JSON: who the reader is, extra instructions, one-click starter questions, answer length and model tier. See [content-format.md](skills/learning-sheet/references/content-format.md#ask-claude-optional).

## Repository layout

| Path | What it holds |
|---|---|
| `skills/learning-sheet/SKILL.md` | The workflow Claude follows |
| `skills/learning-sheet/references/` | Content format, writing guide, topic maps |
| `skills/learning-sheet/assets/template.html` | The page template |
| `skills/learning-sheet/assets/ask.html` | The Ask Claude add-on, inlined by the build |
| `skills/learning-sheet/scripts/build_sheet.py` | Turns content JSON into the page (Python 3, standard library only) |

Build a sheet by hand (Python 3.8+, no packages; on Windows `py -3`):

```
python3 skills/learning-sheet/scripts/build_sheet.py content.json -o sheet.html
```

## Contributing

Issues and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT, see [LICENSE](LICENSE).
