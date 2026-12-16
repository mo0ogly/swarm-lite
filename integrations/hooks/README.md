# Optional, read-only hooks / Hooks facultatifs en lecture seule

Run from the root of a disposable clone on synthetic data. Use Python 3.10+ and an explicit, stable local JSONL file. The hook input is never echoed; it does not select the trace, task, or revision. Never enable this for an existing production project. No hooks are enabled by cloning.

To see the result manually, pipe either synthetic event into the adapter with the matching event name:

```sh
printf '%s\n' '{"hook_event_name":"UserPromptSubmit"}' | python3 -B -m integrations.hooks.replay --event UserPromptSubmit --trace examples/catalogue.jsonl --task catalogue --revision 1 --replay
printf '%s\n' '{"hook_event_name":"Stop","stop_hook_active":false}' | python3 -B -m integrations.hooks.replay --event Stop --trace examples/catalogue.jsonl --task catalogue --revision 1 --replay
```

Templates are inactive examples only. For an isolated **trusted** project, review and manually merge the Codex template into `.codex/hooks.json` or the Claude Code template into `.claude/settings.json`. Replace the placeholder with a valid local path and `python3` with the interpreter command appropriate for the client shell. The command must run from the project root (or set up the working directory explicitly in the command, after reviewing shell quoting). Use a new disposable project; never overwrite existing settings. Do not copy the files to home or system settings. Approve only the intended local command via the client. Remove just these entries to revert. No native client trial has been performed.

Native mode does not request that the client block, modify prompts, or start a follow-up; it emits no JSON to the client and no diagnostic file. Use `--replay` separately to read the report. Keep inputs stable and sanitized; do not run the adapter from an untrusted checkout or on paths controlled by other users. A reported state is a claim in a supplied trace, not an independent observation of a side effect.

En français : depuis la racine d’un clone jetable, utilise les deux exemples ci-dessus pour lire un diagnostic sur une trace fictive. Pour un essai natif volontaire, ne copie pas les gabarits en bloc : relis et ajoute seulement leurs entrées à la configuration de projet du client voulu. Remplace le chemin fictif et vérifie l’interpréteur. Le mode natif ne bloque pas, ne transmet aucun diagnostic au client et ne relance rien. Retire uniquement les entrées ajoutées pour revenir en arrière. Aucun essai natif Codex ou Claude Code ne permet encore de revendiquer leur compatibilité.
