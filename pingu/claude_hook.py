# Penguin Pal <-> Claude Code bridge.
# Claude Code runs this in the background after things happen (you send a
# prompt, Claude edits a file, Claude finishes, Claude needs permission...).
# It just leaves a tiny note in ~/.penguin-pal/events.jsonl for the penguin.
import sys
import os
import json
import time


def last_reply_from_transcript(path):
    """Fallback: grab Claude's last message text from the session transcript."""
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 200000))
            lines = f.read().decode("utf-8", "replace").splitlines()
        for line in reversed(lines):
            try:
                item = json.loads(line)
            except ValueError:
                continue
            msg = item.get("message") or {}
            if item.get("type") == "assistant" or msg.get("role") == "assistant":
                content = msg.get("content")
                if isinstance(content, str):
                    return content
                texts = [c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") == "text"]
                if any(texts):
                    return "\n".join(texts)
    except Exception:
        pass
    return ""


def main():
    data = {}
    try:
        if sys.stdin is not None:
            raw = sys.stdin.buffer.read().decode("utf-8", "replace")
            data = json.loads(raw) if raw.strip() else {}
    except Exception:
        data = {}

    event = data.get("hook_event_name") or (sys.argv[1] if len(sys.argv) > 1 else "")
    note = {"t": time.time(), "event": event, "session_id": data.get("session_id", "")}
    for key in ("notification_type", "tool_name", "source", "error", "error_type", "reason"):
        if data.get(key) is not None:
            note[key] = data[key] if isinstance(data[key], (str, int, float, bool)) else str(data[key])[:200]
    if data.get("message"):
        note["message"] = str(data["message"])[:300]

    tool_input = data.get("tool_input")
    if isinstance(tool_input, dict):
        path = tool_input.get("file_path") or tool_input.get("notebook_path")
        if path:
            note["file"] = os.path.basename(str(path))

    if event in ("Stop", "SubagentStop"):
        reply = data.get("last_assistant_message")
        if not reply and data.get("transcript_path"):
            reply = last_reply_from_transcript(data["transcript_path"])
        if reply:
            note["reply"] = str(reply)[-3000:]

    folder = os.path.join(os.path.expanduser("~"), ".penguin-pal")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "events.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(note) + "\n")


try:
    main()
except Exception:
    pass
sys.exit(0)
