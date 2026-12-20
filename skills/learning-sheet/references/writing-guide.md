# Writing the questions

What makes a sheet useful: it separates people who have done the work from people who memorized definitions, and it teaches the reader *why*, not just *what*. Every rule below serves that.

## Anatomy of one question

| Part | Purpose | Good | Weak |
|---|---|---|---|
| `title` | The question as you'd ask it aloud | "Why doesn't this OnPush child update after `push()`?" | "OnPush" |
| `short` | The core of a correct answer in 1–2 sentences. The interviewer scans it while the candidate talks. | names the mechanism and the fix | a definition copied from docs |
| `body` | The full answer: mechanism, a code example, when to use what, trade-offs | 3–8 blocks, one realistic code sample | a wall of bullet points with no example |
| `followup` | One question that goes one level deeper, with its answer | tests whether they understand the mechanism | "Can you tell me more?" |
| `pitfalls` | What a weak answer sounds like, or the classic mistake | concrete wrong beliefs | "Doesn't know the topic" |
| `model_answer` | How a strong answer sounds when spoken, 2–4 sentences | first person, natural, includes one trade-off | reads like documentation |

Write the follow-up **with its expected answer** in the same string: `"\"Why not X?\" Because ..."`. An interviewer who isn't an expert in the topic needs the answer right there.

For questions built on a situation, see [scenario-questions.md](scenario-questions.md).

## Levels

| Level | Label | What it tests | Example (React) |
|---|---|---|---|
| 1 | Basic | Definitions a working developer uses daily | props vs state |
| 2 | Core | How it works + when to use what | `useEffect` dependencies and cleanup |
| 3 | Advanced | Mechanism, edge cases, performance, debugging | stale closures, why a memoized child still re-renders |
| 4 | Senior | Architecture, trade-offs, migrations, "tell me about a real case" | migrating class components and Redux to hooks and RTK Query in a large app |

Calibrate to the target role. Rough targets for the share of questions at each level (1 / 2 / 3 / 4):

| Role | Basic | Core | Advanced | Senior |
|---|---|---|---|---|
| Junior | 35% | 45% | 20% | 0% |
| Middle | 10% | 45% | 35% | 10% |
| Senior | 0% | 25% | 45% | 30% |

These are targets, not rules. A job with a specialist focus can lean further. But when most of a middle sheet ends up at level 3, check whether you're testing the role or showing off. The build script prints the actual split. Order questions from lower to higher level within each section so the interviewer can stop early.

## How many

- Full sheet: 35–45 questions in 6–8 sections, plus primer, practice and scoring. This is the default.
- Quick sheet (user asks for "a few questions" or a short interview): 10–15 questions in 3–4 sections. Keep the primer short.
- Never pad. A section with 3 strong questions beats one with 8 generic ones.

## Sections

A good sheet usually has, in this order:

1. **Primer** (not scored): why teams choose this technology and its honest trade-offs; "what changed recently" if the reader has been away from it; a table mapping main concepts to use cases. This is where the user's explicit learning asks go (for example "explain main benefits", "where signals fit").
2. **Fundamentals**: warm-up.
3. **3–5 core topic sections** from `topic-maps.md`, adjusted to the role.
4. **Job scenarios** (when a job description is given): one question per real responsibility in the description, asked as a scenario ("How would you build a server-side paginated table with filters?").
5. **Quality and cross-cutting**: testing, security, performance, accessibility, observability, as relevant.
6. **Practice**: 4–6 buggy snippets with the fix, plus 3–4 live coding options.
7. **Scoring**: a level rubric and the two or three questions that best separate real experience from reading.

## Using the user's context

This is what makes a sheet better than a generic list:

- **Job description:** extract each responsibility and focus area; make sure every one maps to at least one question; add a table in the scoring or primer section showing "requirement → questions".
- **The user's own project** (a repo in the working directory, or one they describe): mention concrete things from it in the primer or in follow-ups ("your app uses NGXS behind facades: a good talking point"). Only state what you actually saw in the code.
- **The conversation so far:** if you already explained topics in this conversation, reuse those explanations and examples. The user liked them.
- **Their gap:** "I haven't used Angular for 1.5 years" means a "what changed since version X" table in the primer and more weight on new APIs.

## Mode differences

| | Interviewer | Study |
|---|---|---|
| Voice of `short` | what to listen for | the answer itself |
| `pitfalls` | red flags in a candidate's answer | mistakes you might make |
| `model_answer` | only where wording matters | on almost every question, so the reader can practice saying it |
| `plan` | timed interview plan (60 min) | day-by-day study plan |
| Practice | "show this snippet to the candidate" | "find the bug yourself, then check the answer" |
| Scoring | level rubric for the candidate | self-assessment: what "ready" looks like |

## Accuracy

These sheets get used in real interviews, so a wrong fact costs the user credibility.

- Version-specific claims (which version added or deprecated something, what is the default now, pricing, service limits) are where mistakes happen. State only what you're confident about. When unsure, either check (web search or official docs, if available) or phrase it without the exact version.
- Cloud services get renamed often (Azure AD → Entra ID, CodeCommit closed to new customers). Use current names and mention the old name once if people still use it.
- Code samples must compile or run as written. Use current idioms (for example standalone Angular, React function components, .NET minimal hosting) unless the question is about the old way.
- Refer to other questions only through `[[q:id]]`, never by typing a number.
- Keep claims about the user's project to what you actually saw.

## Writing style

- Plain, direct sentences. The reader may not be a native English speaker; avoid idioms.
- Explain *why* before *what*. "`switchMap` cancels the previous request, so a slow old response can't overwrite a newer one" beats "`switchMap` is used for search".
- One realistic example per question, taken from the role's world (expenses, orders, invoices, tickets), not `foo`/`bar`.
- No filler: no "great question", no "it's worth noting".
