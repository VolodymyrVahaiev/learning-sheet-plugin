#!/usr/bin/env python3
"""Build a learning / interview sheet HTML page from a content JSON file.

Usage:
    python build_sheet.py content.json [-o sheet.html]

The content format is documented in references/content-format.md.
Text fields use a small inline markup (see inline()):
    `code`          -> <code>, contents escaped
    **bold**        -> <b>
    [text](https://url) -> link
    [[q:some-id]]   -> "question N", linked to that question
Everything else is HTML-escaped, so authors never write raw HTML.
Code blocks ({"code": "..."}) are escaped automatically.

Exit code 1 on errors (bad JSON, unknown refs, duplicate ids). Warnings are printed but don't fail.
"""
import argparse
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "template.html")
ASK_ADDON = os.path.join(os.path.dirname(TEMPLATE), "ask.html")
TOP_KEYS = ("title", "description", "storage_key", "mode", "levels", "palette", "eyebrow", "h1", "intro",
            "plan", "search_placeholder", "primer", "sections", "practice", "scoring", "ask", "lang", "labels", "usage")
LABEL_KEYS = ("short_label", "summary", "followup", "pitfalls", "model", "scored", "notes_label",
              "notes_placeholder", "expect", "question", "scores", "tally")
QUESTION_WORD = ["question"]
ASK_KEYS = ("enabled", "audience", "instructions", "starters", "max_words", "model_tier")

PALETTES = {
    # name: (accent, accent-soft, accent-dark, accent-soft-dark)
    "teal": ("#0e6b74", "#e3f1f2", "#5cc0c8", "#163338"),
    "indigo": ("#3d4db7", "#e8eafa", "#8f9cf0", "#1f2547"),
    "amber": ("#8f5600", "#f7ecd9", "#e7a94a", "#33260f"),
    "green": ("#2f6f3e", "#e4f1e7", "#6cc585", "#173222"),
    "rose": ("#a8325e", "#f8e4ec", "#ec87ab", "#3a1a27"),
    "violet": ("#6a3fb5", "#efe8fa", "#b69af0", "#2a1f45"),
    "slate": ("#3e5a7a", "#e6edf5", "#8fb0d6", "#1c2838"),
}

USAGE_KINDS = (("input", "New input"), ("cache_write", "Saved to cache"), ("cache_read", "Re-read from cache"),
               ("output", "Written by Claude"))

MODES = {
    "interviewer": {
        "short_label": "Listen for:",
        "summary": "Full answer, follow-up, red flags",
        "followup": "Follow-up",
        "pitfalls": "Red flags",
        "model": "Strong answer sounds like",
        "scores": [("good", "Strong"), ("ok", "Partial"), ("bad", "Weak")],
        "tally": [("tGood", "g", "strong"), ("tOk", "w", "partial"), ("tBad", "x", "weak")],
        "scored": "scored",
        "notes_label": "Notes on this candidate",
        "notes_placeholder": "Strengths, gaps, follow-up topics, overall impression",
        "quiz": False,
    },
    "study": {
        "short_label": "Key answer:",
        "summary": "Full explanation, go deeper, common mistakes",
        "followup": "Go deeper",
        "pitfalls": "Common mistakes",
        "model": "Say it like this",
        "scores": [("good", "Know it"), ("ok", "Shaky"), ("bad", "Review")],
        "tally": [("tGood", "g", "known"), ("tOk", "w", "shaky"), ("tBad", "x", "to review")],
        "scored": "checked",
        "notes_label": "My notes",
        "notes_placeholder": "Topics to revisit, links, examples from my own projects",
        "quiz": True,
    },
}

DEFAULT_LEVELS = ["Basic", "Core", "Advanced", "Senior"]

errors = []
warnings = []
qnum_by_id = {}


def esc(s):
    return html.escape(str(s), quote=True)


def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")
    return s or "sheet"


