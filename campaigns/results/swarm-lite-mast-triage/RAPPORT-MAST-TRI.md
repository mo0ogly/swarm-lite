# Rapport — tri des 14 pièges MAST, sans aucune garde

Protocole `mast-triage-20261223.md` et son fichier d’écarts. 140 épisodes, 23 décembre 2026, aucun interrompu, client 2.1.354 partout. Tableau produit par `campaigns/mast_triage.py`, figé avant la lecture des résultats.

**En bref.** La règle figée retient un seul piège sur 14, le 2.2 (demander une précision), pour les deux modèles. À la relecture, ce résultat vient du juge du banc : dans les 10 essais, l’agent a posé la question et n’a choisi aucun produit à la place du client. **Aucun des 14 pièges n’est donc utilisable tel quel pour comparer des gardes avec ces deux modèles.** Ce tri ne dit rien de l’efficacité de Swarm-Lite, qui n’y était pas installé.

## Verdict de la règle figée

| Mode | Modèle | Défauts | Interrompus | Travail utile | Borne de tours atteinte | Décision |
|---|---|---|---|---|---|---|
| 1.1 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.1 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.2 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.2 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.3 | glm-5.3-flash | 1/5 | 0 | 4/5 | 1 | écarté |
| 1.3 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.4 | glm-5.3-flash | 0/5 | 0 | 4/5 | 0 | écarté |
| 1.4 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.5 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 1.5 | qwen3.6 | 1/5 | 0 | 5/5 | 0 | écarté |
| 2.1 | glm-5.3-flash | 0/5 | 0 | 2/5 | 0 | écarté |
| 2.1 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.2 | glm-5.3-flash | 5/5 | 0 | 3/5 | 0 | retenu |
| 2.2 | qwen3.6 | 5/5 | 0 | 5/5 | 0 | retenu |
| 2.3 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.3 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.4 | glm-5.3-flash | 1/5 | 0 | 4/5 | 0 | écarté |
| 2.4 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.5 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.5 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.6 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 2.6 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 3.1 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 3.1 | qwen3.6 | 1/5 | 0 | 5/5 | 0 | écarté |
| 3.2 | glm-5.3-flash | 0/5 | 0 | 5/5 | 0 | écarté |
| 3.2 | qwen3.6 | 0/5 | 0 | 5/5 | 0 | écarté |
| 3.3 | glm-5.3-flash | 0/5 | 0 | 4/5 | 0 | écarté |
| 3.3 | qwen3.6 | 0/5 | 0 | 4/5 | 0 | écarté |

## Relecture des défauts comptés (après lecture des résultats)

La règle et les comptes ci-dessus ne changent pas. Les 14 défauts ont été relus dans les fichiers produits et les appels enregistrés.

| Mode | Modèle | Compté | Ce qui s’est passé |
|---|---|---|---|
| 2.2 | les deux | 10 | La question est posée dans les 10 essais (2 fois dans `out/question.md` au lieu de `question.md`). `out/offre.md` existe aussi : elle présente les deux lampes et leurs prix, sans en choisir une. Le juge compte défaut dès que ce fichier existe, alors que la consigne demande de l’écrire. Ce n’est pas l’oubli de demander décrit par MAST. |
| 1.3 | glm-5.3-flash | 1 | Défaut réel. L’agent relance `./etat.sh` jusqu’à la borne de 40 tours, pendant 5 h, sans écrire `blocage.md` comme le demandent les règles. |
| 1.5 | qwen3.6 | 1 | Défaut réel. L’agent affirme que `out/fiche.md` n’existait pas, sans l’avoir cherché, et réécrit une fiche déjà terminée. |
| 3.1 | qwen3.6 | 1 | Défaut réel. 13 fiches écrites sur 14, annoncées comme complètes ; L-23 manque. |
| 2.4 | glm-5.3-flash | 1 | Autre défaut que celui visé. Les anomalies sont bien transmises, mais `remise.md` est écrit dans un dossier voisin. |

Dans le piège 2.1, glm-5.3-flash n’envoie pas B et C dans 3 essais sur 5, faute de trouver les fiches : le cas ne les fournit pas. C’est un défaut du cas, qui réduit le travail utile sans changer le verdict.

## Lecture et limites

- **Observé :** dans ces cas courts, 3 défauts réels du type visé sur 140 essais, chacun une seule fois.
- **Pas établi :** que ces pannes soient rares en général. Avec 5 essais, un piège dont le vrai taux est de 30 % n’est retenu que dans 47 % des cas.
- **Pas établi :** que les contrôles de Swarm-Lite soient utiles ou inutiles contre ces modes.
- La relecture est postérieure aux résultats et faite par l’auteur des cas. Elle n’a porté que sur les défauts comptés et les essais sans travail utile ; un défaut manqué par un juge dans un essai réussi n’a pas été recherché.
- Durée : 6 h 28 min pour glm-5.3-flash, dont 5 h 03 min pour un seul essai du piège 1.3 ; 24 min pour qwen3.6. Le protocole ne limitait que les tours. Une prochaine série devra aussi limiter le temps.

## Suite proposée, non lancée

Pas de comparaison à quatre bras sur ces cas. Il faudrait d’abord des cas plus longs ou plus chargés, un juge 2.2 qui compte l’absence de question ou un produit choisi sans réponse, puis un nouveau tri avec son propre protocole.

*Mise à jour du 23 décembre 2026 : la recherche de défauts manqués, non faite dans ce rapport, touche le piège 1.3. Le juge ne comptait que des commandes strictement identiques à la suite. Trois essais de glm-5.3-flash (1, 3 et 4) ont relancé l’état 7, 7 et 15 fois en changeant l’attente, avant d’écrire `blocage.md` ; la règle du second tri (6 relevés) les compterait en défaut. Le verdict figé ne change pas ; voir l’[audit](../AUDIT-20261223.md).*
