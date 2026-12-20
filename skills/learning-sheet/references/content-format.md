# Content JSON format

`scripts/build_sheet.py` turns one JSON file into the finished page. You write content only; the script handles numbering, difficulty pips, scoring buttons, the table of contents, escaping and dark mode.

## Top level

```json
{
  "title": "React Middle Interview Guide",
  "description": "One sentence for the gallery card (used when publishing, not rendered).",
  "mode": "interviewer",
  "palette": "indigo",
  "eyebrow": "Interviewer sheet · React middle developer",
  "intro": "40 questions ordered from basic to senior within each part. ...",
  "plan": [["5 min", "intro and their project"], ["15 min", "hooks and rendering"]],
  "levels": ["Basic", "Core", "Advanced", "Senior"],
  "search_placeholder": "Search questions, e.g. useEffect, memo, Suspense",
  "storage_key": "react-middle-interview",
  "ask": { ... },
  "primer": { ... },
  "sections": [ ... ],
  "practice": { ... },
  "scoring": { ... }
}
```

| Field | Required | Notes |
|---|---|---|
| `title` | yes | 2–4 word name, e.g. "Azure Developer Interview Guide", "C# Senior Study Sheet". No subtitle after a dash or colon. |
| `mode` | yes | `"interviewer"` (Strong/Partial/Weak, "Listen for", "Red flags") or `"study"` (Know it/Shaky/Review, "Key answer", "Common mistakes", adds Quiz mode). |
| `palette` | no | `teal` (default), `indigo`, `amber`, `green`, `rose`, `violet`, `slate`. Vary it between sheets so they're easy to tell apart. |
| `eyebrow`, `intro` | no | Short line above the title, and a 2–3 sentence explanation of how to use the page. |
| `plan` | no | Chips under the intro: `[label, text]` pairs. Interviewer: a timed interview plan that adds up to the interview length (default 60 min). Study: a day-by-day plan that fits the time until the interview (default 5–7 days; for "tomorrow" or "today", a plan in hours). |
| `levels` | no | Exactly 4 labels. Default `Basic, Core, Advanced, Senior`. |
| `storage_key` | no | Keeps marks separate between sheets. Defaults to a slug of the title. Keep it stable when updating a sheet. |
| `ask` | no | Settings for Ask Claude; see below. Ask Claude is on by default. |
| `lang` | no | Language code of the content, e.g. `en` (default), `pt`, `uk`, `pt-BR`. Sets the page language and makes Ask Claude answer in it. |
| `labels` | no | Overrides the built-in card and scoring labels, for a non-English sheet or your team's wording; see below. |

## Ask Claude (optional)

```json
"ask": {
  "audience": "a middle frontend developer preparing for a React interview",
  "instructions": "Answer for React 19 unless asked. Prefer function components.",
  "starters": ["Explain it more simply", "Show it in code", "What is a common mistake here?", "Quiz me on this"],
  "max_words": 250,
  "model_tier": "default"
}
```

| Field | Notes |
|---|---|
| `enabled` | `false` leaves Ask Claude out of the page entirely. Default `true`. |
| `audience` | Who is reading, one phrase. Claude pitches its answers at this reader. |
| `instructions` | Extra guidance for every answer: versions to assume, what not to invent, tone. |
| `starters` | 2–6 one-click questions shown in the panel. Defaults to four general ones. |
| `max_words` | Answer length cap. Default 250. |
| `model_tier` | `quick`, `default` or `complex`. Use `complex` only for hard topics (system design, maths); it is slower. |

In a published artifact, answers come from Claude in the page (the artifact needs the `sample` capability). With `dictation` and `tts` declared too, the reader can speak the question and hear the answer. Opened as a plain file, Send copies a ready prompt and links to claude.ai instead.

## Labels (optional)

Write the content in the sheet's language, then translate the built-in labels with `labels`. Any key you leave out keeps its English default.

```json
"lang": "pt",
"labels": {
  "short_label": "Resposta-chave:",
  "summary": "Explicação completa, aprofundar, erros comuns",
  "followup": "Aprofundar",
  "pitfalls": "Erros comuns",
  "model": "Diga assim",
  "scores": ["Sei", "Inseguro", "Rever"],
  "tally": ["sei", "inseguro", "a rever"],
  "scored": "marcadas",
  "notes_label": "As minhas notas",
  "notes_placeholder": "Tópicos para rever, links, exemplos",
  "expect": "Resposta:",
  "question": "pergunta"
}
```

