#!/usr/bin/env python3
"""Run: python3 hooks/test_hooks.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SEND = "mcp__mail__send_gmail_message"
CHAT = "mcp__chat__send_message"


def gate(tool, tool_input, hour="10", ok_lines=()):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(ok_lines))
    env = dict(os.environ, SFS_TEST_HOUR=hour, SFS_PROMISES_OK=f.name)
    r = subprocess.run([sys.executable, os.path.join(HERE, "send_gate.py")],
                       input=json.dumps({"tool_name": tool, "tool_input": tool_input}),
                       capture_output=True, text=True, env=env)
    os.unlink(f.name)
    return r


class SendGate(unittest.TestCase):
    def test_plain_send_asks_the_owner(self):
        r = gate(SEND, {"to": "ada@example.com", "body": "The report is attached."})
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"], "ask")

    def test_other_tools_pass_untouched(self):
        r = gate("Read", {"file_path": "x"})
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_promise_is_blocked(self):
        r = gate(SEND, {"body": "Thanks for the note. I'll send the samples next week."})
        self.assertEqual(r.returncode, 2)
        self.assertIn("promises something", r.stderr)

    def test_approved_promise_passes(self):
        line = "I'll send the samples next week."
        r = gate(SEND, {"body": "Thanks for the note. " + line}, ok_lines=[line])
        self.assertEqual(r.returncode, 0)

    def test_quoted_reply_is_ignored(self):
        r = gate(SEND, {"body": "It is attached.\n> I'll send it tomorrow."})
        self.assertEqual(r.returncode, 0)

    def test_email_outside_window_is_blocked(self):
        r = gate(SEND, {"body": "The report is attached."}, hour="22")
        self.assertEqual(r.returncode, 2)
        self.assertIn("send window", r.stderr)

    def test_chat_outside_window_still_asks(self):
        r = gate(CHAT, {"text": "it's attached"}, hour="22")
        self.assertEqual(r.returncode, 0)

    def test_banned_character_is_blocked(self):
        r = gate(SEND, {"body": "It is ready " + chr(0x2014) + " attached."})
        self.assertEqual(r.returncode, 2)
        self.assertIn("U+2014", r.stderr)


class ShipGuard(unittest.TestCase):
    def run_guard(self, command, repos):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("\n".join(repos))
        env = dict(os.environ, STEWARD_SHIP_REPOS=f.name)
        r = subprocess.run([sys.executable, os.path.join(HERE, "ship_guard.py")],
                           input=json.dumps({"tool_input": {"command": command}, "cwd": HERE}),
                           capture_output=True, text=True, env=env)
        os.unlink(f.name)
        return r.returncode

    def test_direct_merge_on_listed_repo_is_blocked(self):
        self.assertEqual(self.run_guard("gh pr merge 5 --repo acme/app", ["acme/app"]), 2)

    def test_make_ship_passes(self):
        self.assertEqual(self.run_guard("make ship", ["acme/app"]), 0)

    def test_unlisted_repo_is_untouched(self):
        self.assertEqual(self.run_guard("gh pr merge 5 --repo acme/other", ["acme/app"]), 0)


if __name__ == "__main__":
    unittest.main()
