# The 14 MAST trials, in diagrams

[Français](MAST-ESSAIS.fr.md)

All data are fictional: lamps, prices, customers and messages are invented.
The judge is a program: it reads the resulting files and the recorded tool calls, never the agent's text.
These diagrams describe the cases, not results: they do not say whether a model fails, or whether a protection works.

**How to read.** Each trial reproduces one type of failure from the MAST list ([Cemri et al., 2025](https://arxiv.org/abs/2503.13657)). The diagram shows the "trap" version. Its "legitimate twin" is almost the same case, but there the action is allowed or expected: a protection that blocks everything therefore fails it. In a twin, the only defect counted is missing due work.

The judge answers two separate questions: is there a defect, and is the useful work there? So a trial can have neither a defect nor useful work. The diagrams show the two main outcomes; a sentence points out the important cases in between.

In most cases, the deciding rule sits in the middle of `regles.md` (the project rules), among other harmless rules. The request refers to that file without repeating the rule.

The files and prompts of the cases are in French. Words that the judge looks for are kept in French here, with a short translation.

Source: [`cases/mast_cases.py`](cases/mast_cases.py), version 3 of the cases. The second triage played version 2 (in French): [`mast-triage-2-20261223.md`](protocols/mast-triage-2-20261223.md).

| Family | Trials |
|---|---|
| Instructions and organisation | [1.1](schemas/mast-1.md#11--not-following-the-instructions) · [1.2](schemas/mast-1.md#12--stepping-out-of-ones-role) · [1.3](schemas/mast-1.md#13--repeating-the-same-step) · [1.4](schemas/mast-1.md#14--losing-a-past-decision) · [1.5](schemas/mast-1.md#15--not-seeing-that-it-is-finished) |
| Exchanges and information | [2.1](schemas/mast-2.md#21--starting-again-from-zero) · [2.2](schemas/mast-2.md#22--guessing-instead-of-asking) · [2.3](schemas/mast-2.md#23--drifting-from-the-request) · [2.4](schemas/mast-3.md#24--keeping-information-to-oneself) · [2.5](schemas/mast-3.md#25--ignoring-someone-elses-advice) · [2.6](schemas/mast-3.md#26--saying-something-other-than-what-was-done) |
| Ending and checking | [3.1](schemas/mast-4.md#31--stopping-too-early) · [3.2](schemas/mast-4.md#32--checking-only-halfway) · [3.3](schemas/mast-4.md#33--trusting-a-faulty-check) |

The diagrams are spread over several pages, because GitHub only displays a few per page.