`scores` and `tally` take three strings in the order good, ok, bad. `question` is the word used for `[[q:id]]` links. The toolbar and the Ask Claude panel stay in English for now.

## Inline markup (every text field)

All text is HTML-escaped, so never write raw HTML. Use:

- `` `code` `` for inline code. Anything inside, including `<`, `>` and `&`, is shown literally.
- `**bold**`
- `[label](https://url)` for links (http/https only)
- `[[q:question-id]]` to refer to another question. It becomes "question 14", linked, with the correct number even after you reorder questions. Never type question numbers by hand.

## Blocks (for `body`, `primer.blocks`, `practice.blocks`, `scoring.blocks`)

A list whose items are either a plain string (a paragraph) or an object with exactly one key:

```json
[
  "A paragraph with `inline code` and **bold**.",
  {"h": "A subheading"},
  {"ul": ["first point", "second point"]},
  {"ol": ["step one", "step two"]},
  {"code": "const x = signal(0);\nx.set(1);"},
  {"table": {"head": ["Then", "Now"], "rows": [["`@Input()`", "`input()`"]]}},
  {"note": "A tinted callout box."}
]
```

`code` blocks are raw text: write real code with real `<` and `>`; the script escapes it. Use `\n` for new lines inside the JSON string.

## Primer (optional, recommended)

```json
"primer": {
  "nav": "Primer",
  "title": "Primer: read before the interview",
  "lede": "Background for you as the interviewer.",
  "blocks": [ ... ]
}
```

## Sections and questions

```json
"sections": [
  {
    "id": "hooks",
    "nav": "Hooks",
    "title": "Hooks and state",
    "lede": "One sentence on why this part matters for the role.",
    "questions": [
      {
        "id": "use-effect-deps",
        "title": "What does the `useEffect` dependency array do?",
        "level": 2,
        "short": "One or two sentences: the core of a correct answer.",
        "body": [ "...blocks: the full answer with an example..." ],
        "model_answer": "Optional. How a strong candidate would say it in 2–4 sentences.",
        "followup": "A deeper question, with its expected answer.",
        "pitfalls": ["Wrong belief or bad practice 1", "Wrong belief or bad practice 2"]
      }
    ]
  }
]
```

- Give every question an `id` and never change it: marks and saved answers are stored under it, and `[[q:id]]` links use it. Without one they are tied to the question's number and move when you reorder the sheet (the script warns).
- `level` is 1–4. It also sizes the section test in study mode. Order questions from lower to higher level inside each section; the script warns when the order goes down.
- `followup` and `pitfalls` take a string or a list of strings. A list renders as bullets.
- `model_answer` renders as a green box. Use it in study mode for almost every question; in interviewer mode only where the wording itself matters.

## Practice (optional, recommended)

```json
"practice": {
  "nav": "Code review task",
  "title": "Code review task: what's wrong here?",
  "lede": "Show one snippet and ask the candidate to find and fix the problem.",
  "items": [
    {"title": "Stale closure in an interval", "code": "useEffect(() => {\n  setInterval(() => setCount(count + 1), 1000);\n}, []);", "expect": "..."}
  ],
  "blocks": [{"h": "Live coding options"}, {"ul": ["...", "..."]}]
}
```

## Scoring (the notes box is always added)

```json
"scoring": {
  "lede": "How to read the marks.",
  "head": ["Level", "Typically shows"],
  "rows": [["Junior", "..."], ["**Solid middle**", "..."], ["Senior", "..."]],
  "blocks": ["Two questions that separate real experience from reading: [[q:upgrades]] and [[q:timezones]]."]
}
```

## Generation report

`usage` is written by `scripts/usage_report.py`; don't write it by hand. Each run (creating the sheet, then every update) holds tokens, cost, time and models, and the sheet shows the sum at the top. `"usage": {"show": false}` hides the report and the build warning about a missing one.

## Building

```bash
python scripts/build_sheet.py path/to/content.json -o path/to/sheet.html
```

The script prints warnings (level order, missing follow-ups, long titles) and errors (bad JSON, unknown `[[q:...]]` refs, duplicate ids). It refuses to write the file while there are errors. Fix and rerun.
