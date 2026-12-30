# Running the service

> How we moved the database to a new server, and how being on call works.

Two things kept us busy this year: the move of the database, and the nights.

## Who uses the database

Before you move a database, list everything that talks to it, and find that list in the connection log, not in people's heads. The team named six programs. The log of one month showed eleven: a report that ran on the first of the month, a door-lock system that read the staff table, a spreadsheet in accounting, an old test server nobody had switched off, and a script on a laptop.

A month is the minimum, because monthly jobs are the ones everybody forgets. We kept the log for five weeks and still missed a yearly stock count, which failed in January and was fixed within an hour, since by then we knew where to look.

For each program write down four facts: who owns it, whether it only reads or also writes, how it learns the address of the database, and what happens if it stands still for ten minutes. The third fact decides most of the work. Seven of our eleven programs had the address in a settings file. Four had it in the code, and those four took longer than the seven together. The fourth fact decides the order: programs that can wait go first, and the shop goes last.

## The first copy

Fill the new database from a backup, not from the live one. A full read of the live server slowed the shop from a fifth of a second to two seconds per page, and we stopped it after four minutes. The nightly backup had the same rows and disturbed nobody.

Restoring the backup took seven hours for 400 gigabytes. Building the indexes afterwards took another five. In the first try we had the indexes in place before the load, and the same load ran for over thirty hours before we cancelled it. So: tables first, rows second, indexes third, and the checks between tables last.

Write down the exact moment the backup was taken. Everything that changed after this moment has to be sent over separately, and if the moment is wrong by a minute, a minute of orders is missing and nobody sees it. We took the position from the log of the old server, not the time from the clock, because two servers never agree about the time.

Do the whole load at least twice. The first run tells you what breaks, and the second tells you how long it takes. We planned the final day with the numbers of the third run.

## Following the changes

After the first copy, let the new database follow the old one: every change on the old side is sent over and repeated on the new side. This is what makes a short switch possible. Without it you have to stop the shop, copy everything and start again, which for us meant twelve hours.

Watch one number: how far the new side is behind, in seconds. Ours was under two seconds on a normal day. During the nightly price import it grew to forty minutes, because the import changed two million rows one at a time. We rewrote the import to change only the prices that were different, about thirty thousand a night, and the delay stayed under a minute.

Some things are not sent over. In our case these were the counters that give out new order numbers, and changes to the tables themselves. The counters have to be set by hand at the switch, with some room above the highest number in use. For the tables we agreed on a freeze: no layout changes from the first copy to the end of the move. It lasted six weeks and was the part the developers liked least.

Leave the following switched on for at least two weeks before the switch. A month end should be in that time.

## Comparing both sides

Do not believe that both databases are equal: compare them. Counting rows is the first check and it is weak. Our counts were equal on every table while 1,200 customer names were broken, because the old server had stored them in another character set.

What found the broken names was a checksum per thousand rows. For each block both sides compute one number from all the values, and only blocks with different numbers are read row by row. The comparison of all 400 gigabytes took three hours at night and could run while the shop was open.

Compare again after each repair, and compare on a day with many writes. A block that was changed a second ago differs for a moment, so look at every difference twice, a minute apart. What differs both times is real.

We found four kinds of real differences: the character set, times that were moved by an hour in the weeks around the clock change, amounts rounded to two digits instead of four, and empty text that became "nothing". Each was a mistake in how we had set up the copy, not in the data, and each was fixed by loading that one table again. The last comparison before the switch must show zero differences. We moved the date once, by a week, because it showed nine.

## The day of the switch

Switch at the quietest hour of your own shop, not at midnight by habit. Our graph showed the fewest orders on Tuesday between five and six in the morning. People were awake, the office opened two hours later, and the supplier of the server had staff on the phone.

The order on the day: stop the writing programs, wait until the new side is zero seconds behind, run the short comparison, set the counters, turn the direction around so that the old database now follows the new one, change the address, and start the programs one at a time. The shop was closed for fourteen minutes.

Turning the direction around is the step people leave out. It means that every order written to the new database also reaches the old one, so you can still go back a day later without losing anything. Without it, the way back is open only until the first order.

Decide before the day who may say "back", and at what sign. Ours was simple: if orders do not go through ten minutes after the start, we go back, and one named person says it. Nobody discusses it at that moment. We put a sentence on the closed shop page with the time when it would open again, and got two calls instead of the usual fifty.

## The week after

The first week after the switch belongs to the move, so plan nothing else for it. We looked at three numbers every morning: the slowest pages, the number of failed orders, and how far the old database was behind the new one.

On the second day one page took nine seconds. The old database had chosen a good way to read two tables together, and the new one chose another. An index on two columns fixed it. On the fourth day the disk grew by thirty gigabytes in one night, because the cleaning of old row versions was set for a much smaller database. Neither had shown up in a rehearsal, because a rehearsal has no real visitors.

Write to everyone who owns a program on the list and ask whether it works, by name. Silence is not a yes. Accounting had found that their spreadsheet no longer opened and had waited three days for somebody to notice.

Keep a page with everything that was strange in this week, even when it went away by itself. Two of our entries came back a month later, and the page saved us from searching twice. After seven days without a failed order caused by the move we told the company that it was finished.

## One address for all

Give all programs one address for the database before you move it, and make it a name, not a number. Four of our programs had the number of the server in the code, and each needed a new release only to point somewhere else. We made those releases a month before the switch, while the name still led to the old server. Nothing changed for anybody, and on the day itself there was one place to edit instead of eleven.

