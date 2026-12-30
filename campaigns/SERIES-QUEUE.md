# Queue of trial series: pause, resume, reboot

[Français](SERIES-QUEUE.fr.md) · [Run a campaign](USAGE.md)

For long series, on Linux with systemd. Code: [`series_queue/`](series_queue/). One client runs at a time, or one per lane.

| Need | Command |
|---|---|
| See the state | `python3 -IB ~/.local/share/lite-queue/lite_queue.py status` |
| Pause | `python3 -IB ~/.local/share/lite-queue/lite_queue.py pause` |
| Check before resuming, changing nothing | `python3 -IB ~/.local/share/lite-queue/lite_queue.py check` |
| Resume | `python3 -IB ~/.local/share/lite-queue/lite_queue.py resume` |
| Let a series that stopped on an error start again, once examined | `python3 -IB ~/.local/share/lite-queue/lite_queue.py release NAME` |

## Pause

No new trial starts. The trial in progress ends and its record is written, then every series is frozen, so the next one does not start instead. Nothing is killed. Ctrl-C before the end puts everything back. The pause survives a reboot, and the command can be repeated.

```mermaid
flowchart LR
  A[pause] --> B[waiting series are frozen]
  B --> C[the trial in progress ends]
  C --> D[its series is frozen]
  D --> E{resume: checks}
  E -->|a check fails| D
  E -->|all pass| F[next trial]
```

## Resume

It is refused, changing nothing, when one of these checks fails:

| Check | Refused when |
|---|---|
| Disk of the trials | absent, another identity, or not writable |
| Free space | under `min_free_gib` in `queue.json` (default 20 GiB on that disk, 10 on the main one); the P0-02 V3 series also keeps its own threshold |
| Frozen client | another hash |
| Frozen copies of unfinished series | another commit, or a changed file |
| Records | their number changed since the pause |
| Series | one is no longer frozen, or another one runs |

**Disk unplugged during a pause.** The frozen programs still hold the old mount: letting them go on would make trials fail. `resume` ends them, between two trials, then starts the series again. Never thaw them with `systemctl`.

After a reboot or an unplugged disk, `resume` starts the service, which plays only the trials without a record. A series missing from `queue.json` is printed with its command, to be started by hand.

## Install

```sh
mkdir -p ~/.local/share/lite-queue ~/.config/systemd/user
cp campaigns/series_queue/*.py campaigns/series_queue/continue-run.sh ~/.local/share/lite-queue/
cp campaigns/series_queue/queue.example.json ~/.local/share/lite-queue/queue.json   # to be filled in
cp campaigns/series_queue/lite-queue.service ~/.config/systemd/user/
systemctl --user enable lite-queue
```

Each series runs in a service named `lite-NAME`. Its launcher gets the frozen commit, waits for the series before it, and writes `TAG END …` or `TAG STOP …` with the date in `NAME.log`.

## Two lanes

Two series with a different `lane` in `queue.json` may run side by side. Within a lane, they follow one another. A series without a lane is alone: it waits for all those before it, and those after it wait for it. After a reboot, a series that stopped on an error holds back its own lane only. The launchers must wait in the same way: the queue does not check it.

List a series before those that wait for it. Otherwise, after a cut, each waits for the other.

Running two clients at once changes a protocol that says one: write it down before the first trial ([example](protocols/two-lanes-20261230-DEVIATIONS.md)).

## Do not

- Delete the file `hold` by hand: it holds the state of the pause, and the series would stay frozen.
- Stop or freeze a service during a trial: the trial would be lost.
- For P0-02 V3, create `PAUSE-P002`: that file ends the series for good.

If the terminal is killed during `pause`, `resume` refuses: run `pause` again, then `resume`.

## What is verified

Eleven tests on real systemd services with made-up series, without a model. They need a private folder on a mounted disk; without it they are skipped, continuous integration included.

```sh
LQ_TEST_DIR=FOLDER python3 -B campaigns/test_pause_queue.py
```

**Limits.** The reboot and the unplugged disk are simulated. Freezing P0-02 V3 is verified on a made-up series. The check counts records, it does not read them again. A trial cut by a sudden stop, without a pause, starts from zero.

## Launchers and tools

- [`launchers/`](launchers/INDEX.md): the 42 scripts that queued the series, with their frozen commit, seeds and checks before the start, and the client wrappers. They are **masked copies**: paths, disk, model service and private quotes are replaced. They are for reading and adapting, they do not run as they are. The index gives the hash of each private original.
- [`publish_launchers.py`](publish_launchers.py): makes these copies again; refuses everything when something private is left or a script is no longer valid.
- [`../scripts/lab_tests.py`](../scripts/lab_tests.py): runs every lab test, five modules at a time.
- [`../scripts/private_names.py`](../scripts/private_names.py): refuses a staged commit that contains a private name.
- [`../scripts/merge_when_green.sh`](../scripts/merge_when_green.sh): merges a pull request once its checks are green.
