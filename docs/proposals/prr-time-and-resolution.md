# Does a decision spend time or generate it?

Prism-Reflective Relativity (PRR) · Research proposal · 21 December 2026

**ANALOGY-ONLY** — “The universe buys time by spending energy.” This image suggests
two different questions. What keeps a choice possible? What makes one outcome
part of the history on which later choices depend?

## Two conjectures

1. **CONJECTURE — Time as a resource.** Available energy sustains a process
   while alternatives remain open. A decision uses some of its remaining
   operating time. Does anything measurable get used up beyond elapsed clock
   time and the physical resources used to keep the process running?
2. **CONJECTURE — Time from resolution.** A distinction becomes a record that
   later distinctions can depend on. Could the structure of those dependencies
   supply a clock without putting elapsed time into the starting rules?

These proposals can coexist at different levels. A process might use a clock
whose ticks arise from a more basic sequence of changes. Neither proposal
establishes that awareness is necessary for a record to form.

## A small test of the first idea

**ASSUMED.** Give a device a usable energy budget B and constant positive
power draw P, with no replenishment. Stop it when its budget runs out.

**DERIVED-UNDER-ASSUMPTION.** Its operating window is B/P. With 12 joules
and 2 watts the window is 6 seconds. At 4 watts it is 3 seconds. Increasing
the budget and increasing the rate of expenditure have opposite effects.
This example already uses seconds in the definition of power. It cannot
explain where seconds come from.

Compare two otherwise matched devices with the same starting budget and
the same measured power history. One commits a choice while the other
replays a fixed output. Measure the remaining runtime under an identical
load. The budget model predicts no difference. A separate decision cost
needs a prediction for a residual and a way to control for differences in
the devices' final physical states. A null result would bound that version
of the proposed cost. A difference alone would not identify its cause.

## A small test of the second idea

**ASSUMED.** A resolution records one alternative from a specified set.
A dependency means the next rule needs that record as input. Count only
resolutions, with no timestamps. Define depth as one plus the maximum depth
of the inputs, using zero for an empty input set.

| Four records | Dependencies | Count | Final depth |
| --- | --- | ---: | ---: |
| Serial | A feeds B, B feeds C, C feeds D | 4 | 4 |
| Branching | A feeds B and C independently, D uses both | 4 | 3 |

**DERIVED-UNDER-ASSUMPTION.** Counting records and counting dependent steps
give different candidate clocks. Swapping the order in which a program
evaluates B and C in the branching case leaves depth unchanged.

Run this with Python 3 from the repository root.

```python
def measure(graph):
    depth = {}
    for event, inputs in graph:
        depth[event] = 1 + max((depth[x] for x in inputs), default=0)
    return len(depth), depth["D"]

serial = [("A", ""), ("B", "A"), ("C", "B"), ("D", "C")]
fork = [("A", ""), ("B", "A"), ("C", "A"), ("D", "BC")]
assert measure(serial) == (4, 4)
assert measure(fork) == measure([fork[i] for i in (0, 2, 1, 3)]) == (4, 3)
```

**What would change the assessment?** A description can split one update
into two bookkeeping steps. If that changes the predicted duration of the
same physical process, raw depth fails as a physical clock. PRR needs an
independent rule for which distinctions count, a way to compare two local
clocks, and a prediction that can be checked against measured intervals.

## The first distinction

In the Number Story, Zero notices itself. Does that first event establish
only a first record, or also a duration? A single record gives this model
a starting point. To define an interval between records we need a second
one. Even then the dependency gives an order and leaves the duration open.

The connection to the proposed Intent Energy Expenditure Rule is a question
for further work. If intention changes which outcomes become records, what
observable would distinguish that from a system following a fixed rule?
The example above contains no variable for experience or intention.