A name has a trap: programs and machines remember where it led. Ours was remembered for a day. We lowered this to one minute a week before the switch and put it back afterwards. Two old programs ignored the minute and kept the first answer until they were restarted, so "restart" is a step on the list for each program, even where it should not be necessary.

Give the new side its own passwords. We created one account for each program, with only the rights that it needs, instead of the one account that all of them had shared for years. This showed at once which program was slow or wrong, because each connection had a name. It also meant that a forgotten program could not get to the new side by accident, and failed loudly instead.

Test each address with a real login from the machine where the program runs. Twice the door between two networks was closed, and from our own desks everything had looked fine.

## Telling people

Tell people about the move three times: when it is planned, a week before, and on the morning itself. The first message says why and what they will notice. The second gives the time, how long it lasts, and what to do if they have to work in that hour. The third is one line.

Write what changes for the reader, not what you do. "The shop is closed on Tuesday from 5:30 to 5:50, orders by phone are written on paper" helped the office. The earlier version, with the names of both databases in the first sentence, was read by nobody, and three people asked afterwards why the shop was down.

Ask each department for one date when a break would hurt. This is how we heard of a sale that marketing had planned for the first Tuesday we had in mind, and we chose another one. The question took five minutes.

On the day one person writes and does nothing else: every ten minutes a line in the same channel, also when there is nothing new. While those lines came, nobody called the people who were working. When it was over, the last message said what was different now, where to report something strange, and until when somebody would look at it at once. We got fourteen reports from it in the first two days, and six of them were real.

## Who is on call

Change the person on call on Tuesday at ten, not on Monday morning. Most trouble arrives on Mondays, and a handover in the middle of it gets lost. One week per person is long enough to get to know the current problems and short enough to keep your evenings.

Six people is the smallest group that works for us. With four, everybody had a quarter of their weekends gone, and two of them asked to leave the group within half a year. People may swap days between themselves without asking anybody, as long as the calendar is right, because the phone follows the calendar.

The person on call does no planned work in that week. We tried half and half, and the planned half was never finished, so the plan was wrong every time. Now the week is counted as zero, and if it stays quiet, the person repairs small things from the list of annoyances. That list has become shorter since.

New people join after three months, first for two weeks next to somebody who knows the work. They answer the phone, and the other person only listens.

## What may wake you

Wake a person only for something that hurts users now and that this person can change. We had 140 alarms, and in a normal week 60 of them rang. Three of the 60 needed somebody. The others taught people to press "seen" and turn over, and one night a real one was pressed away with them.

We went through the list with two questions: what do users notice, and what would you do at three in the morning? An alarm without an answer to both became a line in the morning report. "Disk is 80% full" went to the report. "Orders fail" stayed. After the cleaning 19 alarms were left, and people are woken about twice a month.

Each alarm has a link to a page with the first three things to look at. The page is written by the person who got the alarm last, on the next day, while it is fresh. If an alarm has rung three times and nobody did anything about it, it is deleted without a discussion.

Look at the list every quarter. It grows by itself, because after each failure somebody wants an alarm for exactly this failure.

## The handover

A handover is one page of text and ten minutes of talk. The page has three parts: what is still open, what was loud, and what is new. The person who leaves writes it on Tuesday morning, before the talk, and not from memory but from the list of the alarms of the week.

"Open" is the important part. For each entry it says what has been tried already, so that nobody starts from the beginning. In the time without a page, two people in a row restarted the same mail server each night for two weeks, and neither knew of the other.

The talk is there for questions. If the page is good, it takes five minutes. We do it with cameras on and with the calendar open, and at the end the new person says aloud: "I have it." From this sentence on the phone is theirs. It sounds like a game, but before we had it there was a night when both thought it was the other one.

Old pages stay in one folder. Searching them is the quickest way to find out whether something has happened before.

## Pay and rest

Pay for being on call, also for the quiet weeks. Somebody who has to stay within reach of a computer is not free, even if the phone never rings. We pay a fixed amount for the week and add an hour of free time for each hour worked at night, to be taken within the same month.

Before that we paid only for calls. This rewarded noisy weeks, and nobody had a reason to delete useless alarms. After the change the number of alarms fell faster than in the year before.

Whoever was awake for more than an hour between eleven and six starts work at noon on the next day, and does not have to ask. The team lead checks that it really happens, because people are bad at taking it for themselves: in the first month four of five came at nine anyway.

Nobody has to be on call. We ask once a year, and a no needs no reason. So far it was enough people each time. If it ever is not, that says something about the nights, and then the nights have to change, not the people.

## After a night call

After each night call, write half a page on the next working day: what users noticed, what it was, what was done, and what would have prevented it. Half a page is the limit, because longer ones were not written.

Name no guilty person. "Somebody deleted the file" ends the thinking, while "the file could be deleted without a question" leads to a repair. In the first year we found that nine of 22 nights had the same cause: a certificate or a password had run out. A calendar with all the end dates finished that group for good.

Read the pages of the month together, thirty minutes, all six people. Choose one repair, only one, and do it in the following month. We used to choose five and did none. Twelve repairs in a year were enough to come from two nights a week to two a month.

If the same cause wakes somebody for the third time, the repair goes before all planned work. This rule was used twice so far. Both times there was a discussion, and both times it was worth it.

---
*Compiled from atoms: ops/inventory@1, ops/copy-first@1, ops/follow-changes@1, ops/compare@1, ops/switch-day@1, ops/after-switch@1, ops/one-address@1, ops/tell-people@1, ops/oncall-rotation@1, ops/oncall-alarms@1, ops/oncall-handover@1, ops/oncall-pay@1, ops/oncall-review@1*
