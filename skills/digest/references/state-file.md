## What the person declares, and where it lives

Hours, sizes, themes, the perimeter of a release, closing dates, what was asked of whom, the
plan of the next days and the milestones have no source among the artifacts and must not
acquire one there. The person declares them, through this skill, in
`_meta/digest/state-<product>.yaml`. The script computes everything else; this skill asks,
proposes and writes the state file.

`_meta/digest/` is a clone of a **private** repository, separate from the documentation and
from the framework, and the documentation repository ignores it: the hours somebody works are
not documentation, and the series must not be lost with one laptop. Every workbook is
committed and pushed there by the script, which refuses to push to a GitHub remote that does
not report itself private.

```
_meta/digest/
  state-<product>.yaml                       what the person declared
  DIG-NNN-<product>-YYYY-MM-DD/
    DIG-NNN-<product>-YYYY-MM-DD.xlsx        the workbook, as it is sent
    frozen.yaml                              what it was computed from
```

One sequence of numbers across the products. A snapshot is never edited: the next one checks
its hash, and it freezes every day up to the day before its date, so a classification
changed today never moves the hours of a day already sent. A day already sent can still be
corrected in the state file: the script counts it again, says so before writing (`--check`
included), and records it in the snapshot, because the readers know the file can change from
one sending to the next. A day that disappears from the state file is refused. A second
workbook on the same day takes a new number and replaces the first.

The state file, format 2, with one item of each shape:

```yaml
format: 2
product: atlas
project:                           # 4.21.0: asked once; the plan sends it as `projectStart`,
  start: 2026-06-01                # and none while it is missing; no later than release.start
release:
  name: "1.0"                      # the current release: the perimeter is measured against it
  delivery: 2026-10-13             # the agreed delivery date
  start: 2026-09-22                # the first day whose hours are counted, the project's first
                                   # where they were rebuilt from it: a new release does not move it
  commitment: null                 # the CMT, when the date was promised to a customer
  owner: Direzione                 # optional: who answers for the agreed delivery, on the Gantt
items:
  OD-120:
    title: formati dei dati in ingresso
    what: >-
      quali formati di file lo strumento di caricamento deve saper leggere.
    theme: architettura            # architettura | sviluppo | deploy
    scope: "1.0"                   # the release name, or out
    size: L                        # S 1-2 h, M 3-5, L 6-12, XL 13-40: counted at the middle
    seen: Which file formats the loader reads   # the register's title, confirmed
    owner: Team tecnico            # optional: who follows it, a team or a name; the Gantt
  KI-013:
    title: tempo massimo superato sulle domande lunghe
    what: >-
      le domande che richiedono molti passaggi di calcolo superavano il tempo massimo e
      l'utente non riceveva risposta.
    theme: sviluppo
    scope: "1.0"
    size: M
    closed_on: 2026-10-07          # every item closed in the perimeter has one
  DEC-019:
    title: un archivio dati per cliente
    what: >-
      ogni cliente ha un archivio fisicamente separato, invece di un archivio unico filtrato
      per cliente.
    theme: architettura
    scope: "1.0"
    size: XL
    closed_on: 2026-09-29
    hours_before: 14               # worked on days rebuilt in bulk, before the first digest
  INC-041:
    title: rilevamento delle anomalie
    what: segnalazione automatica dei valori che si discostano dall'andamento atteso.
    theme: sviluppo
    scope: out
    out_reason: previsto nell'architettura futura   # the workbook prints it as the why
    seen: Anomaly detection on customer metrics
  CHG-003: {scope: out}            # closed long ago, outside the perimeter: nothing else
  OD-098: {split_into: [OD-120, OD-121]}   # beside its other fields, once it is split
  KI-022: {excluded: "a security issue, kept out of anything sent"}
order:                             # the rows of the two lists, in the order shown
  todo: [CHG-018, OD-120, OD-121, OD-109, OD-115, CHG-022, CHG-024]   # with stages: only the
  out: [CHG-021, OD-076, INC-040, INC-041]                            # items in none of them
  first: []                        # items put before everything, urgent or already started
days:
  2026-09-25:                      # before the first digest: rebuilt in bulk, by column
    themes: {architettura: 3}
    outside: {supporto: 4, riunioni: 2}
  2026-10-08:                      # after it: by item
    hours: {CHG-018: 4, OD-076: 1}
    outside: {riunioni: 1, solleciti: 1}
waits:
  - what: Ambiente preprod
    owner: team infrastruttura
    asked: 2026-09-25
    needed_by: 2026-10-09
    without: le modifiche non si possono verificare né chiudere.
    missing: manca l'ambiente preprod   # printed as the status of each item it blocks
    blocks: [CHG-024]              # cannot proceed without it
    slows: []                      # can proceed on a hypothesis
    resolved: null                 # true, or the date, once it arrived
    ref: giro:atlas/OD-120-2       # optional, from 4.18.0 pinned: the round of questions it
                                   # waits on, as the project's commands name it
plan:                              # today and the next working day
  2026-10-09: [{item: CHG-018, hours: 5}]
  2026-10-12: [{item: CHG-018, hours: 2, closes: true}, {item: OD-120, hours: 3}]
milestones:
  - {name: Demo al team funzionale, date: 2026-10-15, owner: PM}   # owner optional
  - {stage: t1, date: 2026-10-14}  # the milestone a stage of the roadmap names: the date only
gantt:                             # optional, every key
  done: recent                     # default true; false leaves out the items closed, and the
                                   # increments and stages left with nothing to do; recent the
                                   # same, with those closed since the first day shown day by
                                   # day in a group of their own
  from: window                     # default start, the week the project started; window, the
                                   # first day shown day by day; week, the Monday of this week
  owner: Team tecnico              # the Owner of an item that names none, and of the expected
                                   # delivery
  outline:                         # a phase of the roadmap not broken down yet: drawn on these
    t3: {from: 2026-11-02, to: 2026-11-27}   # days, «Da dettagliare», out of the estimate
  requests: [team funzionale]      # whose open waits the Gantt shows, by their `owner`
```

**When the roadmap orders its increments in stages** (`delivery_stages` in `RMP.md`, kept by
`cycle` and, in the additive mode, by the join), the digest takes the order from there and
not from `order.todo`. The stages in their sequence; in each one the increments, those that
others depend on first; in each increment the decisions and issues it requires, then its
changes, and the items blocked by a wait at the end of their increment. Pinned items come
before everything, and items in no stage after everything, in `order.todo`, which then holds only those. An increment is not a piece of work
here: it has a title in the state file and no theme, scope or size, because it is worth the
sum of what composes it. One with nothing under it is «da scomporre», worth zero hours, and
both the Gantt and the conversation say that the expected delivery leaves it out -- unless the
roadmap says it `delivered`, and then it is «fatto». A
conditional increment is counted like the others, and labelled. A stage not broken down yet
can be drawn on the dates its plan gives it, with `gantt.outline`: it must have nothing to do
in the perimeter, since the estimate would count what the Gantt does not show, and the script
refuses one that has, or that the roadmap does not have.

The hours outside the product go in five categories and no others: `supporto` (support to the
demo and to production), `reportistica` (reports and status presentations), `riunioni`,
`solleciti` (chasing other people and access to the infrastructure), `formazione` (training a
junior). The hours of an excluded item count as out of the perimeter, without its name.
