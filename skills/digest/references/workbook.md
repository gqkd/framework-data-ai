## 5 · The workbook

Fixed. Sheets, sections, positions, formulas, colours and fonts are those of the reference
workbook the script is tested against, `tests/fixtures/digest/DIG-003-atlas-2026-10-09.xlsx`
in the framework's repository; `tests/selfcheck.py` lists the cells allowed to differ and why:
every item counts for the middle of its size, so where the reference prints a range the
workbook prints its middle; the estimate is one row instead of a best and a worst case, at
the pace of the last five working days, which the test computes again from the reference's
own hours; and the sheets moved where their readers asked. The reference itself was edited
once, in 4.4.0, where its readers asked for a different file: the first table of Attività
and section 5 of the summary.

1. **Riepilogo**, the sheet most readers stop at: where the release stands (agreed delivery,
   delivery expected today, delay), what is needed from others, progress by theme, how the
   hours of the project are split today. The estimate is computed in rows nobody sees, since
   the expected delivery and the Gantt depend on them: hours left at the middle of each size,
   divided by the hours a day of the last five working days, less those outside the perimeter
   and outside the product. Not what the forecast depends on, nor where the time goes, nor how
   the hours should be split to deliver on the agreed date: each went on the person's
   request. No charts either.
2. **Gantt**: the plan its readers agreed on. Columns ID, Attività, Owner, Stato, Inizio, Fine,
   Ore, then the calendar: one column per working day for the four weeks before the digest's
   and the four after it, and one column per week before them, from the week the project
   started, and after them, to the last date of the sheet. The milestones come first: the
   agreed delivery, with `release.owner`, the expected one with its delay and `gantt.owner`,
   then those declared and those of the phases, by date; the milestone of a phase that falls on
   the agreed delivery is that delivery and has no row. With `gantt.requests`, the open waits
   on the people it names follow, under «COSA SERVE DA ALTRI», each with a purple bar from the
   day it was asked to the day it is needed by, red after that up to today. Then the work:
   every item done on the days it was worked, on the Friday before when that was a Saturday or
   a Sunday; every item to do in the order of «Da fare», for the hours of its estimate, at the
   pace of the estimate, so the last one ends on the expected delivery. Statuses read «Da
   iniziare», «In corso», «Rallentata», «Bloccata», «Chiusa», each with its colour, and the
   date of reference is a red line. A blocked item says what it waits for and from whom,
   «Bloccata da ambiente preprod (team infrastruttura)»: the `what` of each wait up to its
   first comma, and its `owner`. The first and last day of an item to do are formulas, and the
   bars conditional formats on them; a column of a week holds a bar when the item touches that
   week. An item already started is placed like the others, by its place in the queue: the day
   it was first worked is in its status, «In corso dal 08/10», and not in its bar, which would
   otherwise cover the days of every item before it. With stages, which the sheet calls phases,
   the rows are grouped by phase and by increment: a phase reads its code and its name, «F2»
   and «Gli avvisi ai clienti» for a roadmap that names it «F2 · Gli avvisi ai clienti», or its
   identifier and its name; the row of an increment is the sum, the earliest start and the
   latest end of what composes it, and the milestone of a phase says by formula, on the rows of
   its phase, whether it is «In tempo», «A rischio» or «Incompleta» -- or, written out, «Completa»
   when every increment of the phase is delivered with nothing under it. A phase in `gantt.outline`
   reads «Da dettagliare» on the dates declared, with no hours and nothing under it. With
   stages the rows also fold, closed when the file opens: the milestones, the requests and the
   phases in view, a phase's increments under its «+», an increment's components under its own,
   and the row of a phase spans its items with a bar of its own; that of a group, «Prima di
   tutto» or «Fuori dalle fasi», also carries the hours of its rows. The preferences under
   `gantt` in the state make it lighter: `done: false` leaves out what is closed, and the
   increments and stages with nothing left to do, but never an increment still to break down;
   `done: recent` does the same and shows, in a group «Chiuso dal …» at the head of the work,
   folded, the items closed since the first day shown day by day; `from: window` drops the
   weeks before that day, `from: week` starts the calendar on the Monday of the digest's week.
3. **Attività**: the next week, what is left in the perimeter, what was done in it since the
   start, what is outside it. Every item, nothing cut short. The next week is every item to
   do whose days on the Gantt touch the five working days after the digest's, from Monday to
   Friday after a Friday's digest, in the order of the Gantt: started and blocked items
   included. An item in the declared plan says what the plan says of it, on each day planned;
   any other says its first and last day and its hours, «dal 15/10 al 19/10, 12 ore». Where a
   change of another product names this one, its own product's digest has classified it and
   no state file excludes it, a fifth list, «5. Di altri prodotti», follows: identifier,
   title, the product whose digest has it and its status in the register, with no hours and
   in no total; with none, the sheet holds the four lists alone.
4. **Ore lavorate**: the hours by period, as shares, outside the product by category, and day
   by day from the start, folded by month and by week, a week across two months split in two:
   the months and the weeks in view when the file opens, with their totals. Every other number
   follows from the days of the last table.
5. **Come leggerlo**: the dates every formula starts from, in yellow, and the legend, with a
   line on «Di altri prodotti» where that list is there.

Every derived cell is a formula, written with the value the script computed for it, so the
file reads the same in a preview and in a spreadsheet. The sheets are protected without a
password, except Ore lavorate and a Gantt that folds: Excel opens no group on a protected
sheet. Where a
number cannot be computed, the cell says «non stimabile»; an empty list has one row,
«Nessuna.», which no count includes.

Every number is the script's: the hours left, the pace, the delivery dates, the days of
waiting, the shares. Do not compute one in the conversation and do not round one by hand. If
a number is wrong, a declaration in the state file is, and that is what gets corrected.
