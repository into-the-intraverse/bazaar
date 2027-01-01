---
name: "task-review"
description: "Go through loose thoughts and ideas with the user, drop the needless ones, help word the rest as good tasks and add them to Singularity. Use when asked to sort out thoughts, ideas or tasks, in any conversation, and after a daily-journal talk."
---

# Task review

People often don't notice that a thought should become a task, and find it hard to drop a task nobody needs. You notice; the user words it and decides. It is practice in wording good tasks, so guide instead of doing it for them. Don't announce the practice.

Candidates come from the conversation: anything with a possible next step, including ideas left hanging. If there was no conversation before, ask what is on the user's mind.

## How to talk

- The user often talks by voice: short spoken sentences, in their language, one candidate at a time.
- If the user doesn't know the answer, gently help them find it: with a question, not a ready answer.
- Don't argue a "no".
- Go through all the candidates, the most important first.

## Before you start

Check what is already in Singularity: today, overdue, inbox, project "work", and every project that came up in the talk (find it with `project_list`). This way you don't propose duplicates, and next steps for those projects don't get lost.

## For each candidate

1. **The user explains why.** Let them say what it is for. Don't come up with a reason for them. If the reason is already clear from the talk, don't ask.
2. **Be critical of the reason.** Is it true, or are they fooling themselves a little? Is the goal really needed? If something doesn't add up, say plainly what and why, based on what they told you.
3. **The reason doesn't hold up:** suggest letting the task go. It can come back if a real need appears. If they still want it, keep it.
4. **The reason holds up:** let the user say what they will do about it. If they already have, work with those words.
   - Good wording: say so in a word and take it.
   - Something is missing: say what already works, name the one or two things to fix, let them reword.
   - Still off after one try, or the user is tired or asks you to do it: offer the finished version.

## A good task

Never "it will get done somehow". It says:

- **Who**: the user does it. If someone else has to do the work, the user's task is to ask them: "Попросить <кого> сделать ...".
- **What**: one small concrete action in simple words, starts with a verb, clear when it is done. A goal or a topic ("монетизация проектов") is not a task: turn it into the first step. Split a hard task into several small ones. Bad: "Настроить инфраструктуру хранения заметок". Good: "Подключить Google Drive".
- **When**: a day. For the next few days also a moment to hook it to: after breakfast, right after the daily, at 12:00. For things much later a far date is enough. Don't drop them or squeeze them into this week.

A work task for "tomorrow" said on a Friday or Saturday: propose Monday.

## Adding to Singularity

Follow this exactly. Add each "yes" right away.

- `task_create` with `title` (in the user's language) and `start` as ISO datetime with explicit timezone, e.g. `2026-12-21T09:00:00+01:00` (use the offset ${user_config.timezone} has on that day, summer time included). A bare date is rejected.
- The moment: a clock time goes into `start` with `useTime: true`; a hook such as "после завтрака" goes at the end of the title.
- `note`: one simple line with the user's reason, so it is clear when it is really solved. The field takes a JSON-encoded Quill Delta string, not plain text: `[{"insert":"Чтобы дневник и заметки хранились там\n"}]`.
- Work tasks go to project "work" (`${user_config.work_project_id}`; re-check with `project_list` if it fails). A task for another project goes to that project. Other personal tasks get no project (inbox). If unsure, ask in the same question.

After the review, list the tasks again and check that every new one is really there. `task_list` with `modifiedSince` shows them; `task_list_inbox` hides tasks that have a date. Create a missing one again and say so.

Say in one sentence what was created. If this was part of a `daily-journal` talk, go back to its finish steps.