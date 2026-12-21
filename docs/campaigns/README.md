# Your AI agent stopped. Should you restart it?

[Five repeated campaigns and 21 case diagrams (French report, English diagram legends)](repetitions/README.fr.md).
[Français](README.fr.md) · [Methods and sources](methodology.en.md) · [Test map](../test-map.en.md) · [Original case index](../retex-lab.en.md)

A colleague is waiting for a patch review. The dashboard reads “ready”. A reviewer who never started needs a handoff. A completed review needs reconciliation, not a duplicate. A withdrawn authorization rules out another attempt. The same label can hide three different decisions.

Swarm-Lite is a lighter development kit for Swarm. The controller checks local claims and the reader summarizes a trace. Neither dispatches work, and these trials need no language model. A coordinator decides who may act next. Rules set boundaries. Skills are instructions: APEX structures the plan, reprise-mandat reviews current authority, AnchorOps diagnoses uncertainty without acting. A host hook can call a Python script on an event. The passive profile does not block. The separate Linux lab can request a check while a turn is active. These trials do not test restarting a closed client.

## Two campaigns with different evidence

- [Twelve historical cases, full report in French](historical-retex.fr.md): three consistent rounds on selected checks. Seven local controller checks, one Linux lab check, three partial proxies, one chronology model. In the **separate seven-situation comparison**, the label-only rule would have admitted four claims that the controller correctly refused. [Machine report](historical-retex.json).
- [Nine qualification families, full report in French](qualification.fr.md): 46 synthetic variants; nine passes each with shuffled inputs. The toy model agrees with its hand-written reference decisions and reasons in all passes. The intentionally weak status-only comparator gives 34 false admissions and one false refusal across the 46 variants. **This does not test the product.** [Per-variant results](gaps-verdicts.json).

## Reproduce

From the repository root, using Linux and Python 3.10+, with a separate trusted scratch filesystem such as `/dev/shm` for the first command:

```sh
python3 -B examples/campaign_retex_historical.py --repeats 3 --seed 1721 --require-linux-lab
python3 -B examples/campaign_retex_gaps.py --json
python3 -B -m unittest discover -s tests -p test_campaign_evidence.py -v
```

The existing CI discovery includes the last command's tests. They check card coverage, selectors, archived history, toy-model results and one deliberate mismatch per family. They do not execute the full historical runner. Repetitions check stability on those inputs, not how often these incidents occur or how well different models perform. Each card includes an English summary and links to the English background. This list is not exhaustive.

## Can the work resume?

- [The document is ready. Did the review start?](cases/H01.md) · H01 · Local controller
- [Eight reminders for one review](cases/H02.md) · H02 · Linux lab
- [Two people open the same task](cases/P01.md) · P01 · Local controller
- [Can code review proceed while builds are paused?](cases/D01.md) · D01 · Linux proxy
- [The window closes without warning](cases/P0-01.md) · P0-01 · Toy rule
- [Two independent tasks, one room](cases/P0-02.md) · P0-02 · Toy rule
- [The first worker returns after reassignment](cases/P1-06.md) · P1-06 · Toy rule

## Is the action still authorized?

- [Does Monday’s approval cover Tuesday’s revision?](cases/H05.md) · H05 · Local controller
- [Reviewed, therefore ready to publish?](cases/H06.md) · H06 · Local controller
- [Same pause, two different decisions](cases/P02.md) · P02 · Local controller
- [Approval is withdrawn mid-flight](cases/P0-03.md) · P0-03 · Toy rule
- [Can a backup revive a withdrawn permission?](cases/P0-04.md) · P0-04 · Toy rule
- [The same label hides another account](cases/P0-05.md) · P0-05 · Toy rule

## What actually happened?

- [The acknowledgement goes missing](cases/H03.md) · H03 · Local controller
- [No receipt: send again?](cases/H04.md) · H04 · Local controller
- [Ready paperwork, confirmed room?](cases/P03.md) · P03 · Partial local check
- [The receipt came before the final signal](cases/D02.md) · D02 · Timeline model
- [A reminder for revision 7, a receipt for revision 6](cases/D03.md) · D03 · Partial local check
- [Can the new engine read old history?](cases/P1-07.md) · P1-07 · Toy rule
- [“Done” appears three times. What changed?](cases/P1-08.md) · P1-08 · Toy rule
- [The room is booked but the trip is cancelled](cases/P1-09.md) · P1-09 · Toy rule
