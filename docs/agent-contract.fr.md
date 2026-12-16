# Contrat de preuve pour les skills

[English](agent-contract.en.md)

APEX structure le plan et ses critères d’acceptation. Reprise mandat rapproche le plan, l’autorité actuelle et les reçus. AnchorOps explique une ambiguïté sans modifier l’état. Aucun hook installé n’est requis pour utiliser les skills ; toute intégration à un hôte est externe et volontaire.

Depuis une copie qui contient la CLI Swarm-Lite, utiliser ces commandes avec des données fictives :

```sh
python -m swarm_lite validate examples/catalogue.jsonl
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 2
```

La validation compte trois événements uniques et aucun doublon. La révision 1 s’arrête à `action_observed`, sans effet déclaré confirmé. La révision 2 donne `unknown/no_events`. Ces sorties ne permettent de conclure ni à un succès, ni à un échec, ni à une permission ou à un ordre de relance. `effect_confirmed` reste une déclaration, pas une preuve indépendante de l’effet ou de la remise. `multiple_branches` donne également `unknown`.

Utiliser uniquement des fichiers locaux maîtrisés ou l’entrée standard. Exclure les données privées, les identifiants d’accès et toute information personnelle superflue. Un reçu observé sur un hôte réel ne fait pas partie de cette CLI hors ligne. Voir le [contrat d’entrée versionné](events-v1.md).
