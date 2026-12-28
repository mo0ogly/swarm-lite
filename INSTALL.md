# Install and run Swarm-Lite

[Français](INSTALL.fr.md)

Swarm-Lite runs directly from its source directory. Use **Python 3.10 or later**. No `pip install`, administrator access, virtual environment, API key, account or third-party Python package is required. Git is optional if you download the ZIP instead. Only the download or clone needs internet access.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  P{"Python 3.10 or later?"} -->|Yes| C["Clone or extract the ZIP<br/>then open the repository root"]
  P -->|No| D["See Troubleshooting and safe use"]
  C --> V["validate<br/>expected: valid true, 3 events"]
  V --> S["summarize<br/>expected: action_observed, 0 confirmed effects"]
  S --> T["unittest<br/>expected: OK, nonzero test count"]
  T --> Q{"Results as expected?"}
  Q -->|Yes| K["CLI verified on this machine<br/>no real effect proven"]
  Q -->|No| D
  K -.-> R["Optional: synthetic RETEX campaign"]
  K -.-> H["Optional: hooks<br/>inactive after a clone or ZIP"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class C,V,S,T base
  class P,Q choix
  class K bien
  class D refus
  class R,H attente
```

## 1. Get the code

From a writable parent directory, use Git:

```text
git clone https://github.com/mo0ogly/swarm-lite.git
cd swarm-lite
git rev-parse HEAD
```

Record the printed commit if you need to repeat the verification on the same source. If you do not have Git, choose **Code → Download ZIP** on the [repository](https://github.com/mo0ogly/swarm-lite), extract it, and open a terminal in the extracted directory (typically `swarm-lite-main`). In either case, check that `swarm_lite/`, `examples/` and `tests/` are side by side before running the commands below.

## 2. Verify it from the repository root

### Windows (PowerShell)

```powershell
py -3 --version
py -3 -B -m swarm_lite validate examples/catalogue.jsonl
py -3 -B -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
py -3 -B -m unittest discover -s tests -v
```

If `py` is unavailable, substitute `python` for `py -3` on every line and check the version. Never bypass PowerShell's execution policy: these are direct commands, not a script that needs to be unblocked.

### macOS or Linux (Terminal)

```sh
python3 --version
python3 -B -m swarm_lite validate examples/catalogue.jsonl
python3 -B -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python3 -B -m unittest discover -s tests -v
```

If `python3` is unavailable, use `python` only after confirming that it is Python 3.10 or newer. The first, second and third checks are not equivalent: the version command checks Python, the CLI commands check the bundled sample, and the final command runs the regression suite. `-B` prevents Python from writing bytecode caches.

## 3. Read the output

Validation of the sample should return:

```json
{"duplicates_input": 0, "unique_events": 3, "valid": true}
```

The sample summary should report `"state": "action_observed"` and `"effect_confirmed": 0` within `counts`. An action is recorded but the trace does not show a confirmed effect. Even when present, an effect confirmation is a claim recorded in the input, not independent proof. The test suite should end with `OK` and report a nonzero test count. A clean public clone was tested under Linux/Python 3.12.16: both CLI commands and all 13 tests passed. The Windows/macOS instructions are provided for verification, not a claim that those runs passed.

## 4. Run the synthetic RETEX campaign

Run from the root of a trusted clone or extracted ZIP. The shell wrapper needs `sh` and `python3` 3.10+; it locates the Python entry point relative to the script, so an explicit path to the wrapper also works from another directory. No Python dependencies are required.

**Linux / POSIX shell:**

```sh
sh scripts/demo-retex.sh
sh scripts/demo-retex.sh --campaign admission
sh scripts/demo-retex.sh --campaign continuity --json
sh scripts/demo-retex.sh --campaign all --json
```

**macOS (Terminal):**

```sh
./scripts/demo-retex.command
./scripts/demo-retex.command --campaign continuity --json
```

If ZIP extraction did not preserve the executable bit, run `sh scripts/demo-retex.command` from Terminal.

**Windows (PowerShell):**

```powershell
& ".\scripts\demo-retex.ps1"
& ".\scripts\demo-retex.ps1" -Campaign admission
& ".\scripts\demo-retex.ps1" -Campaign continuity -Json
```

The `-Campaign` choices are `admission`, `continuity` and `all` (default). If machine policy blocks the PowerShell launcher, leave it unchanged and use `py -3 -B examples/retex_campaign.py --campaign all --json` instead.

The choices for `--campaign` are `admission`, `continuity` or `all` (default). Pick one value; `--json` selects structured output. If `python3` is unavailable but `python` is 3.10+, run `python -B examples/retex_campaign.py` from the repository root instead, with the same flags.

For `all`, expect seven cases: the status-only baseline and the actual controller agree three times and differ four times. Both arms are checked against the case expectations. The controller admits one claim and refuses six, without changing persisted state on refusals. The exercise works offline with temporary synthetic data, launches no worker, and does not benchmark or validate a research prototype. See the [campaign manual](docs/retex-campaign.en.md) or [RETEX navigator](docs/retex-lab.en.md).

## Troubleshooting and safe use

- **Python not found, or older than 3.10:** install a supported Python from [python.org](https://www.python.org/downloads/) or your operating system's package manager, reopen the terminal and check the version again.
- **No module named `swarm_lite`:** change to the extracted or cloned repository root, not its `swarm_lite/` package subdirectory. Do not solve this with a package of the same name.
- **Input unavailable or rejected:** use the bundled fixture first. Then use an explicit local, regular UTF-8 JSON Lines file with one event per line. Do not use symlinks, network shares or paths controlled by other users. See the [v1 format](docs/events-v1.en.md). Exit code 2 means invalid or unreadable input or invalid command arguments; exit code 0 does not prove a real outcome. Check `$LASTEXITCODE` in PowerShell or `$?` immediately after the command in a POSIX shell.
- **Using your own trace:** work on a stable, sanitized copy. Do not commit logs containing secrets or personal data. This CLI does not load native hooks, start any agent, change permissions, or send data anywhere. See [SECURITY.md](SECURITY.md).


## Controlled coordination and hooks

Run `python3 -B examples/controlled_run.py` and `python3 -B examples/compare_interventions.py` (on Windows substitute `py -3` for `python3`). Start here before enabling anything. These examples create a disposable ledger and use synthetic tasks only.

- [Controlled coordination guide](docs/CONTROLLED-ORCHESTRATION.en.md): create a plan, approve an exact revision, reserve eligible work and record a receipt or uncertainty.
- [Send only once after an interruption](docs/VERIFIED-SEND.en.md): opt-in command that asks the recipient before sending.
- [Passive hook profile](integrations/hooks/README.md): replay the two events without writes or blocking.
- [SQLite continuity lab](integrations/continuity-lab/README.md): the separate Python harness adapted from the Swarm case, with local state and an intra-turn Stop check. Linux bench; no native-client installation is assumed.
- [Repository instructions](AGENTS.md) and [Claude instructions](CLAUDE.md) are not hook configuration. No profile is active after a clone or ZIP download.
