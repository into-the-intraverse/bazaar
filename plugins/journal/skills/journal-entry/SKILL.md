---
name: "journal-entry"
description: "Save a day to the journal: a Markdown entry in the Google Drive folder Journal and work decisions in the Решения doc. Use at the end of a daily-journal talk, or when asked to add to a journal day."
---

# Journal entry

Saves what the user told about the day. Follow the format here exactly: other agents read these files. The freedom is in the diary text, which should sound like the user.

Write in one go, from what was said in the conversation. If something needed is missing, leave it out; never make it up.

## The file

Google Drive folder "Journal" (`${user_config.journal_folder_id}`). One Markdown file per day, never a Google Doc.

- File name: the ISO date of the day the entry is about, e.g. `2026-12-26.md`. Set `disableConversionToGoogleType: true`, or Drive makes a Google Doc.
- If the day's file already exists, add to it and keep its text: save the merged file first, then trash the old one.
- Read `.md` files with `download_file_content`; `read_file_content` returns them empty.
- Check the file after writing.

Heading 1: `<день> <месяц> <год>, <день недели>`. Under it two parts, as heading 2: **Коротко**, then **Дневник**.

### Коротко

The summary. For a quick look back, reading only this part is enough.

- Three sections as heading 3: **Личное**, then **Работа**, then **Вывод**. Skip a section that has nothing in it.
- Work goes only here: briefly, at the "what and why" level (NDA).
- In **Личное** and **Работа**, bullets with bold labels: Хорошее, Сделал, Решил, На потом, Не сделал, Мешает, Переживание, Думаю, Хочу, Рефлексия. Use only the labels the day needs.
- **Личное** starts with the good things, each with its reason if the user gave one.
- **Работа** starts with **Сделал** (the main one to three things, short), then **Решил**, then **На потом**.
- **Вывод** is about the whole day, personal and work together: what went well and badly, where the user procrastinated, what to take along or do differently.

### Дневник

The personal side of the day, as the user told it.

- Personal only, the user's own projects included. No work projects, decisions, meetings or tasks. Feelings about work may stay, without the details.
- Flowing first-person text in paragraphs, no bullets or labels. It must read like a personal diary.
- Keep the user's own words, turns of phrase, jokes, doubts and details. Don't condense or polish. Remove only filler words, repeats and speech recognition errors.
- Keep the thinking, not only where it ended up. If a thought came from the assistant, write it only if the user agreed with it.

### Both parts

- No small talk or tool chatter.
- Tasks live in Singularity. Mention plans only in words, never as a to-do list.
- Write in the user's voice. Don't add your own interpretations as their thoughts.
- If the user talked through something heavy, keep one line about it under **Переживание**, unless they agreed to more.

## Decisions

Doc: Claude Docs "Решения" (`${user_config.decisions_doc_id}`), one table: Дата, Где, Что решили, Почему, Вернуться.

- Add one row per work decision right under the header row (newest on top).
- "Где" is the project name, or "Общее" for a rule about all work. Reuse names already in the table.
- Leave "Почему" and "Вернуться" empty if the user didn't say.
- If a new decision replaces an old one, keep the old row and write "заменено <дата>" in its "Вернуться" cell.

## After

Say in one short sentence that the day is written. If something failed to save, say exactly what. If it was the day's file, show the full text of the entry in the reply, so it isn't lost. If this was part of a `daily-journal` talk, go back to its finish steps.