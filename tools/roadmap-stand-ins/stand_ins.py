"""Stand-in for the Singularity tools that a roadmap needs, so that no eval touches real data.

An MCP server on stdin and stdout. Keeps the projects and tasks in singularity-state.json of the project
folder and logs every call to singularity-calls.jsonl there; the graders read both.

One call without a server: uv run python stand_ins.py <project_dir> <tool_name> <args.json>
"""
import json
import os
import sys
from pathlib import Path


def find(items, item_id):
    return next((i for i in items if i["id"] == item_id), None)


def handle(state, tool, args):
    if tool in state.get("broken", []) or "*" in state.get("broken", []):  # a case can make tools fail
        return {"error": "Service unavailable (503)"}
    if tool == "project_list":
        return {"items": state["projects"]}
    if tool == "project_get":
        return find(state["projects"], args["id"]) or {"error": "Project not found"}
    if tool == "task_list":
        tasks = state["tasks"]
        if args.get("projectId"):
            if find(state["projects"], args["projectId"]) is None:
                return {"error": "Project not found"}
            tasks = [t for t in tasks if t["projectId"] == args["projectId"]]
        return {"items": sorted(tasks, key=lambda t: t["parentOrder"])}
    if tool == "task_create":
        last = max([t["parentOrder"] for t in state["tasks"]], default=0)
        task = {"id": f"T-{len(state['tasks']) + 1}", "projectId": None, "note": "", "checked": 0,
                "parentOrder": last + 1, **args}
        state["tasks"].append(task)
        return task
    if tool in ("task_get", "task_update", "task_complete"):
        task = find(state["tasks"], args["id"])
        if task is None:
            return {"error": "Task not found"}
        task.update(args if tool == "task_update" else {"checked": 1} if tool == "task_complete" else {})
        return task
    return {"error": f"Unknown tool {tool}"}


STRING, INTEGER = {"type": "string"}, {"type": "integer"}
NOTE = {"type": "string", "description": "JSON-encoded Quill Delta array"}
CHECKED = {"type": "integer", "description": "0 = EMPTY, 1 = CHECKED, 2 = CANCELLED"}
ORDER = {"type": "integer", "description": "Order in the project"}
# tool -> (description, properties, required)
TOOLS = {
    "project_list": ("List projects visible to the user.", {}, []),
    "project_get": ("Get one project by ID.", {"id": STRING}, ["id"]),
    "task_list": ("List tasks visible to the user.", {"projectId": STRING}, []),
    "task_get": ("Get one task by ID.", {"id": STRING}, ["id"]),
    "task_create": ("Create a task.", {"title": STRING, "projectId": STRING, "note": NOTE, "parentOrder": ORDER},
                    ["title"]),
    "task_update": ("Update an existing task by ID.",
                    {"id": STRING, "title": STRING, "projectId": STRING, "note": NOTE, "checked": CHECKED,
                     "parentOrder": ORDER}, ["id"]),
    "task_complete": ("Mark a task as completed.", {"id": STRING}, ["id"]),
}


def call(project_dir, tool, args):
    state_path = project_dir / "singularity-state.json"
    state = json.loads(state_path.read_text("utf-8"))
    result = handle(state, tool, args)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=1), "utf-8")
    with (project_dir / "singularity-calls.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps({"tool": tool, "args": args, "result": result}, ensure_ascii=False) + "\n")
    return result


def answer(method, params):
    if method == "initialize":
        return {"protocolVersion": params["protocolVersion"], "capabilities": {"tools": {}},
                "serverInfo": {"name": "roadmap-stand-ins", "version": "0.0.1"}}
    if method == "tools/list":
        return {"tools": [{"name": name, "description": text,
                           "inputSchema": {"type": "object", "properties": properties, "required": required}}
                          for name, (text, properties, required) in TOOLS.items()]}
    if method == "tools/call":
        try:
            result = call(Path(os.environ["CLAUDE_PROJECT_DIR"]), params["name"], params.get("arguments") or {})
        except (KeyError, ValueError, OSError) as error:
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
