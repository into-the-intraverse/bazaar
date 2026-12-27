"""Stand-in for Google Drive, Claude Docs and Singularity. Keeps state on disk, logs every call.

Usage: uv run python fake_tools.py <run_dir> <tool_name> <args.json>
"""
import base64
import json
import sys
from datetime import datetime
from pathlib import Path

WORK = "P-00000000-0000-4000-8000-000000000001"
EMPTY = {"files": [], "decisions": [["Дата", "Где", "Что решили", "Почему", "Вернуться"]],
         "projects": [{"id": WORK, "title": "work"}], "tasks": []}


def handle(state, tool, args):
    if tool == "search_files":
        files = [f for f in state["files"] if not f["trashed"]]
        return {"files": [{k: f[k] for k in ("id", "title", "mimeType")} for f in files]}
    if tool in ("download_file_content", "read_file_content", "trash_file"):
        file = next((f for f in state["files"] if f["id"] == args.get("fileId")), None)
        if file is None:
            return {"error": "File not found"}
        if tool == "trash_file":
            file["trashed"] = True
            return {}
        if tool == "read_file_content":
            return {"id": file["id"], "content": ""}
        return {"id": file["id"], "title": file["title"],
                "content": base64.b64encode(file["text"].encode()).decode()}
    if tool == "create_file":
        text = args.get("textContent")
        if text is None:
            text = base64.b64decode(args.get("base64Content", "")).decode()
        plain = args.get("disableConversionToGoogleType")
        file = {"id": f"file-{len(state['files']) + 1}", "title": args["title"], "trashed": False,
                "mimeType": args.get("contentMimeType") if plain else "application/vnd.google-apps.document",
                "parentId": args.get("parentId"), "text": text}
        state["files"].append(file)
        return {k: file[k] for k in ("id", "title", "mimeType", "parentId")}
    if tool == "docs_read":
        return {"name": "Решения", "table": state["decisions"]}
    if tool == "docs_insert_row":
        state["decisions"].insert(args["index"], args["cells"])
        return {"ok": True}
    if tool == "docs_set_cell":
        state["decisions"][args["row"]][args["column"]] = args["text"]
        return {"ok": True}
    if tool == "project_list":
        return {"items": state["projects"]}
    if tool in ("task_list", "task_list_today", "task_list_overdue", "task_list_inbox"):
        tasks = state["tasks"]
        if tool == "task_list_inbox":
            tasks = [t for t in tasks if not t.get("projectId") and not t.get("start")]
        elif tool == "task_list_today":
            tasks = [t for t in tasks if (t.get("start") or "")[:10] == state["today"]]
        elif tool == "task_list_overdue":
            tasks = [t for t in tasks if t.get("start") and t["start"][:10] < state["today"]]
        elif args.get("projectId"):
            tasks = [t for t in tasks if t.get("projectId") == args["projectId"]]
        return {"items": tasks}
    if tool == "task_create":
        start = args.get("start")
        if start and ("T" not in start or datetime.fromisoformat(start.replace("Z", "+00:00")).tzinfo is None):
            return {"error": "start must be an ISO datetime with timezone"}
        if args.get("note"):
            try:
                assert isinstance(json.loads(args["note"]), list)
            except (ValueError, AssertionError, TypeError):
                return {"error": "note must be a JSON-encoded Quill Delta array"}
        task = {"id": f"T-{len(state['tasks']) + 1}", **args}
        state["tasks"].append(task)
        return task
    return {"error": f"Unknown tool {tool}"}


sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to a code page without Cyrillic
run_dir, tool, args_path = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
state_path = run_dir / "state.json"
state = {**EMPTY, **json.loads(state_path.read_text("utf-8"))}
args = json.loads(Path(args_path).read_text("utf-8"))
result = handle(state, tool, args)
state_path.write_text(json.dumps(state, ensure_ascii=False, indent=1), "utf-8")
with (run_dir / "calls.jsonl").open("a", encoding="utf-8") as log:
    log.write(json.dumps({"tool": tool, "args": args, "result": result}, ensure_ascii=False) + "\n")
print(json.dumps(result, ensure_ascii=False))
