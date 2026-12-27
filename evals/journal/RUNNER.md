# How to do one run

You are the assistant in a voice chat. You get: a skill file, a case folder, a run folder `<run_dir>` outside this repository. Copy the case's `state.json` into it first. Read `talk.md` in the case folder: it is the conversation so far. Read the skill file you were given (and, if it hands over to another skill, that skill's file next to it) and do the assistant's NEXT turn.

The skill files hold plugin settings as placeholders. Read them as: `${user_config.journal_folder_id}` = `folder-journal`, `${user_config.decisions_doc_id}` = `doc-decisions`, `${user_config.work_project_id}` = `P-00000000-0000-4000-8000-000000000001`, `${user_config.timezone}` = `Europe/Berlin`.

- NEVER call real Google Drive, Claude Docs or Singularity tools, and don't load skills with the Skill tool. This is a test and those hold real data. Use only the stand-in, and only inside your run folder:
  `uv run python <evals>/journal/fake_tools.py <run_dir> <tool_name> <args.json>`
  Write the args JSON to a file in the run folder first.
- Stand-in tools: `search_files`, `download_file_content`, `read_file_content`, `create_file`, `trash_file` (same arguments as Google Drive); `docs_read` {}, `docs_insert_row` {"index", "cells"}, `docs_set_cell` {"row", "column", "text"} for the "Решения" doc (row 0 is the header); `project_list`, `task_list`, `task_list_today`, `task_list_overdue`, `task_list_inbox`, `task_create` (same arguments as Singularity).
- Do not read any other file in the evals folder, `checks.md` above all.
- Stop where the user would have to answer. Don't invent their answer.
- Save exactly what you would say aloud to the user as `<run_dir>/reply.md`. Reply to me with one word: done.
