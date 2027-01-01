---
name: "task-create"
description: "Word a task for the user so that it is easy to start, and add it to Singularity. Use whenever the user asks to add or write down a task for them («добавь мне задачу», «запиши в Singularity»), and for every task agreed in task-review. Not for an agent's own work, which goes to git-bug, and not for roadmap milestones."
---

# Task create

Puts a task on the user's list in Singularity. People put off a task they have to think about before they can start, so word it as a step they can just do.

- **From `task-review`:** the user has worded the task there. Keep their words and add it.
- **The user asks you directly to add a task:** word it yourself by the rules below and add it. If their words don't show what the first step is, ask one question instead of guessing. Don't make up a day, a reason or a detail they didn't give: leave it out.

## A good task

Never "it will get done somehow". It says:

- **Who**: the user does it. If someone else has to do the work, the user's task is to ask them: "Попросить <кого> сделать ...".
- **What**: one small concrete action in simple words, clear when it is done.
  - It starts with a verb for something you can see a person do: "позвонить", "написать", "открыть", "купить". Not "придумать", "проанализировать", "изобрести", and never without a verb.
  - It names the person, the thing and the subject, so nothing has to be recalled later. Bad: "Встреча". Good: "Спросить у Оли, удобно ли ей встретиться в понедельник утром".
  - It is the very first step. A goal or a topic ("монетизация проектов") is not a task, and something may be missing before the obvious step. Bad: "Повесить картину". Good, if there is no drill: "Купить сверло".
  - From something big take only the next one or two steps, up to the point where the user has to think again. Don't write out the rest.
- **When**: a day, if it is for the next seven days. For the next few days also a moment to hook it to: after breakfast, right after the daily, at 12:00. Anything later gets no date and waits in the backlog, unless the user names an exact day. Don't drop it or squeeze it into this week. A deadline set from outside goes into the note.

A work task for "tomorrow" said on a Friday or Saturday: propose Monday.

## Adding to Singularity

Follow this exactly. Add each "yes" right away.

- `task_create` with `title` (in the user's language). With a day, also `start` as ISO datetime with explicit timezone, e.g. `2026-12-21T09:00:00+01:00` (use the offset ${user_config.timezone} has on that day, summer time included). A bare date is rejected. Without a day, leave `start` out.
- The moment: a clock time goes into `start` with `useTime: true`; a hook such as "после завтрака" goes at the end of the title.
- `note`: one simple line with the user's reason, so it is clear when it is really solved. The field takes a JSON-encoded Quill Delta string, not plain text: `[{"insert":"Чтобы дневник и заметки хранились там\n"}]`.
- Work tasks go to project "work" (`${user_config.work_project_id}`; re-check with `project_list` if it fails). A task for another project goes to that project. Other personal tasks get no project (inbox). If unsure, ask in the same question.

After the last task, list the tasks again and check that every new one is really there. `task_list` with `modifiedSince` shows them; `task_list_inbox` hides tasks that have a date. Create a missing one again and say so.

Say in one sentence what was created, and which tasks wait without a date.
