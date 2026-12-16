# Swarm-Lite

[Français](README.fr.md)

Swarm-Lite reads a local JSON Lines trace to answer a narrow question: **what has actually been recorded for this task and revision, and where does the record stop?** It keeps acceptance, decision, observed action and claimed confirmation of effect separate. It does not take actions, schedule work, grant permissions, connect to a network, or resume a stopped conversation.

## Run locally

Use Python 3.10 or later. No package installation, account, API key or third-party dependency is needed. From the repository root:

```sh
python -m swarm_lite validate examples/catalogue.jsonl
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python -m unittest discover -s tests -v
```

If your system names the interpreter `python3`, use that instead. The CLI accepts a controlled local regular file or standard input (`-`); run it only against stable, sanitized data.

## Read the result

In the fictitious example, a catalogue update was accepted and decided, and its action was observed. The output has `"state": "action_observed"` and `"effect_confirmed": 0` in the counts. It does **not** show that the catalogue actually changed. Even a recorded `effect_confirmed` is a claim by the source, not independent proof. A missing trace or competing branches produce `unknown`, with a reason; the CLI does not choose the most optimistic branch. Exit code 0 means structurally valid input, not a successful business outcome. Exit code 2 rejects invalid input, with no partial result.

See the [versioned v1 input contract](docs/events-v1.md) and its [English reference](docs/events-v1.en.md). The summary contract distinguishes the observed stage, unknown reason, counts, duplicates and the meaning of the evidence. No installed hooks, agent sessions, signed receipts or external system state are inspected.

## What has been tested

The local CLI and synthetic suite are intended to cover the four evidence levels, invalid input, identical and conflicting duplicates, missing parents, and independent branches without borrowing evidence. A Linux cloud run is not proof of Windows/macOS compatibility. The prepared GitHub Actions matrix is not evidence that hosted jobs, SDK integrations or real agent conversations have passed. No workflow deploys anything. See [release readiness](docs/release-readiness.md).

## Rights and support

This candidate uses new Python code and fictitious examples, not copies of Swarm scripts or hooks. The source is available under the [PolyForm Noncommercial License 1.0.0](LICENSE). The license sets out the permitted noncommercial uses. It is not an OSI-approved open-source license. See [contributing](CONTRIBUTING.md), [security reporting](SECURITY.md) and the [changelog](CHANGELOG.md).
