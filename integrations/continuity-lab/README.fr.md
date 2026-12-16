# Laboratoire de continuité SQLite, activation volontaire

[English](README.md) · [Installation](../../INSTALL.fr.md) · [Sources et preuves](../../docs/evidence.fr.md)

Ce profil contient le **vrai trajet Python du harnais**, adapté au dépôt public. `UserPromptSubmit` actualise un registre de test et peut produire du contexte. `Stop` peut renvoyer `decision: block` pour demander un contrôle dans **le même tour actif**. Les deux points d’appel n’exécutent ni action métier, ni lancement d’agent, ni réveil après fermeture du fil. Les commandes de liaison de plan et de remise sont distinctes et ne sont pas invoquées par les gabarits.

## Rejouer sans lancer de client

Depuis la racine d’un clone de confiance sous Linux, avec Python :

```sh
umask 077
export SWARM_LITE_LAB_DIR="$(mktemp -d)"
python3 -c 'import json, os; print(json.dumps(dict(hook_event_name="UserPromptSubmit", session_id="synthetic", cwd=os.getcwd(), turn_id="lab-1")))' |
  python3 -IB integrations/continuity-lab/reprise.py hook
python3 -c 'import json, os; print(json.dumps(dict(hook_event_name="Stop", session_id="synthetic", cwd=os.getcwd(), turn_id="lab-1", stop_hook_active=False)))' |
  python3 -IB integrations/continuity-lab/reprise.py hook
python3 -B integrations/continuity-lab/run_tests.py
```

Le premier appel fournit `hookSpecificOutput`. Le second demande un rapprochement via `decision: block` ; il ne signifie pas que le système a repris le travail. Le registre `swarm-lite-lab.sqlite3` est mutable, dans le dossier jetable indiqué explicitement. Ne jamais utiliser un registre en exploitation ou transmettre son contenu. Le banc de ce profil est Linux : plusieurs vérifications utilisent `/proc`.

## Gabarits Codex et Claude Code

Les [gabarits](templates/) sont des fichiers exemples, **inactifs**. Pour un essai natif volontaire dans un projet jetable et de confiance, relire la commande, configurer uniquement le client choisi à la racine du projet et lui fournir un dossier `SWARM_LITE_LAB_DIR` privé et jetable. Ne pas remplacer un fichier de configuration existant ni activer dans les réglages globaux. Désactiver en retirant uniquement les entrées ajoutées. Aucun démarrage client ni redémarrage en production n’est revendiqué ici.

Le [profil passif](../hooks/README.md) est une autre intégration : il ne modifie aucun registre et ne bloque jamais. Ne pas confondre les deux profils et ne pas les activer ensemble dans la démonstration.

Le répertoire doit avoir un chemin absolu canonique, appartenir à l’utilisateur courant et être en mode `0700`. L’entrée JSON du point d’appel est limitée à 64 Kio ; les chemins directs de liaison de plan restent dans le laboratoire. Ces contrôles ne remplacent pas un environnement isolé : utiliser un système de fichiers de confiance.

Le lanceur de recette crée un dossier privé sur `/dev/shm` par défaut, distinct du système de fichiers racine. Si nécessaire, indiquer un autre volume local de confiance avec `--scratch`. Il ne réutilise pas un registre existant.
