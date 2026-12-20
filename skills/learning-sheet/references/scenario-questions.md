# Scenario questions and tests

How to write questions that ask "what would you do here?" instead of "what is X?". The patterns come from a 100-question practice bank for an AI architecture certification, where each question was reviewed. Use them for certification sheets, "Job scenarios" sections, and every question at level 3 or 4.

`assets/example-study-sheet.json` is a complete sheet written this way (12 questions, four sections, primer, practice, self-assessment). Copy its structure; write your own questions.

## The pattern: system, constraint, symptom

| Part | What it gives | Example |
|---|---|---|
| **System** | What is being built, one sentence | A support agent can issue refunds. |
| **Constraint** | What must always hold, or what is limited | Refunds above 200 EUR need a human. |
| **Symptom** | What goes wrong today, with a number or a quote | It sometimes refunds 300 EUR when customers insist. |
| **Ask** | One decision | What do you change? |

The symptom carries the question. It points at exactly one cause, and it makes a memorised definition useless.

| Weak | Strong |
|---|---|
| "What is prompt caching?" | "Caching is on, but `cache_read_input_tokens` is always 0. The prompt starts with the current time. Why?" |
| "How do you handle tool errors?" | "When the order service times out, `lookup_orders` returns an empty list and the agent says the order doesn't exist. What do you change?" |
| "When would you use an agent?" | "A team wants an agent that reads two fields from 5,000 PDFs every night. What do you recommend?" |

Keep a definition question only at level 1, one or two per section, as a warm-up.

## Answers: cause, fix, why the tempting fix fails

- `short`: the fix and the reason in one or two sentences.
- `body`: the mechanism first, then code that shows the fix. When two options look alike, add a table "symptom → fix".
- `pitfalls`: the **tempting wrong fixes**, each with the reason it fails. These teach more than the right answer does, because they are what a reasonable person tries first.
- `followup`: change one condition so that the answer changes ("The limit now depends on the customer's country. Where does the rule live?").

## Families of tempting wrong answers

Use them to write `pitfalls`. They apply far beyond AI topics; adapt the wording to the technology.

| Family | How it sounds | What is right |
|---|---|---|
| Ask instead of enforce | "Add a rule to the prompt / the wiki / the code review checklist" | Enforce in code what must always hold |
| No limit | "Retry until it works" | A cap, plus a defined path when it is reached |
| Retry without new information | "Run it again" | Find out what failed, pass it on, retry only what can succeed |
| Hide the failure | "Return an empty list", "catch and continue" | A clear error that says what happened and what to do next |
| Too big | "Add an orchestrator", "rewrite it", "use a larger model / server" | The smallest change that removes the cause |
| Too small | "It's 97% correct, remove the review" | Measure by segment, keep a person on costly mistakes |
| Wrong place | "Put it at the top", "keep it in the client" | Put it where the mechanism needs it |

## Is the question fair?

Check every question before building:

1. It can be answered from its own text. No "the function above", no system that was only described in another card.
2. Its subject is taught in the sheet: the primer, its own body, or an earlier question. If not, teach it there or change the question.
3. One answer is clearly best, and you can say why the second best is worse.
4. Numbers and names are concrete (200 EUR, 5,000 PDFs, `issue_refund`), and nothing in the title gives the answer away.

## Structure of an exam sheet

- One section per exam domain. Share the questions by domain weight: a 27% domain gets about 27% of them. Give weights and pass marks only from the official guide, or say where they come from.
- Primer: a map of the domains, then the few rules that answer most questions.
- If the exam uses fixed scenarios, reuse two or three systems across the sheet, so the reader learns a system once and meets it from different sides. Still describe it in each question, in one sentence.
- Practice: three to five short snippets, each with one bug from the families above.
- Scoring: what "ready" looks like per domain, and the two or three questions that best show real experience.
- **Never copy real exam questions**, and don't present yours as official ones. Write your own from the public topic list.

## Section tests

In study mode "Test me on this section" builds its questions from the section's cards: about 3–5 for a short introductory section, up to 12 for a long or hard one. You make that test better through the cards:

- set levels honestly, because they set the test's length and difficulty;
- put the wrong fixes in `pitfalls`, because they become the checks on the reader's answer;
- add `ask.instructions` when the exam has a style, for example "Ask scenario questions: a system, a constraint and a symptom. After each answer, say which tempting fix fails and why."
