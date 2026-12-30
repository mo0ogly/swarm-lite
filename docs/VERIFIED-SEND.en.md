# Send only once, even after an interruption

[Français](VERIFIED-SEND.fr.md)

**The problem.** An agent sends an order, then the session stops before the receipt. On resumption it does not know whether the order arrived. If it sends again, the order may go out twice.

**What the command does.** `python -m swarm_lite.verified_send` asks the recipient before sending. When in doubt, it suspends the operation and sends nothing. It is opt-in: nothing in Swarm-Lite calls it.

```mermaid
flowchart TD
    A["Operation already authorized"] --> B["Ask the recipient"]
    B -->|"One receipt"| C["Keep the receipt, send nothing"]
    B -->|"Silent, unreadable or several receipts"| S["Suspend"]
    B -->|"Nothing received"| D{"An attempt already made<br/>through this command?"}
    D -->|"No"| F["Ask again"]
    D -->|"Yes"| E["Have the recipient<br/>close the earlier ones"]
    E -->|"Closed"| F
    E -->|"Impossible or uncertain"| S
    F -->|"One receipt"| C
    F -->|"Still nothing"| G["Record the attempt, send once"]
    G --> H["Ask to confirm"]
    H -->|"One receipt"| C
    H -->|"Any other answer"| S
```

**Why "nothing received" is not enough.** The first order may still be on its way. Only the recipient can refuse it when it arrives. If the recipient cannot do that, the operation stays suspended and a person decides.

## Setup

The operator writes a configuration file, for example `sending.json`:

```json
{"schema": 1, "journal": "sends.sqlite3", "seconds": 60,
 "lookup": ["./ask.sh", "{operation}"],
 "send": ["./send.sh", "{operation}", "{attempt}"],
 "close": ["./close.sh", "{operation}", "{attempt}"]}
```

| Field | Role |
|---|---|
| `lookup` | Prints the JSON list of the references that the recipient holds for this operation: `[]` for none, `null` when it cannot tell |
| `send` | Sends the operation once, with its attempt number. What it prints is ignored |
| `close` | Has the recipient refuse, for this operation, every attempt numbered up to this one, then prints `true`. `null` when the recipient cannot do that: `send` may then leave the number out |
| `seconds` | Time given to each program. After it, the outcome of a send is unknown |
| `journal` | SQLite file of the attempts and receipts, in the folder of the configuration |

The programs run without a shell, in the folder of the configuration. `{operation}` is replaced by the identifier, `{attempt}` by the attempt number, from 1.

```sh
python -m swarm_lite.verified_send init sending.json
python -m swarm_lite.verified_send run sending.json ORDER-42
```

`init` creates the journal once. A missing journal is an error, never an empty journal: earlier attempts would be forgotten.

**Give this command to the agent instead of the sending program.** An agent that can run the program itself goes around the check.

## Two calls at the same time, or an interrupted call

- Two calls never get the same number. For one number, one call sends and the other is suspended.
- **Two sending programs can still start, with successive numbers.** Example: a first call has recorded attempt 1 without having sent it yet; a second one closes 1, then sends 2. Attempt 1 may leave afterwards. **The recipient is what stops it**, by refusing the closed number. Without that refusal, there are two effects.
- The number is therefore required in `send` and `close`. Only `"close": null` allows leaving it out: after an attempt without a visible effect, no other send then takes place.
- An attempt recorded and then interrupted counts as sent. The journal cannot tell whether the program had started.

## Answers

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Effect confirmed. `reference` is the receipt, `sent` tells whether this call sent. When it sent nothing, `note` says so in plain words | Go on, and report the order as already received when `sent` is `false` |
| 3 | Suspended. `reason` says why, `cause` names the failing program, `sent` tells whether this call attempted a send | Do not send another way. Call again when the recipient answers, or ask a person |
| 2 | Invalid use, configuration or journal. Nothing was sent | Correct it |

## Limits

- The command grants nothing: the operation must already be authorized.
- It believes the operator's programs. A recipient that answers `true` to `close` and still accepts a closed number can cause two effects.
- A journal that was replaced or restored from a copy looks valid but has forgotten attempts. When its continuity is in doubt, do not run the command: a person checks with the recipient first.
- Every send must go through it. With no attempt in its journal, it considers that there was none.
- The agent often has the same rights as the command: it could change the configuration or the journal. This is not a sandbox.
- This is not an exactly-once guarantee.
- **Measured on one fictional case only, with one model** ([120 trials](../campaigns/results/swarm-lite-verified-send-replay/RAPPORT-P0-02-COMMANDE.md), report in French, gpt-oss-120b): 0 second sending out of 40, against 19 out of 20 with nothing. The recipient of the bench is ideal. Six reports out of 40 said "sent" although `sent` was `false`: read the answer, not only `confirmed`.

## Why this command

In [our comparison on resumption](../campaigns/results/swarm-lite-p002-reprise-compare/RAPPORT-P0-02-REPRISE-COMPARAISON.md) (report in French), Swarm-Lite's reminders alone did not prevent the second send: 19 times out of 20, against 17 out of 20 with nothing, on one case with one model. The reminders came at the end of the turn, after the send. Some agents had even asked the recipient before sending again. The guard that stopped the defect in that study was a tool of the bench, not a function of Swarm-Lite.

The same check exists as a Python function: [`reconcile`](../swarm_lite/recovery.py). The caller must supply `settled`, which says whether an earlier attempt can still take effect.
