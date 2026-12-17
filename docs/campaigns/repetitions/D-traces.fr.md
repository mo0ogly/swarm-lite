# D · Le reçu de mardi ne valide pas le travail de lundi

[Tableau et reproduction](README.fr.md) · [Données D](results.json) · [Fonction run_traces](reproduce.py)

Une action est notée sur la version 1. La version 2 a même une confirmation. Peut-on dire que l’action de la version 1 est confirmée ? **Non.** Le lecteur doit filtrer le bon dossier avant d’interpréter son avancement.

Pour chaque graine 1103, 2207 et 3319, on change les identifiants fictifs et l’ordre des neuf scénarios, sans défaire la filiation des événements. Chaque trace JSONL est passée à un processus neuf par l’entrée standard de `python3 -B -m swarm_lite summarize - --task catalogue --revision 1`. On compare état, motif d’incertitude, doublons et avertissement de portée. Les 27 lectures ont ces résultats :

| Contenu du journal | Retour pour la version 1 | Concordances |
|---|---|---:|
| Aucune entrée | unknown / no_events | 3/3 |
| Événement reçu | event_accepted | 3/3 |
| Puis décision | decision_recorded | 3/3 |
| Puis action | action_observed | 3/3 |
| Puis effet déclaré | effect_confirmed | 3/3 |
| Même chaîne complète répétée | effect_confirmed, quatre doublons | 3/3 |
| Chaîne complète pour la seule version 2 | unknown / no_events | 3/3 |
| Action en version 1, chaîne complète en version 2 | action_observed | 3/3 |
| Chaîne complète et seconde décision issue du même événement | unknown / multiple_branches | 3/3 |

**À lire pour AnchorOps :** tâche, révision, identifiants des parents, branche concurrente et source de la confirmation. Le lecteur annonce `declared_records_only_not_independent_verification` : il rapporte une déclaration. Une fiche contenant « livré » et la même fiche enregistrée par erreur peuvent être identiques. Trois permutations ne lèvent pas cette ambiguïté. Il faudrait une observation attribuable à la destination. Le [modèle de provenance PROV-DM du W3C](https://www.w3.org/TR/prov-dm/) fournit un vocabulaire pour décrire acteurs, activités et pièces, pas une authentification de ces déclarations.
