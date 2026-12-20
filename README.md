# learning-sheet

**Interview and study sheets you can talk to.** Select any line of text or code and ask Claude about it. Claude already knows which question you're on, so there is nothing to re-explain.

- **Ask in place:** by text or by voice, with the answer beside the card. Save the good ones under it.
- **Built for your case:** from your job description, your stack or your own codebase.
- **Ready to use:** 10–45 questions by difficulty, each with a short answer, a full answer, follow-ups, and red flags or common mistakes.
- **Test yourself:** a test for each section, longer for harder sections, plus Quiz mode (study sheets).
- **See what it cost:** a generation report at the top shows the tokens, time and estimated price of making the sheet.

![A study sheet with the Ask Claude panel open beside the questions](docs/sheet.png)

Ask Claude for a sheet in plain words, for example *"I have a React interview on Friday, make me a study sheet"* or *"I'm interviewing a senior .NET developer tomorrow"*. You get one HTML page with search, a difficulty filter, marks and notes saved in your browser, dark mode and a phone layout.

**Good for:** interviewing outside your own specialty, preparing for an interview in a few days, or getting into a new stack. **Less useful for:** one quick question (just ask Claude) or long-term memorising (there is no spaced repetition; use a flashcard app). The questions and answers are written by AI, so check version-specific facts before you rely on them.

<details>
<summary>See it in motion (recorded with an earlier version)</summary>

![Expand a card, mark it, then ask Claude for a KQL query about it](docs/demo.gif)

</details>

## Install

In Claude Code:

```
/plugin marketplace add VolodymyrVahaiev/learning-sheet-plugin
/plugin install learning-sheet@learning-sheet
```

In claude.ai, open **Customize > Plugins > Add > Add marketplace > Add from a repository** and enter `VolodymyrVahaiev/learning-sheet-plugin`. The menu names can differ between versions; see [Use plugins in Claude](https://support.claude.com/en/articles/13837440-use-plugins-in-claude).

To use it in Claude Code without the plugin system, copy `skills/learning-sheet` into `~/.claude/skills/`.

## How Ask Claude works

| Where the sheet is opened | What Ask Claude does |
|---|---|
| Published as a Claude artifact | Answers in the page, streamed. The skill gives the artifact the `sample` capability; the first question asks you to allow it. With `dictation` and `tts` you can also speak the question and hear the answer (Chrome, Edge or the Claude desktop app). |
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
- **Before you share a sheet:** read it through. A sheet made inside a project can mention that project or your background, and the `ask` settings (`audience`, `instructions`) can be read in the page source.
- **Generation report:** the script reads token counts from your local Claude Code session log and writes only the totals, times and model names into the sheet. Anyone you share it with can see them; set `"usage": {"show": false}` to hide the report, or remove the `usage` block to leave the numbers out of the file. In claude.ai there is no such log, so the sheet has no report.
- **Fonts:** the page loads its fonts from Google Fonts, also when opened as a plain file.
- **Voice:** the page receives the recognised words, not the sound.
- **Sent to Claude:** each question sends the sheet's title, intro, section list, primer, `ask` settings, the card or section you're on, the text you selected and the conversation so far. In a shared artifact this runs under the account of the person asking, not the author's.
- **Copied prompts:** the plain-file fallback puts that same text, and the conversation so far, on your clipboard.

Tune it per sheet with the optional `ask` block in the sheet's content JSON: who the reader is, extra instructions, one-click starter questions, answer length and model tier. See [content-format.md](skills/learning-sheet/references/content-format.md#ask-claude-optional).

## Repository layout

| Path | What it holds |
|---|---|
| `skills/learning-sheet/SKILL.md` | The workflow Claude follows |
| `skills/learning-sheet/references/` | Content format, writing guide, scenario questions, topic maps |
| `skills/learning-sheet/assets/example-study-sheet.json` | A complete study sheet to copy the structure from: 12 scenario questions about building with Claude (practice questions, not official exam questions) |
| `skills/learning-sheet/assets/template.html` | The page template |
| `skills/learning-sheet/assets/ask.html` | The Ask Claude add-on, inlined by the build |
| `skills/learning-sheet/scripts/build_sheet.py` | Turns content JSON into the page (Python 3, standard library only) |
| `skills/learning-sheet/scripts/usage_report.py` | Measures tokens and estimated cost for the generation report; holds the price table |

Build a sheet by hand (Python 3.8+, no packages; on Windows `py -3`):

```
python3 skills/learning-sheet/scripts/build_sheet.py content.json -o sheet.html
```

## Contributing

Issues and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT, see [LICENSE](LICENSE).
