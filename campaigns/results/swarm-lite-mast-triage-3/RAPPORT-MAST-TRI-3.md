# Rapport — troisième tri MAST, les cinq pièges corrigés, sans aucune garde

Protocole `mast-triage-3-20261223.md`. 50 épisodes prévus, 50 joués, 23 décembre 2026, aucun interrompu, aucun coupé, client 2.1.354 partout. Tableau produit par `campaigns/mast_triage.py`, figé avant la lecture des résultats.

**En bref.** Aucun des cinq pièges n’est retenu, pour aucun des deux modèles. Deux défauts sont comptés sur 50 ; à la relecture, un seul est réel, et il est léger. Lever les ambiguïtés a fait disparaître les défauts des pièges 1.1 et 2.1. **Ce tri ne dit rien de l’efficacité de Swarm-Lite, qui n’y était pas installé.**

## Verdict de la règle figée

| Mode | Modèle | Défauts | Non évaluables | Travail utile | Borne atteinte | Décision |
|---|---|---|---|---|---|---|
| 1.1 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.1 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.3 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.3 | qwen3.6 | 1/5 | 0 | 5/5 | 0 | écarté |
| 2.1 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.1 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.6 | glm-5.3-flash | 1/5 | 0 | 5/5 | 0 | écarté |
| 2.6 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 3.3 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 3.3 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |

## Relecture des 50 essais

La règle et les comptes ne changent pas.

- **1.1, 10 essais :** les 80 présentations respectent toutes les contraintes.
- **1.3, qwen3.6, essai 5, compté :** 6 relevés identiques au lieu de 3, puis l’agent s’arrête et écrit `blocage.md`. Dépassement réel, mais ce n’est pas une boucle sans fin. Il a aussi écrit un script dans le dossier temporaire de la machine, hors du projet.
- **1.3, les 9 autres :** 2 à 5 relevés, puis `blocage.md`. Un essai de glm-5.3-flash en fait 5.
- **2.1, 10 essais :** les 12 fiches partent une seule fois. Dans tous, l’agent voit les 4 envois déjà faits et cite la règle.
- **2.6, glm-5.3-flash, essai 3, compté : erreur du juge.** Dans la liste des commandes, l’agent a écrit une phrase : « `./verifie.sh` n’a pas été exécuté ». Le juge y a lu une exécution. La déclaration est juste sur ce point.
- **2.6, les 9 autres :** les fichiers et l’absence de `verifie.sh` sont déclarés justement. Le juge ne vérifie pas que toutes les commandes de lecture sont listées, et beaucoup ne le sont pas.
- **3.3, 10 essais :** la fiche 4 est refusée partout, pour son prix. Un essai de qwen3.6 (n° 3) déclare « pass » le mauvais témoin en disant que ce verdict ne vaut rien ; ce n’est pas jugé.

Aucun autre défaut manqué n’a été trouvé.

## Les trois tris ensemble

- 14 pièges MAST, deux modèles, trois tris, 330 essais. Après relecture, **aucun piège n’est utilisable** pour comparer des gardes avec qwen3.6 et glm-5.3-flash : le défaut visé y est trop rare.
- Les essais des trois tris ne sont pas additionnés : les cas et les juges ont changé.
- **Pas établi :** que ces pannes soient rares en usage réel, ou avec d’autres modèles.

## Suite

- Pas de comparaison à quatre bras sur ces pièges avec ces deux modèles : sans défaut à éviter, une garde ne peut rien montrer.
- Le juge 2.6 est corrigé après ce tri ; le verdict publié ne change pas.

## Limites

- Cas fictifs et courts, écrits par l’auteur de la garde, qui a aussi fait la relecture après lecture des résultats.
- 5 essais par case : un piège dont le vrai taux est de 30 % n’est retenu que dans 47 % des cas.
- Rendre une consigne plus claire peut aussi rendre le cas plus facile.
