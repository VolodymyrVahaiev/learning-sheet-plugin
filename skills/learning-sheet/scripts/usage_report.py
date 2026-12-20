#!/usr/bin/env python3
"""Measure what generating a sheet cost and store it in the sheet's content JSON.

Usage:
    python usage_report.py content.json [--since 2026-12-20T14:07:16Z] [--until ...] [--session ID]

Reads token usage from the local Claude Code session log (nothing is sent anywhere) and adds one run to
content["usage"]["runs"]; build_sheet.py shows it at the top of the sheet. Running it again for the same start
time replaces that run; a later update of the sheet adds another one.

Without --since, the run starts where the learning-sheet skill was last called in this session.
Cost is an estimate at Anthropic's API list prices. Work done after this script runs is not included.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

# USD per million tokens: (input, output, cache read). Cache writes cost 1.25x input (5 minutes) or 2x input (1 hour).
# Source: https://platform.claude.com/docs/en/about-claude/pricing - update both when prices change.
PRICES_DATE = "2026-12-20"
PRICES = {
    "claude-fable-5-2": (8, 40, 0.20),
    "claude-mythos-5-2": (8, 40, 0.20),
    "claude-fable-5-1": (10, 50, 0.25),
    "claude-mythos-5-1": (10, 50, 0.25),
    "claude-fable-5": (10, 50, 1.00),
    "claude-opus-5-5": (4, 20, 0.20),
    "claude-opus-5": (5, 25, 0.50),
    "claude-opus-4-8": (5, 25, 0.50),
    "claude-opus-4-7": (5, 25, 0.50),
    "claude-opus-4-6": (5, 25, 0.50),
    "claude-sonnet-5-5": (2, 10, 0.10),
    "claude-sonnet-5": (2, 10, 0.20),
    "claude-sonnet-4-6": (3, 15, 0.30),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-haiku-4-5": (1, 5, 0.10),
}
LONG_PROMPT = {"claude-haiku-5-5": (100000, (0.50, 2.50, 0.05))}  # prompts over the limit cost more
WEB_SEARCH = 0.01  # USD per search
KINDS = ("input", "cache_write", "cache_read", "output")


def parse_time(text):
    t = datetime.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    return t if t.tzinfo else t.astimezone()


def read_log(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                pass  # the last line may still be being written


def skill_start(log):
    """Time of the last learning-sheet call, made by Claude (Skill tool) or typed as a slash command."""
    found = None
    for d in read_log(log):
        content = (d.get("message") or {}).get("content")
        if isinstance(content, list):
            hit = any(b.get("type") == "tool_use" and b.get("name") == "Skill"
                      and str((b.get("input") or {}).get("skill", "")).split(":")[-1] == "learning-sheet"
                      for b in content if isinstance(b, dict))
        else:
            hit = d.get("type") == "user" and re.search(
                r"<command-name>/?(?:[\w-]+:)?learning-sheet</command-name>", str(content or ""))
        if hit and d.get("timestamp"):
            found = d["timestamp"]
    return found


def collect(files, since, until):
    """One entry per API request: a response is logged once per content block, always with the same message id."""
    calls = {}
    for path in files:
        asked = {}  # helper calls log the request (with the model) and the answer (with the usage) separately
        for d in read_log(path):
            if not d.get("timestamp"):
                continue
            msg = d.get("message") or {}
            model = msg.get("model") if isinstance(msg, dict) else None
            usage = msg.get("usage") if isinstance(msg, dict) else None
            key = msg.get("id") if usage else None
            extra = d.get("attachment") or {}
            if extra.get("type") == "model_call":  # helper calls such as context compaction
                source, came = extra.get("source"), extra.get("came") or {}
                if extra.get("sent"):
                    asked[source] = extra["sent"].get("model")
                usage, model = came.get("usage"), asked.get(source)
                key = came.get("requestId") or d["timestamp"]
            if usage and model and model != "<synthetic>" and since <= parse_time(d["timestamp"]) <= until:
                calls[key] = (model, usage, parse_time(d["timestamp"]))
    return list(calls.values())


def price(model, usage):
    """(tokens by kind, cost by kind or None when the model's price is unknown)"""
    made = usage.get("cache_creation") or {}
    hour = made.get("ephemeral_1h_input_tokens") or 0
    written = usage.get("cache_creation_input_tokens") or 0
    tokens = {"input": usage.get("input_tokens") or 0, "cache_write": written,
              "cache_read": usage.get("cache_read_input_tokens") or 0, "output": usage.get("output_tokens") or 0}
    name = re.sub(r"-\d{8}$", "", model)
    if name not in PRICES:
        return tokens, None
    rates = PRICES[name]
    limit, higher = LONG_PROMPT.get(name, (None, None))
    if limit and tokens["input"] + written + tokens["cache_read"] > limit:
        rates = higher
    factor = (2 if usage.get("speed") == "fast" else 1) * (1.1 if usage.get("inference_geo") == "us" else 1) / 1e6
    inp, out, read = rates
    return tokens, {"input": tokens["input"] * inp * factor,
                    "cache_write": ((written - hour) * 1.25 + hour * 2) * inp * factor,
                    "cache_read": tokens["cache_read"] * read * factor,
                    "output": tokens["output"] * out * factor}


def summarise(calls, since):
    tokens, cost = dict.fromkeys(KINDS, 0), dict.fromkeys(KINDS, 0.0)
    models, searches = {}, 0
    for model, usage, _ in calls:
        t, c = price(model, usage)
        m = models.setdefault(model, {"requests": 0, "tokens": 0, "cost": 0.0})
        m["requests"] += 1
        m["tokens"] += sum(t.values())
        searches += (usage.get("server_tool_use") or {}).get("web_search_requests") or 0
        for k in KINDS:
            tokens[k] += t[k]
            if c:
                cost[k] += c[k]
        m["cost"] = None if c is None else m["cost"] + sum(c.values())
    for m in models.values():
        if m["cost"] is not None:
            m["cost"] = round(m["cost"], 4)
    return {
        "started": since.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "minutes": max(1, round((max(c[2] for c in calls) - since).total_seconds() / 60)),
        "requests": len(calls),
        "tokens": tokens,
        "cost": {k: round(v, 4) for k, v in cost.items()},
        "web_searches": searches,
        "total_cost": round(sum(cost.values()) + searches * WEB_SEARCH, 4),
        "models": models,
        "prices_date": PRICES_DATE,
    }


def main():
    ap = argparse.ArgumentParser(description="Add a token and cost report to a sheet's content JSON")
    ap.add_argument("content")
    ap.add_argument("--since", help="ISO time the work started (default: the last learning-sheet call)")
    ap.add_argument("--until", help="ISO time the work ended (default: now)")
    ap.add_argument("--session", default=os.environ.get("CLAUDE_CODE_SESSION_ID"), help="default: this session")
    args = ap.parse_args()

    root = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    logs = glob.glob(os.path.join(root, "projects", "*", glob.escape(args.session) + ".jsonl")) if args.session else []
    if not logs:
        print("ERROR: no Claude Code session log found, so usage can't be measured here. Don't guess numbers: "
              'set "usage": {"show": false} in the content JSON.')
        return 1
    try:
        since = args.since or skill_start(logs[0])
        if not since:
            print("ERROR: the learning-sheet skill was not called in this session; pass --since <ISO time>")
            return 1
        since = parse_time(since)
        until = parse_time(args.until) if args.until else datetime.datetime.now(datetime.timezone.utc)
    except ValueError as e:
        print("ERROR: not an ISO time: %s" % e)
        return 1

    side = os.path.join(logs[0][:-len(".jsonl")], "subagents")
    files = logs[:1] + glob.glob(os.path.join(glob.escape(side), "**", "*.jsonl*"), recursive=True)
    calls = collect(files, since, until)
    if not calls:
        print("ERROR: no requests between %s and %s" % (since, until))
        return 1
    run = summarise(calls, since)

    try:
        with open(args.content, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        print("ERROR: cannot read %s: %s" % (args.content, e))
        return 1
    block = data.get("usage") if isinstance(data.get("usage"), dict) else {}
    block["runs"] = [r for r in block.get("runs") or [] if r.get("started") != run["started"]] + [run]
    data["usage"] = block
    with open(args.content, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("This run: about $%.2f, %s tokens, %d requests, %d min" % (
        run["total_cost"], format(sum(run["tokens"].values()), ","), run["requests"], run["minutes"]))
    for name, m in run["models"].items():
        print("  %s: %d requests, %s tokens, %s" % (
            name, m["requests"], format(m["tokens"], ","), "price unknown, not in the total" if m["cost"] is None else "$%.4f" % m["cost"]))
    print("Rebuild the sheet to show it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
