"""Stand-in for Google Drive, Claude Docs and Singularity, so that no eval touches real data.

An MCP server on stdin and stdout. Keeps the state in apps-state.json of the project folder and logs
every call to apps-calls.jsonl there; the graders read both.

One call without a server: uv run python stand_ins.py <project_dir> <tool_name> <args.json>
"""
import base64
import json
import os
import sys
from datetime import datetime
from pathlib import Path

WORK = "P-00000000-0000-4000-8000-000000000001"
EMPTY = {"files": [], "decisions": [["Дата", "Где", "Что решили", "Почему", "Вернуться"]],
         "projects": [{"id": WORK, "title": "work"}], "tasks": []}


def handle(state, tool, args):
    if tool in state.get("broken", []):  # a case can make a tool fail
        return {"error": "Service unavailable (503)"}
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


STRING = {"type": "string"}
# tool -> (description, properties, required)
TOOLS = {
    "search_files": ("Google Drive: search files.", {"query": STRING}, []),
    "download_file_content": ("Google Drive: download a file as a base64 string.", {"fileId": STRING}, ["fileId"]),
    "read_file_content": ("Google Drive: read a file as text. Returns .md files empty.", {"fileId": STRING}, ["fileId"]),
    "create_file": ("Google Drive: create a file from textContent or base64Content.",
                    {"title": STRING, "parentId": STRING, "contentMimeType": STRING, "textContent": STRING,
                     "base64Content": STRING, "disableConversionToGoogleType": {"type": "boolean"}}, ["title"]),
    "trash_file": ("Google Drive: move a file to the trash.", {"fileId": STRING}, ["fileId"]),
    "docs_read": ("Claude Docs: read the table of the \"Решения\" doc. Row 0 is the header.", {}, []),
    "docs_insert_row": ("Claude Docs: insert a row into the table of the \"Решения\" doc, so that it gets this index.",
                        {"index": {"type": "integer"}, "cells": {"type": "array", "items": STRING}}, ["index", "cells"]),
    "docs_set_cell": ("Claude Docs: set one cell in the table of the \"Решения\" doc. Rows and columns count from 0.",
                      {"row": {"type": "integer"}, "column": {"type": "integer"}, "text": STRING},
                      ["row", "column", "text"]),
    "project_list": ("Singularity: list projects.", {}, []),
    "task_list": ("Singularity: list tasks.", {"projectId": STRING, "modifiedSince": STRING}, []),
    "task_list_today": ("Singularity: list the tasks of today.", {}, []),
    "task_list_overdue": ("Singularity: list overdue tasks.", {}, []),
    "task_list_inbox": ("Singularity: list tasks without a project and without a date.", {}, []),
    "task_create": ("Singularity: create a task. start is an ISO datetime with a timezone; note is a JSON-encoded "
                    "Quill Delta string.",
                    {"title": STRING, "start": STRING, "useTime": {"type": "boolean"}, "note": STRING,
                     "projectId": STRING}, ["title"]),
}


def call(project_dir, tool, args):
    state_path = project_dir / "apps-state.json"
    state = {**EMPTY, **json.loads(state_path.read_text("utf-8"))}
    result = handle(state, tool, args)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=1), "utf-8")
    with (project_dir / "apps-calls.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps({"tool": tool, "args": args, "result": result}, ensure_ascii=False) + "\n")
    return result


def answer(method, params):
    if method == "initialize":
        return {"protocolVersion": params["protocolVersion"], "capabilities": {"tools": {}},
                "serverInfo": {"name": "journal-stand-ins", "version": "0.0.1"}}
    if method == "tools/list":
        return {"tools": [{"name": name, "description": text,
                           "inputSchema": {"type": "object", "properties": properties, "required": required}}
                          for name, (text, properties, required) in TOOLS.items()]}
    if method == "tools/call":
        try:
            result = call(Path(os.environ["CLAUDE_PROJECT_DIR"]), params["name"], params.get("arguments") or {})
        except (KeyError, IndexError, ValueError, OSError) as error:
            result = {"error": repr(error)}
        return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}],
                "isError": "error" in result}
    return {}


def serve():
    for line in sys.stdin:
        message = json.loads(line)
        if "id" in message:
            result = answer(message["method"], message.get("params") or {})
            print(json.dumps({"jsonrpc": "2.0", "id": message["id"], "result": result}, ensure_ascii=False), flush=True)


for stream in (sys.stdin, sys.stdout):
    stream.reconfigure(encoding="utf-8")  # Windows defaults to a code page without Cyrillic
if len(sys.argv) > 1:
    arguments = json.loads(Path(sys.argv[3]).read_text("utf-8"))
    print(json.dumps(call(Path(sys.argv[1]), sys.argv[2], arguments), ensure_ascii=False))
else:
    serve()
