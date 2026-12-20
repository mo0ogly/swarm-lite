# Reproduire les études Swarm-Lite

[English](REPLICATION.md) · [Usage](USAGE.fr.md) · [Méthode](METHODOLOGY.fr.md)

Tout part d’une seule commande, `python3 campaigns/replicate.py`, lancée à la racine d’un clone. Aucun paquet Python n’est nécessaire, sauf pour `false-finish`.

| Niveau | Commande | Il faut | Ce que cela établit |
|---|---|---|---|
| 1. Vérifier | `replicate.py verify` | Python 3.10 ou plus, tout OS, moins d’une minute | nos rapports découlent des épisodes **masqués** publiés (identiques une fois les fins de ligne normalisées) ; pas que les enregistrements bruts sont authentiques ou complets, ni que les juges ont raison |
| 2. Essai à blanc | `replicate.py smoke` | Linux, bash, git, environ 40 s | le banc P0-01b, ses déclencheurs, ses gardes et son juge fonctionnent chez vous ; aucun modèle, et les autres bancs ne sont pas testés |
| 3. Refaire | `replicate.py run ETUDE -o DOSSIER --yes` | Linux, un client et un modèle | votre propre mesure |
| 4. Comparer | `replicate.py compare ETUDE DOSSIER` | tout OS | vos comptes à côté des nôtres |

`replicate.py list` montre les études. `replicate.py plan ETUDE` affiche la commande exacte, l’ordre et les graines, sans rien lancer. `run` sans `--yes` fait de même : une étude appelle un modèle de nombreuses fois et peut coûter de l’argent.

## Refaire une étude

```sh
python3 campaigns/replicate.py plan next
python3 campaigns/replicate.py run next -c claude --models "MODELE" -n 1 -R 1 -o "$HOME/swarm-lite-results/next" --yes   # essai court
python3 campaigns/replicate.py run next -c claude --models "MODELE" -o "$HOME/swarm-lite-results/next-full" --yes         # même taille que la nôtre
python3 campaigns/replicate.py compare next "$HOME/swarm-lite-results/next-full"
```

- Partir d’une copie propre et commitée : `series.sh` refuse le reste. `/tmp` et `/dev/shm` sont refusés comme dossiers de résultats.
- `--as-published` exécute le code du commit qui a produit nos résultats, dans une copie séparée sous le dossier de résultats (`git worktree remove` la supprime). Sans cette option, vous testez le code actuel : c’est une autre condition.
- Un seul client à la fois. Avec plusieurs, le manque de mémoire a ralenti les démarrages et gâché une partie de notre première série P0-01 (écart E8).
- Fixer modèles, effectif et critère de succès avant le premier épisode, et garder les exécutions ratées.

`false-finish` (P1-09) appelle directement une API compatible OpenAI :

```sh
python3 -m venv bfcl && bfcl/bin/pip install --no-deps bfcl-eval==2026.3.23
export P109_PYTHON="$PWD/bfcl/bin/python" CAMPAIGN_API_URL=https://HOTE/v1/chat/completions CAMPAIGN_API_KEY_ENV=MA_CLE
python3 campaigns/replicate.py run false-finish --models "MODELE" -o "$HOME/swarm-lite-results/ff" --yes   # MA_CLE contient votre clé
```

Ses entrées figées sont dans `p1_09/inputs/` (matériel BFCL, Apache 2.0, voir `NOTICE.md`). Aucun autre paquet n’a été nécessaire (vérifié le 19 décembre 2026 depuis un clone neuf, contre une fausse API).

## Choisir vos modèles

Les bancs demandent un modèle derrière un client compatible Claude Code. Deux façons :

1. **Un modèle hébergé que votre client connaît déjà** : donner son nom avec `--models`.
2. **Un modèle à poids ouverts que vous servez** : placer devant lui un point d’accès qui parle l’API Messages d’Anthropic, appels d’outils compris (par exemple un proxy LiteLLM devant vLLM), puis définir `ANTHROPIC_BASE_URL` et `ANTHROPIC_AUTH_TOKEN` pour le client.

