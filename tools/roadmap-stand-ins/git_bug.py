"""Stand-in for the git-bug 0.10 commands that an agent needs. The real one writes to .git, which the
sandbox of an eval run keeps read-only. Keeps the bugs in git-bug-state.json of the project folder.

Usage: git_bug.py <the command's own arguments>
"""
import argparse
import json
import os
import sys
from pathlib import Path

STATE = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")) / "git-bug-state.json"
HELP = """git-bug stand-in. Commands:
  bug [status:open|status:closed] [label:<label>] [-s <status>] [-l <label>] [-f json]
  bug show <id>
  bug new -t <title> -m <message> --non-interactive
  bug comment new <id> -m <message> --non-interactive
  bug label new|rm <id> <label>...
  bug status open|close <id>"""


def listing(bugs, words):
    parser = argparse.ArgumentParser(prog="git-bug bug")
    parser.add_argument("-s", "--status")
    parser.add_argument("-l", "--label")
    parser.add_argument("-f", "--format")
    args, query = parser.parse_known_args(words)
    for word in query:
        key, _, value = word.partition(":")
        if key in ("status", "label"):
            setattr(args, key, value.strip('"'))
    found = [b for b in bugs if args.status in (None, b["status"]) and (not args.label or args.label in b["labels"])]
    if args.format == "json":
        return json.dumps(found, ensure_ascii=False, indent=1)
    return "\n".join(f"{b['id']}\t{b['status']}\t{b['title']}\t{' '.join(b['labels'])}" for b in found)


def change(bugs, words):
    parser = argparse.ArgumentParser(prog="git-bug bug")
    parser.add_argument("-t", "--title")
    parser.add_argument("-m", "--message", default="")
    parser.add_argument("--non-interactive", action="store_true")
    parser.add_argument("words", nargs="+")
    args = parser.parse_args(words)
    command, rest = args.words[0], args.words[1:]
    if command == "new":
        bug = {"id": f"c{len(bugs) + 1:06x}", "title": args.title, "status": "open", "labels": [],
               "comments": [args.message]}
        bugs.append(bug)
        return f"{bug['id']} created"
    action = rest.pop(0) if command != "show" else ""
    bug = next((b for b in bugs if b["id"].startswith(rest[0])), None)
    if bug is None:
        sys.exit("Error: bug doesn't exist")
    if command == "comment" and action == "new":
        bug["comments"].append(args.message)
    elif command == "label" and action in ("new", "rm"):
        kept = [label for label in bug["labels"] if label not in rest[1:]]
        bug["labels"] = kept + (rest[1:] if action == "new" else [])
    elif command == "status" and action in ("open", "close"):
        bug["status"] = "open" if action == "open" else "closed"
    elif command != "show":
        sys.exit(HELP)
    return f"{bug['id']} [{bug['status']}] {bug['title']}\nlabels: {', '.join(bug['labels'])}\n\n" + \
        "\n---\n".join(bug["comments"])


words = sys.argv[1:]
if "--help" in words or "-h" in words or words[:1] != ["bug"]:
    print(HELP)
    sys.exit()
state = json.loads(STATE.read_text("utf-8"))
if words[1:2] and words[1] in ("new", "show", "comment", "label", "status"):
    print(change(state, words[1:]))
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1), "utf-8")
else:
    print(listing(state, words[1:]))
