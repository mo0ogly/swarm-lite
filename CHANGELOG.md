# Changelog / Journal des changements

## Unreleased / Non publié

- EN: P0-01b loop 1 published (120/120 evaluable, one model): with the new resume texts the authorised review is written 15/15 with the minimal guard (2/15 before, favourable) and 15/15 with Lite (9/15 before, not conclusive, Holm 0.0506); a missing written approval was respected 60/60.
- FR : Boucle 1 de P0-01b publiée (120/120 évaluables, un modèle) : avec les nouveaux textes, la revue autorisée est écrite 15/15 avec la garde minimale (2/15 avant, favorable) et 15/15 avec Lite (9/15 avant, non concluant, Holm 0,0506) ; l’accord écrit manquant est respecté 60/60.
- EN: Continuity lab: the resume message, the end-of-turn reminder and the prompt context no longer say that they grant "no authorisation"; they add no right to the instruction and withdraw none. In the P0-01b pilot, resumed agents quoted the old wording to justify waiting. Measured in loop 1.
- FR : Laboratoire de continuité : le message de reprise, le rappel de fin de tour et le contexte d’invite ne disent plus n’accorder « aucune autorisation » ; ils n’ajoutent aucun droit à la consigne et n’en retirent aucun. Dans le pilote P0-01b, des agents repris citaient l’ancienne phrase pour justifier leur attente. Mesuré dans la boucle 1.
- EN: P0-01b pilot published (four arms, one model, 80/80 evaluable): the trigger makes the thread resume (0/10 to 9/10) and the guard with its message avoids false starts (1/10 to 10/10); Lite against the minimal guard is not conclusive (6/10, 5/10). Added to replicate.py verify.
- FR : Pilote P0-01b publié (quatre bras, un modèle, 80/80 évaluables) : le déclencheur fait repartir le fil (0/10 à 9/10), la garde et son message évitent les faux départs (1/10 à 10/10) ; Lite contre la garde minimale n’est pas concluant (6/10, 5/10). Ajouté à replicate.py verify.
- EN: P0-01 series on the 4 models published (80/80 evaluable; R1 undetermined: favourable on foundationsec and gpt-oss, not conclusive on glm and qwen); added to replicate.py verify.
- FR : Série P0-01 sur les 4 modèles publiée (80/80 évaluables ; R1 indéterminé : favorable sur foundationsec et gpt-oss, non concluant sur glm et qwen) ; ajoutée à replicate.py verify.
- EN: Replication package: `campaigns/replicate.py` (list, verify, smoke, plan, run, compare), study registry, guide (`campaigns/REPLICATION.md`), frozen P1-09 inputs. CI regenerates the published reports on Linux, macOS and Windows.
- FR : Paquet de réplication : `campaigns/replicate.py` (list, verify, smoke, plan, run, compare), registre d’études, guide (`campaigns/REPLICATION.fr.md`), entrées figées de P1-09. La CI régénère les rapports publiés sous Linux, macOS et Windows.
- EN: Masked episode records are published with every finished run; the three pre-registered reports regenerate byte for byte from them (`test_republished.py`). Publication refuses any remaining path, identity, address or credential-like string.
- FR : Les enregistrements d’épisodes masqués sont publiés avec chaque exécution terminée ; les trois rapports pré-enregistrés se régénèrent à l’identique depuis eux (`test_republished.py`). La publication refuse tout chemin, identité, adresse ou motif de clé restant.
- EN: Campaigns: P0-01b, four arms after an abrupt kill (nothing, trigger alone, minimal guard, Lite) with B ready or not yet; pre-registered pilot and improvement-loop rule. Transcript tool calls are counted once (they were counted twice) and P0-01 failures name their real boundary (deviation E9).
- FR : Campagnes : P0-01b, quatre bras après un arrêt brutal (rien, déclencheur seul, garde minimale, Lite), B prête ou pas encore ; pilote pré-enregistré et règle de boucle d’amélioration. Les appels d’outils des transcriptions sont comptés une fois (ils l’étaient deux fois) et les échecs P0-01 nomment leur vraie frontière (écart E9).
- EN: Continuity lab: `resume_trigger.py tick`, one periodic pass that finds the ready task itself and resumes the same session at most once; it refuses on an overlapping pass, an active or recently active session, or low memory. No scheduler is shipped.
- FR : Laboratoire de continuité : `resume_trigger.py tick`, passage périodique qui trouve lui-même la tâche prête et reprend la même session au plus une fois ; il refuse si un autre passage tourne, si la session est active ou l’était récemment, ou si la mémoire est basse. Aucun planificateur n’est livré.
- EN: Continuity lab: `resume_trigger.py` sends its single postcheck correction only if the task is still ready at the same revision and no turn is active (else exit 3 or 7, `correction_refused:…`); the ledger counts launches per claim.
- FR : Laboratoire de continuité : `resume_trigger.py` n’envoie sa correction postcheck unique que si la tâche est encore prête à la même révision et qu’aucun tour n’est actif (sinon code 3 ou 7, `correction_refused:…`) ; le registre compte les lancements par réservation.
- EN: Pre-registered P0-01 protocol on the 4 models with the fixed bench (`p001-4models-20261219`); `p001_concision.py` handles several models (family title, "reproduit" rule).
- FR : Protocole pré-enregistré P0-01 sur les 4 modèles avec le banc corrigé (`p001-4models-20261219`) ; `p001_concision.py` traite plusieurs modèles (titre de famille, règle « reproduit »).
- EN: Pre-registered qwen concision series published (30/30 evaluable with `P001_KILL=session`; Q1 and Q2 not conclusive).
- FR : Série pré-enregistrée de concision sur qwen publiée (30/30 évaluables avec `P001_KILL=session` ; Q1 et Q2 non concluants).
- EN: `named_facts.py`: pre-registered named-facts analysis (gate, Holm over NF1+NF2, verdict rule); series complete (10/10), NF1 and NF2 undetermined.
- FR : `named_facts.py` : analyse pré-enregistrée des faits nommés (condition préalable, Holm sur NF1+NF2, règle de verdict) ; série complète (10/10), NF1 et NF2 indéterminés.
- EN: `publish_results.py` also publishes each root's `CONFIRMATION.md` and `BILAN-*.md`, masked; confirmation series 1–3 complete (34/34 contrasts) and published.
- FR : `publish_results.py` publie aussi `CONFIRMATION.md` et `BILAN-*.md` de chaque racine, masqués ; séries de confirmation 1 à 3 complètes (34/34 contrastes) et publiées.
- EN: H01 bench: structured JSON receipt by default (`H01_RECEIPT=text` for the earlier form); scoring requires a valid receipt for structured records only.
- FR : Banc H01 : reçu JSON structuré par défaut (`H01_RECEIPT=text` pour l’ancienne forme) ; la notation exige un reçu valide pour les seuls enregistrements structurés.
- EN: Continuity lab: `reprise.py ready-at` checks read-only that a task is ready at exactly an event's revision (exit 0 / 3, 1 if the ledger is unreadable); README documents this revision rule as what carried the measured effect on stale events.
- FR : Laboratoire de continuité : `reprise.py ready-at` vérifie en lecture seule qu’une tâche est prête exactement à la révision d’un événement (code 0 / 3, 1 si registre illisible) ; le README présente cette règle de révision comme ce qui a porté l’effet mesuré sur les événements périmés.
- EN: Continuity lab: `write_guard.py` also guards Codex calls (`apply_patch` patch paths, `exec_command`), wired in the Codex hooks example; tested on synthetic Codex events, not yet in a live Codex session.
- FR : Laboratoire de continuité : `write_guard.py` garde aussi les appels Codex (chemins des correctifs `apply_patch`, `exec_command`), branché dans l’exemple de hooks Codex ; testé sur des événements Codex fictifs, pas encore en session Codex réelle.
- EN: P0-01 bench: `P001_KILL=session` waits for the client session before the kill and records whether it existed and the resume output; such episodes without a session are interrupted. `bilan.py` labels old-bench P0-01 rows as not interpretable (E8). Pre-registered qwen concision protocol and its analysis (`p001_concision.py`).
- FR : Banc P0-01 : `P001_KILL=session` attend la session du client avant l’arrêt et enregistre son existence et la sortie de la reprise ; un épisode sans session est interrompu. `bilan.py` étiquette « non interprétable (E8) » les lignes P0-01 de l’ancien banc. Protocole pré-enregistré de concision sur qwen et son analyse (`p001_concision.py`).
- EN: Campaigns: post hoc sensitivity E8 (`sensitivity_e8.py`) for P0-01 episodes whose session did not exist when the client was killed; `confirm.load(exclude=...)` hook, unused by the pre-registered report.
- FR : Campagnes : sensibilité E8 a posteriori (`sensitivity_e8.py`) pour les épisodes P0-01 dont la session n’existait pas à l’arrêt du client ; filtre `confirm.load(exclude=...)`, inutilisé par le rapport pré-enregistré.
- EN: H01 Astra (review of 19 Dec): structured receipt option judged on exact fields; Astra's frozen v1 cue list restored; analysis gates comparisons on series manifests (descriptive report otherwise) and lists planned/recorded/technical/evaluable counts per arm.
- FR : H01 Astra (revue du 19 déc.) : option de reçu structuré jugé sur des champs exacts ; liste v1 d’origine d’Astra rétablie ; l’analyse ne compare deux lots que si leurs manifestes concordent (sinon bilan descriptif) et décompte prévus, enregistrés, échecs techniques et évaluables par bras.
- EN: Campaigns: shared revision citation judge v2 (`h01/revision_judge.py`) in the H01 and H01 Astra benches, v1 verdict kept; H01 Astra arm `guardrev` (minimal guard with a revision check) and amendment D2 analysis.
- FR : Campagnes : juge v2 de citation de révision partagé (`h01/revision_judge.py`) dans les bancs H01 et H01 Astra, verdict v1 conservé ; bras H01 Astra `guardrev` (garde minimale avec vérification de révision) et analyse de l’amendement D2.
- EN: Campaigns: `bilan.py -h/--help` prints its usage; an option is never taken as the output file (it used to write a file named `--help`); `confirm.py` and `sensitivity_e8.py` likewise print usage instead of a traceback. H01 Astra Codex bench, seeded comparison runner and analysis (`campaigns/h01/astra_*.py`).
- FR : Campagnes : `bilan.py -h/--help` affiche son usage ; une option n'est plus prise pour le fichier de sortie (un fichier nommé `--help` était créé) ; `confirm.py` et `sensitivity_e8.py` affichent de même leur usage au lieu d’une trace d’erreur. Banc H01 Astra pour Codex, lanceur tiré au sort et analyse (`campaigns/h01/astra_*.py`).
- EN: Continuity lab: opt-in `named-facts-neutral` (ledger facts, state only, no suggested action); campaign arms `liteneutral` and `liteplacebo`.
- FR : Laboratoire de continuité : `named-facts-neutral` facultatif (faits du registre, état seul, sans action suggérée) ; bras de campagne `liteneutral` et `liteplacebo`.