def inline(text):
    """Escape text, then apply the small inline markup."""
    if text is None:
        return ""
    text = str(text)
    codes = []

    def keep_code(m):
        codes.append("<code>" + esc(m.group(1)) + "</code>")
        return "\x00%d\x00" % (len(codes) - 1)

    text = re.sub(r"`([^`]+)`", keep_code, text)
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    def link(m):
        label, url = m.group(1), m.group(2)
        if not re.match(r"^https?://", html.unescape(url)):
            warnings.append("link without http(s) scheme kept as text: %s" % html.unescape(url))
            return label
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)

    def ref(m):
        qid = m.group(1)
        n = qnum_by_id.get(qid)
        if n is None:
            errors.append("unknown question reference [[q:%s]]" % qid)
            return QUESTION_WORD[0] + " ?"
        return '<a href="#q%d">%s %d</a>' % (n, esc(QUESTION_WORD[0]), n)

    text = re.sub(r"\[\[q:([A-Za-z0-9_-]+)\]\]", ref, text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)
    return text


def items_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def render_blocks(blocks, where):
    out = []
    for b in items_list(blocks):
        if isinstance(b, str):
            out.append("<p>%s</p>" % inline(b))
            continue
        if not isinstance(b, dict) or len(b) != 1:
            errors.append("%s: each block must be a string or an object with exactly one key, got %r" % (where, b))
            continue
        kind, val = next(iter(b.items()))
        if kind == "p":
            out.append("<p>%s</p>" % inline(val))
        elif kind == "h":
            out.append("<h3>%s</h3>" % inline(val))
        elif kind in ("ul", "ol"):
            lis = "".join("<li>%s</li>" % inline(i) for i in items_list(val))
            out.append("<%s>%s</%s>" % (kind, lis, kind))
        elif kind == "code":
            out.append("<pre><code>%s</code></pre>" % esc(str(val).rstrip("\n")))
        elif kind == "table":
            head = "".join("<th>%s</th>" % inline(h) for h in val.get("head", []))
            rows = "".join(
                "<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in row)
                for row in val.get("rows", [])
            )
            out.append('<div class="tbl"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (head, rows))
        elif kind == "note":
            out.append('<div class="box fu"><p>%s</p></div>' % inline(val))
        else:
            errors.append("%s: unknown block type '%s'" % (where, kind))
    return "\n".join(out)


def render_box(cls, title, value):
    vals = items_list(value)
    if not vals:
        return ""
    if len(vals) == 1:
        body = "<p>%s</p>" % inline(vals[0])
    else:
        body = "<ul>%s</ul>" % "".join("<li>%s</li>" % inline(v) for v in vals)
    return '<div class="box %s"><h4>%s</h4>%s</div>' % (cls, esc(title), body)


def short_count(n):
    if n >= 999500:
        return "%.1fM" % (n / 1e6)
    return "%dK" % round(n / 1e3) if n >= 1000 else str(n)


def money(x):
    return "$%.2f" % x if x >= 0.01 or not x else "under $0.01"


def render_usage(usage):
    """The generation report at the top of the sheet; the numbers come from scripts/usage_report.py."""
    runs = usage.get("runs") or []
    tokens = {k: sum(r["tokens"].get(k, 0) for r in runs) for k, _ in USAGE_KINDS}
    cost = {k: sum(r["cost"].get(k, 0) for r in runs) for k, _ in USAGE_KINDS}
    searches = sum(r.get("web_searches", 0) for r in runs)
    total = sum(r["total_cost"] for r in runs)
    models = {}
    for r in runs:
        for name, m in r["models"].items():
            have = models.setdefault(name, {"requests": 0, "tokens": 0, "cost": 0})
            have["requests"] += m["requests"]
            have["tokens"] += m["tokens"]
            have["cost"] = None if m["cost"] is None or have["cost"] is None else have["cost"] + m["cost"]

    def table(head, rows):
        return '<div class="tbl"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
            "".join("<th>%s</th>" % h for h in head),
            "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % esc(c) for c in row) for row in rows))

    kinds = [(label, format(tokens[k], ","), money(cost[k])) for k, label in USAGE_KINDS]
    if searches:
        kinds.append(("Web searches", "%d searches" % searches, money(total - sum(cost.values()))))
    kinds.append(("Total", format(sum(tokens.values()), ","), money(total)))
    by_model = [(name, m["requests"], format(m["tokens"], ","), "price unknown" if m["cost"] is None else money(m["cost"]))
                for name, m in sorted(models.items(), key=lambda kv: -(kv[1]["cost"] or 0))]
    body = table(("Tokens", "Count", "Cost"), kinds) + table(("Model", "Requests", "Tokens", "Cost"), by_model)
    if len(runs) > 1:
        body += table(("Run", "Started", "Time", "Cost"), [
            ("Created" if i == 0 else "Update %d" % i, r["started"][:10], "%d min" % r["minutes"], money(r["total_cost"]))
            for i, r in enumerate(runs)])
    note = ("An estimate at Anthropic API list prices of %s. On a Claude subscription this work counts toward your "
            "plan's usage limits instead. Not counted: the last steps after the report was made, and helper calls the "
            "session log has no token counts for, such as summarising web pages." % runs[-1]["prices_date"])
    if any(m["cost"] is None for m in models.values()):
        note = "The total leaves out models with an unknown price. " + note
    return ('<details class="usage"><summary><b>Generation report</b> <span>about %s</span><span>%s tokens</span>'
            '<span>%d min</span><span>%d requests</span></summary><div class="tables">%s</div><p>%s</p></details>' % (
                money(total), short_count(sum(tokens.values())), sum(r["minutes"] for r in runs),
                sum(r["requests"] for r in runs), body, esc(note)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content", help="content JSON file")
    ap.add_argument("-o", "--out", help="output HTML path (default: next to the JSON, same name .html)")
    args = ap.parse_args()

    try:
        with open(args.content, encoding="utf-8") as f:
            data = json.load(f)
    except OSError as e:
        print("ERROR: cannot read %s: %s" % (args.content, e.strerror or e))
        return 1
    except json.JSONDecodeError as e:
        print("ERROR: content is not valid JSON: %s" % e)
        return 1
    if not isinstance(data, dict):
        print("ERROR: content must be a JSON object, got %s" % type(data).__name__)
        return 1
    for key in data:
        if key not in TOP_KEYS:
            warnings.append("unknown top-level key %r (choices: %s)" % (key, ", ".join(TOP_KEYS)))

    mode_name = data.get("mode", "interviewer")
    if mode_name not in MODES:
        errors.append("mode must be 'interviewer' or 'study', got %r" % mode_name)
        mode_name = "interviewer"
    mode = dict(MODES[mode_name])
    mode["expect"] = "Expect:" if mode_name == "interviewer" else "Answer:"
    mode["question"] = "question"
    lang = data.get("lang", "en")
    if not isinstance(lang, str) or not re.fullmatch(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*", lang):
        errors.append("lang must be a language code such as 'en', 'pt' or 'pt-BR', got %r" % (lang,))
        lang = "en"
    labels = data.get("labels") or {}
    if not isinstance(labels, dict):
        errors.append("labels must be an object")
        labels = {}
    for key, val in labels.items():
        if key not in LABEL_KEYS:
            warnings.append("unknown labels key %r (choices: %s)" % (key, ", ".join(LABEL_KEYS)))
        elif key in ("scores", "tally"):
            if not (isinstance(val, list) and len(val) == 3 and all(isinstance(v, str) for v in val)):
                errors.append("labels.%s must be a list of 3 strings (good, ok, bad)" % key)
            elif key == "scores":
                mode["scores"] = [(k, v) for (k, _), v in zip(mode["scores"], val)]
            else:
                mode["tally"] = [(t, c, v) for (t, c, _), v in zip(mode["tally"], val)]
        elif not isinstance(val, str):
            errors.append("labels.%s must be a string" % key)
        else:
            mode[key] = val
    QUESTION_WORD[0] = mode["question"]
    levels = data.get("levels") or DEFAULT_LEVELS
    if len(levels) != 4:
        errors.append("levels must have exactly 4 labels")
        levels = DEFAULT_LEVELS
    palette_name = data.get("palette", "teal")
    if palette_name not in PALETTES:
        warnings.append("unknown palette %r, using teal (choices: %s)" % (palette_name, ", ".join(PALETTES)))
        palette_name = "teal"
    accent = PALETTES[palette_name]

    title = data.get("title") or "Learning Sheet"
    if len(title.split()) > 5:
        warnings.append("title has more than 5 words; keep it a short name, put the explanation in 'description'")

    # pass 1: number questions and collect ids, so [[q:id]] refs resolve anywhere
    sections = data.get("sections") or []
    if not isinstance(sections, list) or not sections:
        errors.append("'sections' must be a non-empty list of sections with questions")
        sections = []
    n = 0
    seen_sec = set()
    for si, sec in enumerate(sections):
        sid = sec.get("id") or slug(sec.get("title", "section-%d" % si))
        if sid in seen_sec:
            errors.append("duplicate section id %r" % sid)
        seen_sec.add(sid)
        sec["_id"] = sid
        for q in sec.get("questions") or []:
            n += 1
            q["_n"] = n
            qid = q.get("id")
            if qid:
                if qid in qnum_by_id:
                    errors.append("duplicate question id %r" % qid)
                qnum_by_id[qid] = n
    total = n

    main_parts = []

    primer = data.get("primer")
    if primer:
        main_parts.append(
            '<section id="primer" data-title="%s">\n  <h2>%s</h2>\n  %s\n  <div class="prose">\n%s\n  </div>\n</section>'
            % (
                esc(primer.get("nav", "Primer")),
                inline(primer.get("title", "Primer")),
                '<p class="lede">%s</p>' % inline(primer["lede"]) if primer.get("lede") else "",
                render_blocks(primer.get("blocks"), "primer"),
            )
        )

    for sec in sections:
        sid = sec["_id"]
        qs_html = []
        prev_level = 0
        for q in sec.get("questions") or []:
            qn = q["_n"]
            where = "question %d (%s)" % (qn, q.get("title", "?"))
            lvl = q.get("level", 2)
            if lvl not in (1, 2, 3, 4):
                errors.append("%s: level must be 1-4" % where)
                lvl = 2
            if lvl < prev_level:
                warnings.append("%s: level %d after level %d; order questions easier to harder within a section" % (where, lvl, prev_level))
            prev_level = lvl
            for field in ("title", "short"):
                if not q.get(field):
                    errors.append("%s: missing '%s'" % (where, field))
            if not q.get("id"):
                warnings.append("%s: no 'id'; its marks move to another question if you reorder the sheet" % where)
            if not q.get("body"):
                warnings.append("%s: no 'body' (full answer)" % where)
            if not q.get("followup"):
                warnings.append("%s: no 'followup'" % where)
            if not q.get("pitfalls"):
                warnings.append("%s: no 'pitfalls'" % where)

            full = render_blocks(q.get("body"), where)
            full = '<div class="full-body">\n%s\n</div>' % full if full else ""
            boxes = "".join([
                render_box("say", mode["model"], q.get("model_answer")),
                render_box("fu", mode["followup"], q.get("followup")),
                render_box("rf", mode["pitfalls"], q.get("pitfalls")),
            ])
            if boxes:
                boxes = '<div class="full-side">%s</div>' % boxes
            buttons = "".join('<button data-s="%s">%s</button>' % (k, esc(lbl)) for k, lbl in mode["scores"])
            qs_html.append(
                '<article class="q" id="q%d" data-key="%s" data-level="%d">\n'
                '  <div class="q-head"><span class="q-num">%d</span><h3>%s</h3>'
                '<span class="lvl" data-l="%d"><span class="pips"><i></i><i></i><i></i><i></i></span>%s</span></div>\n'
                '  <p class="short"><b>%s</b> <span class="ans">%s</span></p>\n'
                '  <details><summary>%s</summary><div class="full%s">\n%s\n%s\n  </div></details>\n'
                '  <div class="score" role="group" aria-label="Mark question %d">%s</div>\n'
                '</article>'
                % (qn, esc("q:%s" % q["id"] if q.get("id") else "q%d" % qn), lvl, qn, inline(q.get("title")), lvl, esc(levels[lvl - 1]),
                   esc(mode["short_label"]), inline(q.get("short")),
                   esc(mode["summary"]), " two" if full and boxes else "", full, boxes, qn, buttons)
            )
        main_parts.append(
            '<section id="%s" data-title="%s">\n  <h2>%s</h2>\n  %s\n  <div class="qs">\n%s\n  </div>\n</section>'
            % (sid, esc(sec.get("nav") or sec.get("title", sid)), inline(sec.get("title", sid)),
               '<p class="lede">%s</p>' % inline(sec["lede"]) if sec.get("lede") else "",
               "\n".join(qs_html))
        )

    practice = data.get("practice")
    if practice:
        parts = []
        for i, item in enumerate(practice.get("items") or [], 1):
            parts.append("<h3>%d. %s</h3>" % (i, inline(item.get("title", ""))))
            if item.get("code"):
                parts.append("<pre><code>%s</code></pre>" % esc(str(item["code"]).rstrip("\n")))
            if item.get("expect"):
                parts.append("<p><b>%s</b> %s</p>" % (esc(mode["expect"]), inline(item["expect"])))
        parts.append(render_blocks(practice.get("blocks"), "practice"))
        main_parts.append(
            '<section id="practice" data-title="%s">\n  <h2>%s</h2>\n  %s\n  <div class="prose">\n%s\n  </div>\n</section>'
            % (esc(practice.get("nav", "Practice")), inline(practice.get("title", "Practice")),
               '<p class="lede">%s</p>' % inline(practice["lede"]) if practice.get("lede") else "",
               "\n".join(parts))
        )

    scoring = data.get("scoring") or {}
    sc_parts = [render_blocks(scoring.get("blocks"), "scoring")]
    if scoring.get("rows"):
        sc_parts.insert(0, render_blocks([{"table": {"head": scoring.get("head", ["Level", "Typically shows"]), "rows": scoring["rows"]}}], "scoring"))
    sc_parts.append('<label for="notes"><b>%s</b> (saved in this browser only)</label>\n<textarea id="notes" placeholder="%s"></textarea>'
                    % (esc(mode["notes_label"]), esc(mode["notes_placeholder"])))
    main_parts.append(
        '<section id="scoring" data-title="%s">\n  <h2>%s</h2>\n  %s\n  <div class="prose">\n%s\n  </div>\n</section>'
        % (esc(scoring.get("nav", "Scoring & notes" if mode_name == "interviewer" else "Progress & notes")),
           inline(scoring.get("title", "Scoring and notes" if mode_name == "interviewer" else "Progress and notes")),
           '<p class="lede">%s</p>' % inline(scoring["lede"]) if scoring.get("lede") else "",
           "\n".join(p for p in sc_parts if p))
    )

    plan = data.get("plan") or []
    plan_html = ""
    if plan:
        plan_html = '<div class="plan">%s</div>' % "".join(
            "<span><b>%s</b> %s</span>" % (esc(a), inline(b)) for a, b in plan
        )

    chips = "\n      ".join(
        '<button class="chip" data-level="%d" aria-pressed="true">%s</button>' % (i + 1, esc(l))
        for i, l in enumerate(levels)
    )
    tally = '<span><b id="tScored">0</b> %s</span>' % esc(mode["scored"]) + "".join(
        '<span class="%s"><b id="%s">0</b> %s</span>' % (cls, tid, esc(lbl)) for tid, cls, lbl in mode["tally"]
    )
    quiz_btn = '<button class="btn" id="quiz" aria-pressed="false">Quiz mode</button>' if mode["quiz"] else ""

    with open(TEMPLATE, encoding="utf-8") as f:
        page = f.read()
    ask_cfg = data.get("ask") or {}
    if not isinstance(ask_cfg, dict):
        errors.append("ask must be an object")
        ask_cfg = {}
    for key in ask_cfg:
        if key not in ASK_KEYS:
            warnings.append("unknown ask key %r (choices: %s)" % (key, ", ".join(ASK_KEYS)))
    if ask_cfg.get("model_tier") not in (None, "quick", "default", "complex"):
        errors.append("ask.model_tier must be quick, default or complex")
    ask_html = ""
    if ask_cfg.get("enabled", True):
        with open(ASK_ADDON, encoding="utf-8") as f:
            ask_html = f.read()
        public = {k: v for k, v in ask_cfg.items() if k != "enabled"}
        public["mode"] = mode_name
        public["lang"] = lang
        ask_html = ask_html.replace("__ASK_CONFIG__", json.dumps(public, ensure_ascii=False).replace("<", chr(92) + "u003c"))

    tips = []
    if ask_html:
        tips += [("Select any text or code", "Press Ask Claude beside it. <span id=\"askHow\">Claude gets the question you're on, so you don't explain the context.</span>"),
                 ("Keep the answers you need", "Ask follow-ups, then save an answer under its card.")]
        if mode_name == "study":
            tips.append(("Test yourself", "Each section has its own test; harder sections ask more. Quiz mode hides the answers."))
    elif mode_name == "study":
        tips.append(("Test yourself", "Quiz mode hides the answers until you click them."))
    tips.append(("Find and track", "Search, filter by level and mark each question. Marks stay in this browser."))
    tips_html = '<div class="tips" id="tips"><ul>%s</ul><button type="button" id="tipsClose">Got it</button></div>' % "".join(
        "<li><b>%s</b>%s</li>" % tip for tip in tips)

    usage = data.get("usage") or {}
    usage_html = ""
    if not isinstance(usage, dict):
        errors.append("usage must be an object written by scripts/usage_report.py")
    elif usage.get("show", True):
        if usage.get("runs"):
            try:
                usage_html = render_usage(usage)
            except (KeyError, TypeError, AttributeError) as e:
                errors.append("usage.runs is broken (%r); run scripts/usage_report.py again" % e)
        else:
            warnings.append("no generation report; run scripts/usage_report.py on this file, then build again")

    replacements = {
        "__USAGE__": usage_html,
        "__ASK__": ask_html,
        "__TITLE__": esc(title),
        "__LANG__": esc(lang),
        "__EYEBROW__": inline(data.get("eyebrow", "")),
        "__H1__": inline(data.get("h1", title)),
        "__INTRO__": inline(data.get("intro", "")),
        "__PLAN__": plan_html,
        "__TIPS__": tips_html,
        "__SEARCH_PLACEHOLDER__": esc(data.get("search_placeholder", "Search questions")),
        "__LEVEL_CHIPS__": chips,
        "__QUIZ_BUTTON__": quiz_btn,
        "__TALLY__": tally,
        "__MAIN__": "\n\n".join(main_parts),
        "__STORAGE_KEY__": "learning-sheet:" + slug(data.get("storage_key") or title),
        "__ACCENT__": accent[0],
        "__ACCENT_SOFT__": accent[1],
        "__ACCENT_DARK__": accent[2],
        "__ACCENT_SOFT_DARK__": accent[3],
    }
    for k, v in replacements.items():
        page = page.replace(k, v)

    for w in warnings:
        print("warning: " + w)
    if errors:
        for e in errors:
            print("ERROR: " + e)
        print("Not written: fix the errors above.")
        return 1

    if not total:
        print("ERROR: the sheet has no questions; add some under sections[].questions")
        print("Not written: fix the errors above.")
        return 1
    out = args.out or os.path.splitext(args.content)[0] + ".html"
    try:
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(page)
    except OSError as e:
        print("ERROR: cannot write %s: %s" % (out, e.strerror or e))
        return 1
    by_level = {}
    for sec in sections:
        for q in sec.get("questions") or []:
            by_level[q.get("level", 2)] = by_level.get(q.get("level", 2), 0) + 1
    print("Wrote %s (%d KB)" % (out, os.path.getsize(out) // 1024))
    extras = [name for name, present in (("primer", primer), ("practice", practice), ("scoring", True)) if present]
    print("%d questions in %d question sections (plus %s)" % (total, len(sections), ", ".join(extras)))
    if total:
        print("by level: %s" % ", ".join(
            "%s %d (%d%%)" % (levels[k - 1], by_level[k], round(100.0 * by_level[k] / total)) for k in sorted(by_level)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
