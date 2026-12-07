#!/usr/bin/env python3
"""Send gate: a Claude Code PreToolUse hook that stands between an AI assistant and other people.

Four checks, each tied to a rule in RULES.md. It reads the hook JSON on stdin and needs no packages.

  1. The owner's yes.   Every send tool returns permissionDecision "ask", so a person approves the exact
                        message, even when the assistant runs in an automatic mode. (Rule 1)
  2. No unkept promise. A message that promises a future delivery ("I'll send", "we will share", "samples to
                        follow") is blocked unless that exact sentence is listed in the approved-promises file,
                        which is written only after the owner has seen the sentence and agreed to it. (Rule 2)
  3. The send window.   Email outside the owner's hours is blocked; it is scheduled for the next morning
                        instead. (Rule 7)
  4. Own voice.         Characters the owner never types (for example the em dash) are blocked in outgoing
                        text. (Rule 4)

Exit 2 with a reason on stderr blocks the tool call and shows the reason to the assistant. The gate fails
open: if it cannot parse its input it does nothing, so the "ask" in check 1 is the part to rely on.

Environment:
  SFS_SEND_TOOLS   regex on the tool name for anything that sends (default: common MCP send, reply, forward)
  SFS_EMAIL_TOOLS  regex on the tool name for email sends, which follow the window (default: gmail, mail, reply, forward)
  SFS_WINDOW       local hours "from-until", default "8-20"
  SFS_PROMISES_OK  approved-promises file, default ~/.claude/scripture-for-systems/promises-ok.txt
  SFS_BANNED       banned characters as hex code points, comma separated, default "2014"
  SFS_TEST_HOUR    tests only: pretend it is this hour

A fuller gate with leases, a ledger of what already went out and a repeat-greeting check is in
https://github.com/VadneyK/steward-hub (hooks/outbound-gate.py). This file is the part that carries the rules.
"""
import html
import json
import os
import re
import sys
import time
from pathlib import Path

SEND_TOOL = re.compile(os.environ.get(
    "SFS_SEND_TOOLS", r"^mcp__.+__(send_message|send_gmail_message|send_email|reply|forward|post_message)$"))
EMAIL_TOOL = re.compile(os.environ.get("SFS_EMAIL_TOOLS", r"(gmail|mail|__reply$|__forward$)"), re.I)
PROMISES_OK = Path(os.environ.get(
    "SFS_PROMISES_OK", str(Path.home() / ".claude/scripture-for-systems/promises-ok.txt")))
BANNED = [chr(int(c, 16)) for c in os.environ.get("SFS_BANNED", "2014").split(",") if c.strip()]

PROMISE = re.compile(
    r"\b(?:(?:i|we)(?:'|’)?ll|(?:i|we) will|(?:i|we)(?:'|’)?m going to|(?:i|we) (?:am|are) going to|will)\s+"
    r"(?:[\w'’,-]+\s+){0,12}?(?:send|share|get (?:you|back|it|this|that)|have (?:it|this|that|the|a)|deliver|"
    r"provide|follow up|circle back|put together|draft|build|make|finish|ship|show you|write up|report back|"
    r"come back)\b"
    r"|\b(?:to follow|coming soon|more soon|stay tuned)\b", re.I)
BODY_KEYS = ("body", "htmlBody", "text", "message", "message_text", "content")


def body_of(tool_input):
    for k in BODY_KEYS:
        v = tool_input.get(k)
        if v:
            return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return ""


def promise_hits(body):
    """Sentences that promise something not delivered yet. Quoted reply lines and HTML tags are ignored."""
    text = html.unescape(re.sub(r"<[^>]+>", " ", body or ""))
    text = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">"))
    out = []
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        sent = " ".join(sent.split())
        if sent and PROMISE.search(sent):
            out.append(sent)
    return out


def unkept_promise(body):
    hits = promise_hits(body)
    if not hits:
        return ""
    ok = set()
    if PROMISES_OK.exists():
        ok = {" ".join(line.split()).lower() for line in PROMISES_OK.read_text(errors="replace").splitlines()
              if line.strip()}
    left = [h for h in hits if h.lower() not in ok]
    if not left:
        return ""
    return ("BLOCKED by send gate (let your yes be yes): this message promises something that does not exist yet: "
            + " | ".join('"%s"' % h[:160] for h in left[:3])
            + ". Rewrite each to say what exists now (attach or link it), or hold the message. If the owner has "
            "seen the sentence and agreed to make that promise, add the exact sentence as one line to %s and retry."
            % PROMISES_OK)


def off_hours(tool):
    if not EMAIL_TOOL.search(tool):
        return ""
    start, until = (int(x) for x in os.environ.get("SFS_WINDOW", "8-20").split("-"))
    hour = int(os.environ.get("SFS_TEST_HOUR") or time.localtime().tm_hour)
    if start <= hour < until:
        return ""
    return ("BLOCKED by send gate (send window): email goes out only from %d:00 to %d:00 local time, and it is "
            "%02d:xx now. Do not send. Schedule it for the next %d:00 and tell the owner the scheduled time."
            % (start, until, hour, start))


def banned_hit(tool_input):
    payload = json.dumps(tool_input, ensure_ascii=False)
    found = sorted({"U+%04X" % ord(c) for c in BANNED if c in payload})
    if not found:
        return ""
    return ("BLOCKED by send gate (own voice): outgoing text contains %s, which the owner never types. "
            "Rewrite with a period, comma, colon or parentheses and retry." % ", ".join(found))


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input") or {}
    if not SEND_TOOL.search(tool):
        return 0
    for reason in (off_hours(tool), unkept_promise(body_of(tool_input)), banned_hit(tool_input)):
        if reason:
            print(reason, file=sys.stderr)
            return 2
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": "Standing rule: every send needs the owner's yes for this exact message.",
    }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