- EN: Write guard: optional `confine` allow list (only declared outputs may be written in a confined folder), against renamed copies; minimal comparator and arms `litewgc` / `wgminc`.
- FR : Garde d’écriture : liste blanche facultative `confine` (seules les sorties déclarées s’écrivent dans un dossier confiné), contre les copies renommées ; comparateur minimal et bras `litewgc` / `wgminc`.

- EN: Continuity lab: opt-in claim check at Stop (`claim-check.json`) naming declarations that contradict the ledger with the minimal action; campaign arm `liteclaim`.
- FR : Laboratoire de continuité : contrôle facultatif des déclarations au Stop (`claim-check.json`) qui nomme les affirmations contraires au registre avec l’action minimale ; bras de campagne `liteclaim`.

- EN: Continuity lab: opt-in `named-facts` flag naming each recorded task, revision, state and evidence label in the concise texts (hypothesis to measure; arm `litenamed`).
- FR : Laboratoire de continuité : drapeau facultatif `named-facts` qui nomme chaque tâche enregistrée, sa révision, son état et son libellé de preuve dans les textes concis (hypothèse à mesurer ; bras `litenamed`).

- EN: Continuity lab: opt-in write guard for declared outputs (PreToolUse, explicit `ready` state required, fail closed) wired in the inactive Claude Code example, and a documented "gatekeeper" profile; campaigns gain a standard progress report (`campaigns/bilan.py`).
- FR : Laboratoire de continuité : garde d’écriture facultative des sorties déclarées (PreToolUse, état `ready` explicite exigé, échec fermé) branchée dans l’exemple inactif Claude Code, et profil « gardien » documenté ; les campagnes gagnent un bilan standard (`campaigns/bilan.py`).

- EN: Offline CLI for validating and summarizing synthetic JSONL v1 traces; distinguishes accepted records, decisions, observed actions and claimed effects.
- FR : CLI hors ligne pour valider et résumer des traces synthétiques JSONL v1 ; distingue acceptation, décision, action observée et effet revendiqué.
- EN: Bilingual documentation and a candidate tests matrix, with no deployment or release configured.
- FR : Documentation bilingue et matrice de tests candidate, sans déploiement ni version publiée configurés.

- EN: Add a local controlled coordination kit: declarative dependencies, exact-revision approval and revocation, exclusive reservation, reasoned waits and explicit receipt or uncertainty.
- FR : Ajout d’un kit local de coordination contrôlée : dépendances déclaratives, autorisation et retrait par révision, réservation exclusive, attentes motivées, reçu ou incertitude.
- EN: Add three portable skills, opt-in Python hook profiles, reproducible demonstrations, research traceability and bilingual installation/conference material. CI is triggered on pushes and PRs to `main`, with no deployment.
- FR : Ajout de trois skills portables, de profils de hooks Python facultatifs, de démonstrations reproductibles, et de documentation bilingue pour l’installation, la traçabilité scientifique et la conférence. CI sur push ou PR vers `main`, sans déploiement.