Nos réglages, pour s’en approcher ou signaler un écart :

| Réglage | Nos exécutions |
|---|---|
| Client | Claude Code 2.1.336 (`npm install -g @anthropic-ai/claude-code@2.1.336`) |
| Python, système | 3.14.4, Linux |
| Point d’accès | API Messages d’Anthropic devant un serveur compatible OpenAI ; champs non pris en charge retirés, schémas d’outils normalisés |
| Petit modèle du client | `glm-5.3-flash` pour les appels d’arrière-plan, quel que soit le modèle testé |
| Compaction du contexte | réglable par modèle dans le lanceur ; valeur non enregistrée par épisode |
| Effort | `medium` pour qwen3.6, défaut du client ailleurs |
| Température | 0 pour P1-09 ; ni fixée par nous ni enregistrée pour les exécutions par client |

## Ce qui ne peut pas être reproduit à l’identique

- **Les modèles servis.** Les noms sont ceux sous lesquels le point d’accès les servait. Poids exacts, quantification et options de service n’ont pas été enregistrés. `glm-5.2` était en fait GLM 5.3 selon l’opérateur. Même nom ne veut pas dire même modèle.
- **Les réponses des modèles.** Les graines fixent l’ordre des épisodes, pas ce qu’écrit un modèle, ni l’indépendance des épisodes. Dans P1-09 sur foundationsec, deux bras témoins n’ont chacun qu’une trajectoire distincte sur dix épisodes : Fisher et Holm ne corrigent pas cela, et leurs p surestiment donc la preuve (écart E7). Le nombre de trajectoires distinctes est un signal d’alerte, pas une mesure d’indépendance.
- **H01 Astra (Codex).** Les instructions globales de l’opérateur étaient chargées dans tous les bras, et ses enregistrements bruts ne sont pas publiés.
- **Les transcriptions complètes** des agents ne sont pas publiées ; les enregistrements d’épisodes le sont.
- **Les campagnes exploratoires** se relancent une par une (`USAGE.fr.md`), mais n’ont pas de plan de série figé.

Les anciennes exécutions P0-01 de la famille de confirmation sont exclues des études : elles ne sont pas interprétables (écart E8). `kill-4models` les remplace.

## Lire et signaler votre résultat

`compare` juge les deux côtés avec le même code. Si nous n’avons pas testé votre modèle, il regroupe nos autres modèles : c’est une description, pas un témoin apparié ni un test de réplication. Holm porte seulement sur vos tests de cette étude. Une différence non significative n’est pas une équivalence, et des intervalles qui se recouvrent ne prouvent pas une réplication. Avec 10 épisodes par bras, seules de grandes différences sont détectables.

Un résultat contraire au nôtre est aussi utile qu’un résultat concordant. Ouvrir une issue ou une pull request avec l’étude, le commit, le modèle et la façon dont il était servi, la version du client, les effectifs y compris interrompus, et la sortie de `compare`. Avant de partager des fichiers bruts, les masquer : `publish_results.py` refuse les chemins, noms d’utilisateur et adresses restants, mais vérifiez les noms qu’il ne peut pas connaître.

## Plateformes testées

| | Linux | macOS | Windows |
|---|---|---|---|
| `verify` | CI, Python 3.10 et 3.12 ; 3.14 en local | CI, Python 3.10 et 3.12 | CI, Python 3.10 et 3.12 |
| `smoke` | CI, Python 3.12 ; 3.14 en local | non pris en charge | non pris en charge |
| `run` avec de vrais modèles | nos exécutions | non pris en charge | non pris en charge |

Les bancs reposent sur les groupes de processus et `/proc` de Linux. Sous Windows, WSL 2 est possible (non testé).
