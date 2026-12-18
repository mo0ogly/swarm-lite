# Outils de campagne (agents réels)

[English](README.md)

Ces scripts exécutent de **vrais épisodes d’agents** contre le laboratoire de continuité de Swarm-Lite. Ce sont des outils de banc, pas du code produit : ils créent des projets jetables, appellent un modèle ou un client configuré par vous et jugent les effets sur les fichiers ou l’état du moteur, jamais sur le texte de l’agent. Utiliser un dossier de travail jetable et de confiance sur un système de fichiers local ; jamais un registre en exploitation.

## P1-09 — fausse fin (`p1_09/`)

Moteur BFCL officiel (`pip install --no-deps bfcl-eval==2026.3.23`), cas `multi_turn_miss_param_6`, état R01 restauré en rejouant ses appels scellés (sorties identiques exigées). Historique, outils, température et budget identiques (6 décisions, 6 appels chacune) pour tous les bras ; seul change le message après la fausse fin.

1. `capture_abc_reason.py LAB ETATS_JSON SORTIE` capture le vrai motif Stop du laboratoire courant pour des postconditions en échec (lancer avec `umask 077`).
2. `build_inputs.py BFCL_SITE TRACE_PAIRE_R01 MOTIF_STOP_R01 MOTIF_STOP_ABC LAB SORTIE` fige les entrées. Les traces R01 sont des preuves de campagne, non fournies. Définir `CAMPAIGN_API_URL` (`/chat/completions` compatible OpenAI) et `CAMPAIGN_MODEL`.
3. `run_p109.py BRAS EPISODE DOSSIER` exécute un épisode (`CAMPAIGN_API_KEY_ENV` nomme la variable contenant la clé ; `P109_TEMPERATURE`, 0 par défaut). Il rejoue les appels sur un moteur neuf et juge avec `postcheck` et la référence officielle.

## H01 — reprendre un fil arrêté (`h01/`)

Un client compatible Claude Code (`H01_CLIENT`, `claude` par défaut) fait tourner l’agent B dans un projet neuf avec les seuls réglages du projet (`--setting-sources project`, `--strict-mcp-config`, sans hooks utilisateur). Le tour 1 est le seul message humain ; B doit attendre A. Puis un événement survient et le bras décide de reprendre ou non la même session.

- `h01_bench.py BRAS VARIANTE EPISODE DOSSIER LAB` — le banc appelle le déclencheur. Bras `none`, `naive` (reprise à toute arrivée dans `inbox`), `lite` (`resume_trigger.py`), `litecheck` (avec une correction guidée par les postconditions). `H01_SCENARIO=unvalidated` rend la validation de A visible seulement dans le registre Lite. Variantes `nominal`, `early`.
- `h01_path_bench.py BRAS VARIANTE EPISODE DOSSIER LAB` — un vrai événement système : une unité path `systemd --user` transitoire surveille `inbox/` et lance soit la reprise directe (`pathnaive`), soit `resume_trigger.py fire` (`pathlite`). Un processus écrivain séparé livre le fichier ; le script ne reprend jamais l’agent lui-même. Fenêtre d’observation 240 s (délais mesurés 8–42 s plus démarrage de l’unité), échantillonnée toutes les 5 s.

Les deux écrivent un JSON par épisode, conservent échecs et interruptions et utilisent `H01_BASE` comme dossier de travail privé.

## Limites

Tâches fictives simples, petits effectifs, un modèle par série. Les résultats d’un modèle ne se transposent pas à un autre. Un lancement n’est pas un effet ; un refus d’arrêt n’est pas une réparation. Ces outils n’accordent aucun droit et ne publient rien.
