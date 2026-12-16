# Installer et exécuter Swarm-Lite

[English](INSTALL.md)

Swarm-Lite s’exécute directement depuis son dossier source. Il faut **Python 3.10 ou plus récent**. Pas de `pip install`, de droits administrateur, d’environnement virtuel, de clé API, de compte ni de paquet Python tiers. Git est facultatif si tu télécharges le ZIP. Seuls le téléchargement et le clonage nécessitent Internet.

## 1. Récupérer le code

Depuis un dossier parent où tu peux écrire, utilise Git :

```text
git clone https://github.com/mo0ogly/swarm-lite.git
cd swarm-lite
git rev-parse HEAD
```

Note l’identifiant affiché si tu veux refaire la vérification sur la même version. Sans Git, choisis **Code → Download ZIP** sur le [dépôt](https://github.com/mo0ogly/swarm-lite), décompresse le ZIP et ouvre un terminal dans le dossier extrait (généralement `swarm-lite-main`). Dans les deux cas, vérifie que les dossiers `swarm_lite/`, `examples/` et `tests/` sont au même niveau avant d’exécuter les commandes.

## 2. Vérifier depuis la racine du dépôt

### Windows (PowerShell)

```powershell
py -3 --version
py -3 -B -m swarm_lite validate examples/catalogue.jsonl
py -3 -B -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
py -3 -B -m unittest discover -s tests -v
```

Si `py` n’est pas disponible, remplace `py -3` par `python` sur chaque ligne et vérifie la version. Ne contourne pas la stratégie d’exécution PowerShell : ces commandes sont directes, sans script à débloquer.

### macOS ou Linux (Terminal)

```sh
python3 --version
python3 -B -m swarm_lite validate examples/catalogue.jsonl
python3 -B -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python3 -B -m unittest discover -s tests -v
```

Si `python3` n’existe pas, utilise `python` seulement après avoir vérifié que la version est au moins 3.10. La première commande vérifie Python ; les deux suivantes vérifient la CLI sur l’exemple fourni ; la dernière lance les tests de non-régression. `-B` évite que Python écrive des fichiers de cache de bytecode.

## 3. Lire le résultat

La validation de l’exemple doit donner :

```json
{"duplicates_input": 0, "unique_events": 3, "valid": true}
```

Le résumé doit indiquer `"state": "action_observed"`, et `"effect_confirmed": 0` dans `counts`. Une action est consignée, mais aucune confirmation d’effet ne figure dans la trace. Même lorsqu’elle figure dans la trace, une confirmation d’effet reste une déclaration de la source, pas une preuve indépendante. Les tests doivent se terminer sur `OK`, avec un nombre de tests non nul. Sur un clone neuf du dépôt public sous Linux/Python 3.12.16, les deux commandes de la CLI et les 13 tests ont réussi. Les commandes Windows et macOS permettent de vérifier ces plateformes ; elles ne constituent pas une preuve d’exécution sur celles-ci.

## Dépannage et précautions

- **Python absent ou plus ancien que 3.10 :** installe une version compatible depuis [python.org](https://www.python.org/downloads/) ou le gestionnaire de paquets de ton système, rouvre le terminal et vérifie la version.
- **No module named `swarm_lite` :** place-toi à la racine du dépôt cloné ou extrait, pas dans le sous-dossier `swarm_lite/`. N’installe pas un paquet homonyme pour contourner cette erreur.
- **Entrée indisponible ou rejetée :** commence par l’exemple fourni. Utilise ensuite un fichier local ordinaire au format JSON Lines encodé en UTF-8, avec un événement par ligne. Évite les liens symboliques, les partages réseau et les chemins contrôlés par d’autres utilisateurs. Voir le [format v1](docs/events-v1.md). Le code de sortie 2 indique une entrée invalide ou illisible, ou des arguments invalides ; le code 0 ne prouve aucun effet réel. Consulte `$LASTEXITCODE` sous PowerShell ou `$?` dans un shell POSIX, juste après la commande.
- **Tes propres traces :** travaille sur une copie stable et expurgée. Ne versionne pas de journaux qui contiennent des secrets ou des données personnelles. Cette CLI ne charge aucun hook natif, ne lance aucun agent, ne change aucun droit et ne transmet aucune donnée. Voir [SECURITY.md](SECURITY.md).


## Coordination contrôlée et hooks

Lancer `python3 -B examples/controlled_run.py` et `python3 -B examples/compare_interventions.py` (sous Windows, remplacer `python3` par `py -3`). Commencer par ces exemples : registre jetable et tâches fictives, rien à activer.

- [Guide de coordination contrôlée](docs/CONTROLLED-ORCHESTRATION.fr.md) : plan, autorisation sur la révision exacte, prise en charge, reçu ou incertitude.
- [Hooks de diagnostic passif](integrations/hooks/README.md) : rejouer les deux événements sans écriture ni blocage.
- [Laboratoire de continuité SQLite](integrations/continuity-lab/README.fr.md) : harnais Python séparé du cas Swarm, état local et contrôle Stop dans le tour. Banc Linux ; aucun client natif supposé installé.
- [Instructions du dépôt](AGENTS.md) et [instructions Claude](CLAUDE.md) ne configurent aucun hook. Aucun profil n’est activé après un clone ou téléchargement ZIP.
