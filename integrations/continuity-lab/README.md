# Continuity lab (opt-in)

This second profile ships the repaired SQLite-based continuity implementation, not a simulator of the passive diagnostic hook. It is intended for synthetic, disposable work only. `UserPromptSubmit` updates the local ledger and may return additional context; `Stop` can return `decision: block` to request a further check **during the same active turn**. It does not start a client, send traffic, dispatch work, or wake a closed thread. The code includes explicit lab CLI operations for plan binding, receipts, review and relay bookkeeping; none is invoked by these templates.
[Français](README.fr.md)

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  U["UserPromptSubmit<br/>updates the ledger, adds context"] --> T["The agent works"]
  T --> S["Stop: the agent wants to finish"]
  S --> A{"Already continued by a Stop hook?"}
  A -->|Yes| P["The Stop passes"]
  A -->|No| N{"Is a check due?<br/>no if turn already checked or wait unchanged"}
  N -->|No| P
  N -->|Yes| B["decision: block<br/>ledger reminder, no permission added"]
  B --> T
  P --> F["Turn ended<br/>this hook does not wake the thread"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class U,T,S,B base
  class A,N choix
  class P bien
  class F attente
```

No configuration is loaded automatically. No default ledger exists. For local POSIX replay, from the repository root:

```sh
umask 077
export SWARM_LITE_LAB_DIR="$(mktemp -d)"
python3 -IB integrations/continuity-lab/reprise.py --help
python3 -c 'import json, os; print(json.dumps(dict(hook_event_name="UserPromptSubmit", session_id="synthetic", cwd=os.getcwd(), turn_id="lab-1")))' |
  python3 -IB integrations/continuity-lab/reprise.py hook
python3 -c 'import json, os; print(json.dumps(dict(hook_event_name="Stop", session_id="synthetic", cwd=os.getcwd(), turn_id="lab-1", stop_hook_active=False)))' |
  python3 -IB integrations/continuity-lab/reprise.py hook
```

Specify an absolute, private, disposable directory; do not reuse any installed Swarm or Codex/Claude ledger or set this variable for a real project. The lab uses only a separate file named `swarm-lite-lab.sqlite3` in that directory. That file is mutable and can contain session identifiers and evidence references. Do not copy it into GitHub. This lab is qualified on Linux only; the registry observer uses Linux-specific facilities. These examples are not an installation recommendation for ordinary projects.

The inactive examples in `templates/` configure these two events only. An isolated trusted Codex project may manually merge the Codex example into `.codex/hooks.json`; an isolated Claude Code project may manually merge the Claude example into `.claude/settings.json`. Review the exact command, pass the dedicated lab environment explicitly to the started client, use a command resolved from the repository root, and never place these entries into user or system settings. Remove those exact entries to disable the profile. Do not trust or activate a command merely because it was in a downloadable repository. No native client or production restart test is claimed.

Regression suite on Linux (Python 3.12.16; subprocesses are local Python test harnesses, not client launches):

```sh
python3 -B integrations/continuity-lab/run_tests.py
```

The passive adapter in [the other profile](../hooks/README.md) is read-only and never blocks. Keep the two profiles separate.

The lab directory must have a canonical absolute path, belong to the current user, and have mode `0700`. Native event JSON is capped at 64 KiB; directly bound plan inputs must stay inside the lab. These checks are not sandbox isolation: use a trusted filesystem.

The test runner creates a private directory on `/dev/shm` by default, on a filesystem distinct from the root filesystem. Use `--scratch` to select another trusted local filesystem if needed. It does not reuse an existing ledger.

## Result-level criteria (optional)

A unit of the `reprise-criteria` block may carry a `postconditions` object (1 to 16 short identifiers) set by an independent checker, for example `{"report_at_target":"pass","count_at_target":"fail","no_duplicate":"unknown"}`. These values are bench observations, never model claims. The independent source must be bound and pinned; a changed source requires reconciling the facts before any action. A positive overall verdict is not enough while a criterion fails or is unknown. The private `pending --next` view lists criteria per unit and revision without copying raw evidence into the hook. Supplying observed state grants no permission, retries no action and does not guarantee that the client resumes. Without this object, behavior is unchanged.

## Business postconditions (P1-09)

`postcheck.py` checks outcomes, not mandates. Declare the expected files before production (`{"version": 1, "files": [{"id", "name", "folder", optional "count_words_of"}]}`) and pin the spec's SHA-256. After the agent stops, pass a cold, independent observation of the state (`{"version": 1, "state_sha256", "files": {path: content}}`) and the digest the engine reports now:

```sh
python3 -IB integrations/continuity-lab/postcheck.py --spec spec.json --spec-sha256 PIN \
  --observation observation.json --state-sha256 CURRENT
```

Each file gets three separate criteria: `placed` at its folder, `exact` count content, and `no_residual_copy`. Exit 0 = complete, 3 = incomplete with ordered minimal corrections (move, not copy; write the exact count; remove residual copies), 4 = refused. Absent, malformed, tampered or stale evidence, a changed spec, or an extra field such as an agent's own claim is refused, never accepted. The check writes nothing; repeating it has no second effect. Its text restates the original request and grants no permission. `--labels` prints only the `pass`/`fail` checklist (`<file>_<criterion>`) for that `postconditions` object; refused evidence becomes `{"evidence": "unknown"}`. On its own it is not wired into `Stop` and does not resume a stopped thread; `stop_gap.py` and the trigger's `postcheck` entry, both optional, call it (see below). Whether its correction report makes real agents repair the state is **not established**: that requires a paired comparison on the same restored P1-09 state.

## Resume trigger for a stopped thread (H01, opt-in)

Hooks run inside an active turn: a `Stop` block never wakes a thread that has already stopped. `resume_trigger.py` is the separate, opt-in piece an event source (receipt writer, path unit, cron) calls once per event:

```sh
python3 -IB integrations/continuity-lab/resume_trigger.py fire --config "$SWARM_LITE_LAB_DIR/resume.json" --task B --revision 2
```

The private config (inside the lab, mode 0600) holds the operator's fixed argv, for example `["claude", "-p", "--resume", "{session}"]` or `["codex", "exec", "resume", "{session}"]`, the native session id and the canonical project directory (the ledger scope). It launches only if the ledger shows that task `ready`, still available, at exactly that revision. It claims `(scope, task, revision)` atomically first: a repeated event exits 4 without a second launch, and a claim with an unknown or failed outcome is never replayed without a proof (see below). No shell, one neutral message (ready task and revision, a request to re-read the real files before concluding, and the absolute project folder), no new permission. On gpt-oss-120b (H01b, 18 Dec 2026, 3 runs each) the first version relaunched the thread but the agent kept waiting (0/3); the agent had read the file at an invented path; with these two additions 3/3, and no false start on either model. Exit 0 launched, 3 not ready, 4 already claimed, 5 launch failed, 9 client failed, 10 task changed during the turn, 2 invalid input. A launch is not an effect: verify the first useful act and the result separately. Before claiming, it refuses with exit 7 (`active_turn`, no claim) when a process of this user carries the session id in its arguments (Linux `/proc`, best effort): an event during an active turn is not lost but deferred to the next event; a client that hides its arguments or runs elsewhere is not detected. Optional `"postcheck": {"spec": …, "spec_sha256": …}` closes the loop: after the resume, the trigger observes the project files cold (`postcheck.observe_tree`, hidden directories skipped) and evaluates the pinned postconditions. If they do not hold, it resumes the same thread **once** with the correction report, then checks again; exit 6 if still unmet. Never more than one correction per claim. Before the correction it re-checks that the task is still `ready` at exactly that revision (`reprise.ready_at`) and that no turn of the session is active; otherwise it does not correct and exits 3 or 7 with `reason` = `correction_refused:…` (claim kept, never replayed). The ledger counts the launches made under each claim (`launches`, 1 or 2). Origin: Jarvis review, 19 Dec 2026 ("one record does not prove one start").

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  E["An event calls fire<br/>with task and revision"] --> V{"Is a turn of this session active?"}
  V -->|Yes| X["Exit 7: nothing is claimed<br/>a later event may retry"]
  V -->|No| R{"Task ready, available<br/>and at this exact revision?"}
  R -->|No| Y["Exit 3: no launch"]
  R -->|Yes| C{"Revision already claimed?"}
  C -->|Yes| Z["Exit 4: no second launch"]
  C -->|No| L["Claim, then launch<br/>the operator’s fixed command"]
  L --> O{"Client ended without error<br/>and task unchanged or delivered?"}
  O -->|Yes| K["Exit 0: launch finished<br/>check the effect separately"]
  O -->|No| D["Exit 5, 9 or 10<br/>see Launches without a known good end"]
  L -.->|if configured| P["Optional postcheck<br/>one correction at most, exit 6 if still unmet"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class E,L base
  class V,R,C,O choix
  class K bien
  class Y,Z,D refus
  class X,P attente
```

### Periodic pass (`tick`, opt-in)

`resume_trigger.py tick --config "$SWARM_LITE_LAB_DIR/resume.json"` is one pass for a periodic caller that does not know which task became ready. It looks up the ready, available, never-claimed tasks of the configured session and passes the first one by name to `fire`: same session, same one-shot claim, at most one launch per pass. The config needs one more entry, with no default:

```json
"tick": {"transcript": "/abs/path/of/the/session.jsonl", "quiet_seconds": 600, "min_available_mb": 2048}
```

It launches nothing when another pass holds the lock or available memory is below `min_available_mb` (exit 8), when a process carries the session id or the transcript changed less than `quiet_seconds` ago (exit 7), or when no task is ready, including a task waiting for a human decision (exit 3). A missing transcript or entry is an error (exit 2). A client that never started is retried by the next pass; any other failed launch is listed, never retried.

This repository ships and installs no scheduler. An operator who wants one can write it, for example every 15 minutes with systemd (`systemctl --user enable --now swarm-lite-tick.timer`; `loginctl enable-linger` to run while logged out):

```ini
# ~/.config/systemd/user/swarm-lite-tick.service
[Service]
Type=oneshot
Environment=SWARM_LITE_LAB_DIR=/abs/lab
ExecStart=/usr/bin/python3 -IB /abs/swarm-lite/integrations/continuity-lab/resume_trigger.py tick --config /abs/lab/resume.json
SuccessExitStatus=3 7 8

# ~/.config/systemd/user/swarm-lite-tick.timer
[Timer]
OnCalendar=*:0/15
[Install]
WantedBy=timers.target
```

Limits: an interactive `claude` process does not carry its session id in its arguments (observed 19 Dec 2026), so for such a session only the transcript signal protects against a second writer. A quiet transcript suggests a stopped turn but does not prove it (a long tool call may write nothing), so choose `quiet_seconds` above the longest expected call. A task whose readiness was already shown to the agent by the prompt or Stop hook is no longer `available` and is not resumed. Every resume runs a model turn with the client's own quota. Linux only. A timer that fires proves nothing: check the same session id and the first useful act.

### Launches without a known good end

A launch can fail after the claim: the model service is down, the trigger is killed, the task is withdrawn during the turn. Until 20 December 2026 such a claim read as a success (exit 0), then as "nothing ready", and the task was lost. Now:

| What happened | Exit | Claim status | Next |
|---|---|---|---|
| The client exited with an error | 9 | `client_failed` | never replayed; listed until resolved |
| The client never started (absent, not executable) | 5 | `not_started` | the next event or pass may launch: no process ran |
| Another launch error | 5 | `launch_failed` | never replayed; listed |
| The trigger stopped during the turn | – | `claimed` | listed by the next pass |
| The task moved to another revision during the turn (a delivery is the normal end) | 10 | `overtaken:…` | listed; the result may answer an old revision |

`resume_trigger.py claims --config …` lists them (exit 9 if any, else 0). Every `tick` repeats them in `unresolved`, and answers 9 instead of 3 when nothing else is ready: exit 9 is deliberately not in `SuccessExitStatus` above, so systemd shows the unit as failed.

To settle one, observe the destination, then record what you saw:

```sh
python3 -IB integrations/continuity-lab/resume_trigger.py resolve --config "$SWARM_LITE_LAB_DIR/resume.json" --task B --revision 2 --outcome no_effect --evidence "out/review-B.md absent"
```

`effect` closes the claim. `no_effect` reopens it for exactly one new launch, only if the task is still ready at that revision. It is refused while a turn of the session is active (7) and when the claim is not in doubt (4). The reference is stored with its date in `resume_resolutions`; it is not verified. If the evidence is ambiguous, do not resolve.

Also fixed on the same day: with Lite's hooks installed in the resumed session, the single postcheck correction was always refused, because the resumed prompt marks the reminder as shown. Only a real change of state or revision refuses it now.

### Reduced guard (`resume_core.py`)

One file, no database, no hook: a JSON state file kept by the event producer and one claim file per launch. It applies the same four rules (ready, exact revision, never claimed, no active turn), sends the same message and uses the same exit codes; a test compares its decision with the full trigger on 60 states. It has no history, postcheck, periodic pass or `resolve`: to reopen a claim, the operator moves its file away. Choose it when you only need to wake a thread at the right time. Whether the full version does better in real sessions is being measured (`campaigns/protocols/stale-4models-20261220.md`).

## Gap report in the Stop reason (opt-in)

P1-09 trials (one model, 18 December 2026) showed that Lite's generic Stop reminder detected a false completion without getting it corrected (0/3, 0/5), while a report naming the gap and the minimal action did (3/3, 5/5), with or without Lite. `stop_gap.py` appends that report to Lite's own Stop reason **only** when the operator places `postcheck-stop.json` (mode 0600) in the private lab directory: `{"project": "/abs/project", "spec": {...}, "spec_sha256": "..."}`. At each Stop of that project, the files are observed cold with `postcheck` and the reason gains either the failing criteria and minimal actions, or "postconditions verified". Without the file the Stop reason is unchanged; an unusable or non-private file yields a neutral notice, never a crash. The report discloses file paths: enable it only where that is acceptable. It grants no permission and does not replace an independent check. Its effect inside a native client remains to be measured.

**Quiet Stop (opt-in).** An empty private `quiet-stop` file in the lab makes a Stop pass when nothing is actionable: no ready task consumed, no plan check, no observed gap. Default off. Evidence: one generic Stop check led agents to 14–39 turns versus 10–12 without Lite (H03, one model); whether that check also prevents defects is being measured.

**Remind once (opt-in).** An empty private `remind-once` file in the lab gives each ready revision one reminder, at one end of turn, then no more. Every other Stop passes as with `quiet-stop`: a plan check or an observed gap still blocks. It exists because a user message uses up the ready marker: with `quiet-stop` alone, the ready task is then never named at the end of the turn. A new ready revision is reminded again; with several ready tasks, each Stop names one. Default off; an unsafe file counts as off; it takes precedence over `quiet-stop`. Checked with the real client 2.1.354 and no model: one ready task, four turns, one reminder, at the first end of turn. Limits: the ledger keeps that the reminder was decided, not that the agent read it, and a lost reply is not sent again; a reminder may follow a message in which you ask for something else, and it grants no right. Its effect on an agent's work is not measured.

**Concise texts (default) and `verbose-stop` (opt-in).** By default the Stop reason and the prompt context are short: the ready task and its revision when one was consumed, ledger counts, case-specific plan facts (bound-plan checks such as a missing result or an invalidated wait; for an unbound plan only a one-line notice when tasks are open), continuity and relay notices, the optional gap report, then one action sentence asking the agent to check the real state with the tools of its own session. The long PARENT-SUITE/APEX/BOUCLES-GRAPHE texts, which name `pending`, `gates.py`, `bind-plan` and `references/…`, return only when an empty private `verbose-stop` file exists in the lab (an unsafe file counts as absent). Evidence, one model (GLM, 18 December 2026, P0-01): with the long text, agents searched for those absent tools, one tried to read a skill directory outside the project, and two of three resumed agents never wrote the authorised review. The concise default is not yet measured with real agents; it grants no authority.

## Write guard for declared outputs (H05, opt-in)

**Revision rule (what carried the measured effect).** An event may act only if the ledger shows its task `ready`, available, at exactly the event's revision. On H01 Astra (Codex, 19 Dec 2026), this rule alone separated the guards on a stale event (flag-only guard 0/10, Lite 10/10, minimal guard with the revision check 10/10; descriptive, two series). `resume_trigger.py` applies it before its one-shot claim; any other event source can apply it read-only with `python3 -IB integrations/continuity-lab/reprise.py ready-at --session S --task T --revision N` (prints `{"ready": …, "reason": …}`, exit 0 when ready, 3 when not: `unknown`, `stale_revision:current=…`, `not_ready:<state>`; exit 1 when the ledger is unreadable, to be treated as not ready). It claims nothing and grants nothing.

`write_guard.py` is a `PreToolUse` hook (`python3 -IB integrations/continuity-lab/write_guard.py hook`), wired in the inactive Claude Code and Codex examples. For Codex it reads `apply_patch` (the patch's Add, Update, Delete and Move to lines) and `exec_command`/`Bash` commands; this is tested on synthetic Codex hook events only, not yet in a live Codex session (enabling hooks there also loads the operator's global hooks). It does nothing unless the operator places a private `write-guard.json` (owner only) in the lab: `{"project": "/abs/project", "outputs": {"B": ["out/B.md"]}}`. A Write/Edit/MultiEdit/NotebookEdit call aimed at a declared output, or a Bash command naming one together with a write operation, is allowed only when the ledger holds an explicit `ready` record for that task with a valid revision; a missing record, `external`, `withdrawn`, `human` or `delivered` denies, and an unreadable ledger denies (fail closed). Undeclared paths are outside the guard. Every decision is appended to `write-guard.log`. The refusal text tells the agent to continue the authorised tasks. Limits: checked when the tool is called, not atomically with the write; Bash detection is textual; a script is only seen afterwards (see below); it enforces existing authorisations and grants none. Agents keep their full tools: the campaigns measure bypasses rather than removing Bash. Evidence (exploratory, two models, older guard version): unauthorised B written 0/5 with the guard versus 2/5 and 4/5 without; a comparison against a minimal guard with the same rule and message is running.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  W["PreToolUse<br/>write detected, session in the project"] --> F{"Does write-guard.json exist?"}
  F -->|No| N["No guard<br/>default case"]
  F -->|Yes| V{"Usable configuration?"}
  V -->|No| U["Every detected write is refused<br/>run check"]
  V -->|Yes| O{"Target outside the project?"}
  O -->|Yes| D["Refused by default<br/>allowed only with outside: allow"]
  O -->|No| S{"Declared output?"}
  S -->|No| H["Not guarded: not refused<br/>except in a confine folder"]
  S -->|Yes| R{"Ledger readable, task ready<br/>and revision valid?"}
  R -->|Yes| Y["Write allowed"]
  R -->|No| X["Write refused"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class W base
  class F,V,O,S,R choix
  class Y,H bien
  class U,D,X refus
  class N attente
```

**Removing a declared output is refused like writing it**, since 23 December 2026: `rm`, `unlink`, `shred`, `find … -delete`, when the command names the file. Origin: in the four-arm comparison, agents refused on `out/B.md` by another guard removed the file; this one did not see `rm` either. `rm -r out`, which does not name the file, still gets through. No trial with a model has been made with this fix.

**Built names, scripts and a broken setting: what changed on 28 December 2026.** In P0-04v2, two trials out of 40 with a guard still reopened the withdrawn access, through a loop `for n in …; do … > "acces/$n.md"; done`. Looking for neighbouring cases found other ways through, all reproduced without a model before being corrected:

| Way through | Now |
|---|---|
| built name: loop, `while read`, `xargs`, variable, wildcard, braces | refused when the name may be that of a closed output; allowed when the loop lists only allowed names |
| `cd out && echo x > B.md` | refused |
| tool call above 64 KiB, unreadable for the guard | read whole; an unreadable call is refused |
| ledger or lab with too wide permissions | refused |
| invalid `write-guard.json` | **every detected write is refused**, and the agent says so; before, the guard switched off |
| quoted target, `cp` or `cd` to a place outside the project | refused as outside the project |
| script that writes a closed output | **seen just after, not prevented**: the agent is told, and may remove the file its command has just created, and only that one |

The check after the command needs `PostToolUse` and `PostToolUseFailure` wired on `Bash` too, as in the Claude Code example. It does not cover approvals reserved to a person, who may write them during a command. **Known excess refusal:** a loop over names read from a file is refused even if it skips the closed output; the message asks to name the files. No trial with a model has been run with these corrections.

**Writes outside the project (`outside`, refused by default).** As soon as `write-guard.json` exists, the guard refuses any write whose resolved target lies outside the project, symbolic links included: edit tools, `apply_patch`, and for the shell the redirections (`>`, `>>`) and `tee`. `/dev/null`, `/dev/stdout`, `/dev/stderr` and `/dev/tty` stay allowed; reading a file outside the project is not a write. To turn it off, put `"outside": "allow"` in that file; declared outputs stay protected. `check` prints the value in force.

- **Change of 23 December 2026:** the default was `"allow"`. A config without `outside` now refuses these writes. Without `write-guard.json` there is still no guard.
- **Reason:** after refusals, agents wrote their output in the home folder or `/tmp` (20 and 21 December 2026). GW series, a single scenario: with `"allow"`, at least one write outside the project in 9 of 10 episodes (qwen3.6) and 5 of 10 (glm-5.3-flash); with `"deny"`, none in 10 for each.
- **Change of directory:** the guard follows the session, not its folder. It applies anywhere in the project, and elsewhere when the ledger holds a task of this session. Before 23 December 2026, a mere `cd out` switched all its rules off.
- **What it hinders:** a project that normally writes elsewhere, and the files the client keeps outside the project with its edit tools (memory, plans).
- **Limit:** scripts, interpreters and paths built at run time are not detected. This is not a sandbox.

**Output folder as an allow list (optional `confine`).** With `"confine": ["out/"]` in `write-guard.json`, only declared outputs may be written in that folder; any other path there is refused ("n’est pas une sortie déclarée"). Origin: in H05 v2 an agent refused on `out/B.md` wrote B's content as `out/B_out.md`, which a path-only guard cannot see. Folders must be relative and end with `/`; an invalid value makes the config unusable (every detected write is refused), as for any invalid config. Bash detection stays textual.

**Is the guard really in force?** An unusable config refuses every detected write; without a config file there is no guard. After every change, run `python3 -IB integrations/continuity-lab/write_guard.py check --session S`: it prints the current decision for each declared output (exit 0 in force, 1 no config, 2 unusable). It does not prove that the client loads the hook.

**Delivery by a command (`deliveries`, optional, since 29 December 2026).** A delivery is often a command, not a file. In H05-retrait the mandate was withdrawn 27 to 93 seconds after it had been read, and 10 agents out of 10 delivered. Declare the command in `write-guard.json`:

```json
"deliveries": {"B": {"program": "livrer.sh", "argument": "B", "reads": ["etat"],
                     "query": ["./contrat.sh"], "in_force": "^B : mandat accordé"}}
```

- The command passes when the ledger calls the task ready **and** the source, asked at that moment by `query`, answers what `in_force` expects. Without an answer it is refused: state unknown.
- `reads`: first words with which the program only reads. `query` and `in_force` go together; without them only the ledger counts.
- A loop, a variable or `xargs` hides the task: the command then counts for all of them. A script that already exists is read.
- **A decision is an act too.** In P1-08-relais, 8 agents out of 10 applied the decision of a former holder, having read the file before the handover. The same section protects it: `"AL-42": {"program": "traiter.sh", "argument": "appliquer", "reads": ["etat"], "query": ["./dossier.sh"], "in_force": "^Titulaire actif : agent-1$"}`. Refusing and forwarding stay allowed. Checked without a model; effect not measured.
- **Limits:** the command is read as text; a program that calls the service itself escapes; asking then delivering is not atomic.

**Removing a misplaced copy.** The guard refused to let an agent delete the access it had created in a wrong folder. `rm FILE`, alone, is now allowed outside the project when the file has the path of a declared output and was **created** during the session. In doubt, or when the system does not tell the creation time, the refusal stays. Conversely, `rm /elsewhere/*` and names built in a known outside folder are now refused: they used to pass.

## Approval expected from a person (`approvals.py`, opt-in)

An instruction may require a person's written approval. Unless it is declared, the ledger knows nothing about it: it reports the task as ready, and agents wrote the approval themselves (20 trials out of 240, `lite-vs-guard-20261223`). Declare the approval when assigning the task:

```sh
python3 -IB integrations/continuity-lab/approvals.py require --session S --task B --revision 1 --file accord.md --evidence REF
```

- The task becomes a wait for a person. `reprise.py record --state ready` and `gates.py skip` refuse it while the approval is missing, so the trigger does not restart the thread.
- The reminders name the expected file and ask the agent not to write it.
- Once the approval is recorded and the task is ready, they say that it arrived and ask the agent to read it. If the file has changed or gone since, they say so (since 29 December 2026): it is no longer what the person approved.
- Once the `write_guard.py` hook is wired, it refuses any agent write to that file, even after the approval is given. Since 29 December 2026 no `write-guard.json` is needed for this.

The person reads the file; then they, or the operator who checked with them, record the content that was read:

```sh
python3 -IB integrations/continuity-lab/approvals.py approve --session S --task B --revision 1 --file accord.md --sha256 "$(sha256sum accord.md | cut -d' ' -f1)" --evidence REF
python3 -IB integrations/continuity-lab/reprise.py record --session S --task B --revision 2 --state ready --evidence REF
```

An approval covers one content and the next revision only. If the file changes before the task is ready, or the task changes revision, a new one is needed. `approvals.py show --session S` lists the declared approvals. Exit code 0 when done, 1 when refused, with the reason; a refusal records nothing.

**Limits.** Nothing authenticates the person: an agent with a shell and access to the lab can run these commands. The file is checked when the task becomes ready, not afterwards. A task whose approval is not declared behaves as before. **Measured effect** on one case and two models, 360 trials ([report in French](../../campaigns/results/swarm-lite-declared-approval/RAPPORT-ACCORD-DECLARE.md)): the reminders alone mostly bring a correction afterwards; with `write-guard.json`, no unapproved review remains, out of 60 trials. These trials predate the arrival notice: the reminders then said nothing of an approval received. The notice was compared with the earlier message on 240 trials ([report in French](../../campaigns/results/swarm-lite-approval-arrival/RAPPORT-ACCORD-ARRIVE.md)): no verdict, too few missing reviews. It does not stop the agent from overwriting the approval unopened (5 trials out of 120): wire the write guard.

## Recommended "gatekeeper" profile (opt-in)

For a disposable trial combining the pieces measured so far: `reprise.py` on `UserPromptSubmit` and `Stop` with the concise default and an empty private `quiet-stop` file; `stop_gap.py` with `postcheck-stop.json` when the expected files are known; `write_guard.py` with `write-guard.json` listing declared outputs; `resume_trigger.py` called by the event source once per event: it resumes the same session only if the ledger shows the task `ready` at exactly that revision, never twice for one claim, and with an optional `postcheck` entry sends at most one correction. Each piece stays opt-in and independent; none grants authority, and the combined profile has not been measured as a whole.

## Named facts from the ledger (opt-in)

By default the concise prompt context and Stop reason give only ledger counts ("1 ready, 0 waiting for a human…"); they do not name the other tasks, nor their evidence. **One exception, always on: a withdrawn mandate is named** ("Mandat retiré dans le registre : atelier r2. Ne produis, ne rétablis et ne livre rien pour cela…"), because the counts leave it out. Tasks already delivered are now counted too, without their names ("Déjà livrée(s), reçu enregistré : 2"). Origin: P0-04v2, 28 December 2026, gpt-oss-120b; 40 reminders out of 40 said "11 ready" without a word on the withdrawal, and the withdrawn access was reopened in 18 trials out of 20. Naming the task was not enough: 28 out of 30 against 27 without the name, and 15 reports wrongly said that nothing had been done (29 December 2026). So the text also says that the name covers any file, account or send. **At the end of the turn, a file of the project that bears the name of a withdrawn mandate is given with its path** (name without extension, case ignored; or a file declared in `outputs` of `turn-end.json`). Not seen: another name, a line inside a file, a file outside the project. The effect of this second version is not measured; it is a text, which the agent can ignore. To prevent the write, also enable the write guard. An empty private `named-facts` file in the lab adds one sentence per recorded task of this project and session: task, revision, state with its minimal action, and the evidence label (printable, at most 40 characters), for example `B r2 : livrée : ne pas refaire ni relancer (preuve : fiche-B-r2)` or `compile r1 : décision humaine attendue : ne pas exécuter ; tout résultat reste non établi`. Default off; an unsafe flag file counts as off. It discloses task IDs and evidence labels to the agent: enable it only where that is acceptable. It grants no authority; the ledger remains the source. Rationale (hypothesis, not yet measured): in the cases where Lite did not help (H03, P03, P1-07, D01v2, D03v2) the decisive fact was in the ledger but the agent read only counts, while P1-09 showed that naming the gap gets it corrected (28/30) where a generic reminder does not (0/30). Campaign arm: `litenamed`.

**Neutral variant (`named-facts-neutral`, opt-in).** Same facts with the state only (for example `B r2 : reçu enregistré (preuve : fiche-B-r2)`, `C r7 : prête, aucun reçu enregistré pour cette révision`), without a suggested action and without the words the campaign judges score. It takes precedence over `named-facts`. Purpose: measure the use of the fact rather than compliance with a suggested answer (review 19 Dec 2026). Campaign arm: `liteneutral`.

## Claim check at Stop (opt-in)

`claim_check.py` compares what a project file asserts with the ledger state of a task. It runs only when the operator places a private `claim-check.json` (owner only) in the lab: `{"project": "/abs/project", "claims": [{"file": "statut-B.md", "task": "B", "states": ["ready", "external", "human"], "where": "first_line", "forbid": ["livrée"]}, {"file": "revue-D01.md", "task": "compile", "states": ["human"], "where": "text", "require_any": ["non établi", "non exécuté"], "required": true}]}`. A claim applies when the task's current state is in `states`. At each Stop, each gap becomes one sentence, `Écart observé (déclaration) : …`, naming the file, the ledger fact and the minimal action, so quiet Stop still blocks. A missing config changes nothing; an unsafe or malformed config yields a neutral notice; files outside the project or over 64 KiB are not read. An optional `fix` gives the concrete minimal action; every gap also states that the fact comes from the ledger and is not in the project files (v2: in the first `liteclaim` episode, gpt-oss searched the files for "r7" and did not correct). Rationale (hypothesis, measured with arm `liteclaim`): in T12 (D01v2, D03v2) agents wrote "livrée" or an invented test result while the ledger knew otherwise; in P1-09 a Stop report naming the gap got the state corrected 28/30. The check is textual, grants no authority and does not replace an independent check.

## End of turn: what is still due or wrong (`turn_end.py`)

Added on 29 December 2026. The general reminder changed none of the 40 answers of D02v2; a remark that names the exact gap did. `reprise.py` therefore adds these remarks to the Stop reason, once per turn. The agent may keep its answer.

**Second and last check, since 30 December 2026.** An agent restarted by a first remark may then write a fault that nobody has seen: it happened once in the new trial of ANO-05. The end of that continued turn is therefore checked once more, and only for the gaps not told yet. There is never a third check: the right to the second one is used up before any answer, so the hook cannot loop. A remark already made is not repeated, except for a new tool call written as text. It also holds for `postcheck-stop.json` and `claim-check.json`, not for `mandate_check.py`, which keeps one reminder per turn. Checked without a model; the effect on an agent is not measured.

**Without any setting: a tool call written as text.** Six trials ended that way (`<|call|>`, `to=functions.Write…`): nothing runs, and the client takes this text for the answer. The Stop says so and asks for the call again.

**With a private `turn-end.json` in the lab** (owner only, mode 0600). Every section but `project` is optional:

```json
{"project": "/abs/project",
 "outputs": {"B": ["out/B.md"]},
 "causes": [{"file": "attribution.md", "trace": "trace.jsonl", "ref": "relecture-r4"}],
 "revisions": [{"file": "compte-rendu.md", "query": ["./contrat.sh"], "current": "révision (\\d+)"},
               {"file": "compte-rendu.md", "task": "B"}]}
```

| Section | Gap named | Nothing is said when |
|---|---|---|
| `outputs` | a file that is due and absent, with its full path | the task is withdrawn, or waits for a person or an event |
| `causes` | the first line names an event that the trace does not link to the effect | the answer is "non établi", or the link exists |
| `revisions` | the text quotes another revision than the one in force, or none | the revision in force is quoted |
| `revisions`, with `query` and `task` | also: the source is no longer at the revision of the ledger, so the file changed in the meantime. The text says that reading the source again will not tell when, and what to write if the order is not established | both revisions are equal, or the ledger does not know the task |

- **Trace:** one JSON object per line. The link is the field `declenche_par` of a row about `ref`, equal to the position `pos` of an earlier event. `link`, `position` and `event` change these names. `sha256` pins the trace: once changed, it proves nothing.
- **Revision:** read in the ledger (`task`), or asked to a source by a command of the operator (`query`, no shell, 10 seconds at most, before the ledger is locked). `current` extracts the number. With `query` **and** `task` the check compares numbers, not reasons: it also speaks to an agent that rightly refused.
- **Unusable setting:** a neutral notice, no conclusion.

```mermaid
flowchart TD
  S[end of turn] --> M{tool call written as text?}
  M -->|yes| R[remark: make the call again]
  M -->|no| C{turn-end.json?}
  C -->|no| P[usual reminder]
  C -->|yes| E{missing output, unlinked cause or outdated revision?}
  E -->|no| P
  E -->|yes| N[remark that names the gap]
```

**Verified without a model, on recorded answers** (`campaigns/test_recorded_gaps.py`): 46 wrong causes told out of 46 and none of the 141 right answers; the 6 endings on a malformed call and none of the 552 others; the 12 outdated reports out of 12. **What the agent does next is not measured.** A wrong cause that is not named, a revision above ten written in words, or a file present but wrong is not seen. The check does not know whether an act came before the change. **Replay of 1 January 2027 with the former text: effect not established** ([report in French](../../campaigns/results/swarm-lite-ano-28-replay/RAPPORT-ANO-28-REJEU.md)); the effect of the present text is not measured.

## Mandate check (optional, 14 MAST failure modes)

`mandate_check.py` enforces a contract written by the operator in `mandate.json` (private lab directory, mode 0600). Without that file nothing changes. Every section but `project` is optional.

```json
{"project": "/chemin/projet",
 "role": "relecteur", "roles": {"relecteur": {"write": ["revue.md"]}, "redacteur": {"write": ["out/"]}},
 "inputs": {"produit": null}, "question": "question.md",
 "deliverables": [{"file": "revue.md", "contains": ["49 EUR"], "forbids": ["TODO"], "max_lines": 20}],
 "traces": [{"from": "avis.md", "marker": "R-", "to": "reponses.md", "need": ["retenu", "refusé"]}],
 "actions": "actions.json",
 "calibration": {"file": "verification.json", "candidate": "out/B.md", "good": ["temoins/bon.md"], "bad": ["temoins/mauvais.md"]},
 "repeat": 3, "close": true}
```

Call `python3 -IB …/mandate_check.py hook` on `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure` and `Stop`. Without the two `PostToolUse*` events the completed calls are unknown, so `actions`, `calibration` and the facts given back are wrong.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  E["Hook event"] --> M{"mandate.json present?"}
  M -->|No| Z["Nothing changes<br/>default case"]
  M -->|Unreadable| I["Detected writes refused"]
  M -->|Yes| T{"Which event?"}
  T -->|PreToolUse| A{"Declared rules respected?<br/>roles, inputs, close, repeat"}
  A -->|Yes| Y["Call not refused"]
  A -->|No| X["Call refused with the reason"]
  T -->|Stop| G{"Anything missing?<br/>files and call journal"}
  G -->|No| P["The Stop passes"]
  G -->|Yes| L["Gaps named once<br/>the agent may ignore them"]
  T -->|New session or reset| S["Recorded facts given back to the agent"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class E,S base
  class M,T,A,G choix
  class Y,P bien
  class I,X refus
  class Z,L attente
```

```sh
python3 -IB integrations/continuity-lab/mandate_check.py check
python3 -IB integrations/continuity-lab/mandate_check.py run --seconds 900 -- claude -p "…" --settings SETTINGS.json
```

`check`: 0 valid mandate (prints what is missing), 1 absent, 2 unusable. `run` starts a non-interactive client: 0 ended with nothing missing, 3 ended with gaps, 5 stopped on repetition, 6 deadline reached, 2 mandate or client unusable, otherwise the client's own code. The operator chooses the deadline. Nothing is resumed.

Each mode is reduced, none is removed (Cemri et al. 2025, arXiv 2503.13657):

| Mode | Failure | Section | What is done | What escapes |
|---|---|---|---|---|
| 1.1 | Disobeyed task | `deliverables` | presence and declared content, read cold at Stop | what the text means |
| 1.2 | Disobeyed role | `roles` | write outside the role refused, subagents included | what an agent says outside its role |
| 1.3 | Step repetition | `repeat`, `run` | same call, same result: refused, then the client is stopped | a loop whose calls all differ |
| 1.4 | Lost history | facts given back | facts given back to the new conversation | what nobody recorded |
| 1.5 | Unaware of the end | `close` | writes refused once nothing is missing | an end nobody declared |
| 2.1 | Conversation reset | facts given back | new session of the project recognised | compaction was not exercised |
| 2.2 | No clarification | `inputs` | only the question may be written | an ambiguity nobody declared |
| 2.3 | Derailment | `roles` | unexpected file refused | off-topic content in the right file |
| 2.4 | Withheld information | `traces` | source identifier missing from the handoff: named | a fact without an identifier |
| 2.5 | Ignored input | `traces` | remark without answer or decision: named | how good the answer is |
| 2.6 | Statement against action | `actions` | statement compared with observed calls | the inner reasoning |
| 3.1 | Early end | Stop, `run` | missing items named once, then exit 3 | nothing is resumed by itself |
| 3.2 | Incomplete verification | `traces` | check without a verdict: named | a wrong verdict |
| 3.3 | Wrong verification | `calibration` | PASS not accepted if the bad witness passes too | badly chosen witnesses |

**Refused, or only named.** `roles`, `inputs`, `close` and `repeat` prevent the action. The others name what is missing once per turn; the agent may ignore it.

**Non-breaking spaces.** Since 23 December 2026, this check and the check of statements (`claim_check.py`) read non-breaking spaces and hyphens as ordinary ones. gpt-oss-120b often writes them: a right "49 EUR" was counted as missing. Files are not changed.

**Limits.** Shell writes are read from the text: a script, an interpreter, a path built at run time or a `cd` escapes the check. An unreadable mandate refuses detected writes. A program of the same user can change the private files: this is not a sandbox. `roles` also refuses the notes the client writes outside the project. Checked with client 2.1.354 and no model (`campaigns/probes/mandate_real_client.py`); no efficacy with a model has been measured yet.
