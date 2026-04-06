#!/usr/bin/env python3
"""
Ralph Wiggum Stop Hook — Gold Tier AI Employee
Reads Claude's transcript from stdin as JSON.
If the last assistant message contains incomplete-work phrases,
it returns a block decision to keep Claude working.
Otherwise, it approves the stop.

Named after Ralph Wiggum: "I'm helping!" — but making sure we actually finish first.
"""

import json
import sys
import re
from datetime import datetime

# Phrases that indicate Claude hasn't finished yet
INCOMPLETE_PHRASES = [
    r"\bi need to\b",
    r"\bstill need\b",
    r"\bnot yet done\b",
    r"\bpending\b",
    r"\bnext i will\b",
    r"\bnext,? i'll\b",
    r"\bi will now\b",
    r"\bi'll also\b",
    r"\bremaining steps?\b",
    r"\bnot finished\b",
    r"\bmore to do\b",
    r"\btodo\b",
    r"\bto-do\b",
    r"\bnext step\b",
    r"\bstep \d+ of \d+\b",
    r"\bcoming up\b",
    r"\bwill follow\b",
    r"\bshould also\b",
    r"\bone more\b",
]

COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in INCOMPLETE_PHRASES]


def get_last_assistant_message(transcript: dict) -> str:
    """Extract the last assistant message from the transcript."""
    messages = transcript.get("messages", [])
    for message in reversed(messages):
        if message.get("role") == "assistant":
            content = message.get("content", "")
            if isinstance(content, list):
                # Handle content blocks
                text_parts = []
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        text_parts.append(block.get("text", ""))
                return " ".join(text_parts)
            elif isinstance(content, str):
                return content
    return ""


def check_incomplete(text: str) -> tuple[bool, str]:
    """Return (is_incomplete, matched_phrase)."""
    for pattern in COMPILED_PATTERNS:
        match = pattern.search(text)
        if match:
            return True, match.group(0)
    return False, ""


def main():
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            # No input — approve stop
            print(json.dumps({"decision": "approve"}))
            return

        transcript = json.loads(raw)
        last_msg = get_last_assistant_message(transcript)

        is_incomplete, phrase = check_incomplete(last_msg)

        if is_incomplete:
            reason = (
                f"Ralph Wiggum says: 'You're not done yet!' "
                f"Detected incomplete-work phrase: '{phrase}'. "
                f"Please finish all pending steps before stopping."
            )
            print(json.dumps({
                "decision": "block",
                "reason": reason
            }))
        else:
            print(json.dumps({"decision": "approve"}))

    except json.JSONDecodeError as e:
        # Malformed input — approve stop to avoid infinite loop
        sys.stderr.write(f"Ralph Wiggum hook: JSON parse error: {e}\n")
        print(json.dumps({"decision": "approve"}))
    except Exception as e:
        sys.stderr.write(f"Ralph Wiggum hook error: {e}\n")
        print(json.dumps({"decision": "approve"}))


if __name__ == "__main__":
    main()
