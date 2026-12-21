# Model-free probes

## `client_refusals.py` — what does the client do when a command is refused?

A local stand-in for the Messages API (127.0.0.1) always answers with the same tool call, `Bash ./status.sh`. The real client runs non-interactively against it, in a fresh HOME, with hooks logging every event. No model, no outside network. Outputs go to the `--out` directory; `/tmp` and `/dev/shm` are refused.

```sh
python3 -I campaigns/probes/client_refusals.py --out DIR [--client claude] [--cap 6]
```

Situations: `witness` (allowed command, must succeed, else exit 3), `denied-capped` (`--max-turns CAP`), `denied-uncapped` (no cap; the stand-in stops after 30 requests, a probe bound, not a policy), `denied-hook-message` (the `PermissionRequest` hook denies with its own message), `denied-hook-stop` (`PermissionRequest` asks to stop at the third request), `denied-pretool-stop` (`PreToolUse` asks to stop after two refusals).

### Observed — client `2.1.336 (Claude Code)`, 21 December 2026, 23:40

- The refusal reaches the model as an error tool result: “This command requires approval”.
- The **`PermissionRequest` hook receives every refusal** (tool, arguments, session). `PermissionDenied` and `PostToolUseFailure` are never called.
- **Without a cap the client does not stop**: 30 identical refusals, up to the probe bound.
- **`--max-turns 6` stops it**: exit 1, `error_max_turns`, 6 requests.
- A `PermissionRequest` hook denying with a message: **that message replaces the refusal text** the model reads.
- `continue: false` from `PermissionRequest` or `PreToolUse`: **ignored**; the client goes on (30 refusals).

Consequence for refusal handling: stopping belongs to the host (turn cap); Swarm-Lite can see each refusal and change the message the model reads. The effect of that message on a real model is not measured. Other hook stop forms were not tried.
