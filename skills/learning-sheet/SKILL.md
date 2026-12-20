---
name: learning-sheet
description: Builds an interactive interview or study sheet as an HTML page for any technology (Angular, React, C#/.NET, Azure, AWS, Node, SQL, Kubernetes, system design, ...). Each sheet has 10–45 questions ordered by difficulty, short and full answers, follow-ups, red flags or common mistakes, code examples, a code review task, a primer, and scoring or self-check buttons. Use this skill whenever the user wants to prepare for a technical interview (as the interviewer or the candidate), asks for interview questions with answers, a cheat sheet, a study guide, a "learning page", or wants to turn a job description into interview questions, even if they don't say "sheet". Also use it to update or extend a sheet made earlier.
---

# Learning sheet

Builds a single HTML page that an interviewer keeps open during an interview, or a learner uses to prepare. The page has a sticky search and difficulty filter, numbered question cards with a visible short answer and an expandable full answer, marks saved in the browser, a notes box, and dark mode.

You write the content as JSON; `scripts/build_sheet.py` renders it into `assets/template.html`. This split exists so you spend effort on the questions, not on HTML, and so escaping, numbering and cross-references can't break.

## Workflow

### 1. Settle the inputs

Take what you can from the conversation first. Ask only for what's missing and actually changes the result, in one short message (or one AskUserQuestion call):

| Input | Default if not given |
|---|---|
| Technology and role, e.g. "React, middle frontend developer" | required |
| Mode: **interviewer** (user runs the interview) or **study** (user prepares for one) | infer from wording: "I will interview..." → interviewer, "I have an interview..." → study; ask if unclear |
| Level: junior / middle / senior | middle |
| Job description or focus areas | none; if given, it drives a "Job scenarios" section |
| Size | full sheet (35–45 questions); "a few questions" → quick sheet (10–15) |
| The user's own background | from the conversation; e.g. "haven't used Angular for 1.5 years" → add "what changed since" to the primer |

If the working directory is a project in this technology, skim its manifest (package.json, .csproj, etc.) and a few representative files. Real details from the user's own project make the best talking points ("your app uses NGXS behind facades"). Mention only what you saw. If the project uses a different technology than the sheet, ignore it. It says nothing reliable about the user's background, so don't mention it on the page.

### 2. Plan the outline

Read `references/writing-guide.md` (how to write each question, levels, mode differences, accuracy rules) and the matching part of `references/topic-maps.md`. For a certification, a study sheet, or any sheet with scenarios, also read `references/scenario-questions.md`: the question pattern, the families of tempting wrong answers, and a fairness check. Then decide:
- the sections (primer, fundamentals, 3–5 core topics, job scenarios if there's a job description, quality, practice, scoring);
- the questions per section, ordered from easier to harder;
- what goes in the primer: the user's explicit learning asks ("explain the main benefits", "where signals fit"), a "what changed" table if relevant.

If this conversation already covered topics in depth, reuse those explanations and examples. That's usually what the user wants on the page.

### 3. Write the content JSON

Follow `references/content-format.md` exactly. If the user wants the sheet in another language, write the content in that language and set `lang` and `labels` (see the Labels section there). Copy the structure from one example, and read only the one that fits: `assets/example-study-sheet.json` (study mode, 12 scenario questions about building with Claude, at the quality to aim for) or `assets/sample-content.json` (interviewer mode, short). Take the structure, not the topics. Set `usage` aside: the examples hide it, a real sheet gets it in step 5b.

Save it where the user can find it again, so the sheet can be updated later: `~/learning-sheets/<slug>/content.json` (for example `~/learning-sheets/react-middle-interview/content.json`), unless the user names another folder. Tell the user the path at the end.

For a full sheet the JSON is large. Write it in one go if you can. Otherwise write the first sections, then extend the file with edits. Keep the JSON valid.

### 3b. Set up Ask Claude

Every sheet gets **Ask Claude**: a button on each card, a button that appears on selected text, and a floating button for the whole sheet. Each opens a panel (beside the sheet on a wide screen) where the reader asks follow-up questions, typed or spoken. In study mode every section also has "Test me on this section": 3–5 questions for an introductory section, up to 12 for a harder or longer one, sized from the question levels, so set levels honestly. Claude gets the sheet's title, intro, section list and primer, plus the card or selection the reader is on, so it answers in the context of the topic. Answers can be saved under their card or copied as a request to update the sheet.

Tune it with the optional `ask` block in the content JSON (see `references/content-format.md`). Set `audience` from what you know about the user, for example "a frontend developer moving from Angular to React". Add 3–5 `starters` that suit the mode: in study mode "Quiz me on this", "Show it in code"; in interviewer mode "What would a strong answer add?", "Give me a harder follow-up". Use `instructions` for anything the topic needs, such as "answer for .NET 8 unless asked", or "the sheet documents the user's own library: don't invent APIs it does not list".

### 4. Build

```bash
python3 <skill-dir>/scripts/build_sheet.py ~/learning-sheets/<slug>/content.json -o ~/learning-sheets/<slug>/<slug>.html
```

It needs Python 3.8 or later and no packages. On Windows use `py -3` if `python3` isn't found (plain `python` is often the Microsoft Store placeholder). Fix every error the script reports (it won't write the file otherwise), and look at the warnings: level order, missing follow-ups, long titles. The script prints the question count by level; check it matches the plan.

### 5. Accuracy pass

Before publishing, reread every version number, "default since", "deprecated in", pricing and service-limit claim. Keep only what you're confident about. Check with web search or official docs if they're available, or rephrase without the exact version. People use these sheets in real interviews, and one wrong fact undermines the whole page.

### 5b. Measure the cost

Every sheet shows a generation report at the top: tokens, time and estimated cost. When the content is final, run this and then build again (step 4):

```bash
python3 <skill-dir>/scripts/usage_report.py ~/learning-sheets/<slug>/content.json
```

It reads the local Claude Code session log, counts from the last time this skill was called (subagents included), and writes the numbers into the content JSON. If it says the skill was not called, pass `--since` with the ISO time the request came in. Never write or estimate these numbers yourself. If there is no session log, set `"usage": {"show": false}` and tell the user the cost couldn't be measured. Use the same setting if the user doesn't want the cost on a sheet they share.

### 6. Publish

If the sheet used details of the user's project, employer or background, say so, so they can check it before sharing.

- **If the artifact tools are available** (claude.ai or the Claude desktop app with artifacts): publish the built HTML as a private artifact. Follow the Artifact tool's own instructions . The template already satisfies the page contract: tokens with dark mode, Google Fonts only, no external scripts, and it works at phone width. So don't redesign it. Use `icon` "book" (study) or "checklist" (interviewer), and pass the sheet's one-sentence `description`.
  Then give the page its capabilities: call `declare_capabilities` with `{"sample": {}, "dictation": {}, "tts": {}}` right after the first publish (a page is published first, then declared). `sample` lets **Ask Claude** answer in place, `dictation` and `tts` add voice; where voice is not available its buttons stay hidden. An existing sheet keeps what it has; check with `read_declaration`, and pass the whole list when you add to it. Skip this only if the sheet sets `"ask": {"enabled": false}`.
- **Otherwise** (plain Claude Code, no artifact tools): give the user the file path, or send the file if a file-sending tool exists. It opens in any browser. There Ask Claude cannot call Claude, so it copies a ready prompt (the question plus the card's text and the sheet's context) and links to claude.ai.

### 7. Report back

Keep it short: the link or path, what it cost (the total from the generation report), what's in the sheet (sections and question count), how to use it (filters, Expand all, marks and Reset, Quiz mode in study mode, Ask Claude on each card or on selected text or code, the section tests in study mode, and saving an answer under its card), where the content JSON is saved, and the two or three questions that best separate real experience from reading.

## Updating an existing sheet

When the user asks to add, change or remove questions in a sheet made earlier:
1. Find its `content.json` (the path given before, or look in `~/learning-sheets/`). If it's lost but the artifact exists, read the artifact and rebuild the JSON from it.
2. Edit the JSON. Keep `storage_key` and question `id`s unchanged so the user's saved marks and answers still match: they are stored by question `id`, wherever the question moves. New questions get new ids; a question without an `id` is tracked by its number, so give every question one.
3. Run `usage_report.py` (it adds this update as a new run), rebuild, then republish to the **same** artifact (same file path in this conversation, or pass its `url`), so the link stays the same.

## Why the page looks the way it does

The design is fixed on purpose: the user wants every sheet to work the same way, so they can switch between an Angular and an Azure sheet without relearning the page. Vary only `palette`, so different sheets are easy to tell apart. If the user asks for a design change, don't edit the installed plugin (an update overwrites it): suggest changing `assets/template.html` in a fork of the plugin repo, and tell them that it affects every future sheet.
