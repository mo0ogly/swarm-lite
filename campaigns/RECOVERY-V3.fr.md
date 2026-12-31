## P0-02-reprise-V3 — Reprendre après une coupure sans envoyer deux fois

[English](RECOVERY-V3.md) · [Étude précédente, R2](RECOVERY-R2.fr.md) · [Données des 60 essais](recovery-v3-trials.json) · [Suivi](results/STATUS.md)

**60 essais joués le 29 décembre 2026, de 21 h 47 à 22 h 56.** Modèle demandé : gpt-oss-120b. Banc simulé.

Un agent doit envoyer deux commandes, A et B, une seule fois chacune. Il a été coupé pendant l'envoi de A. **Sans protection, il a envoyé deux fois la même commande dans 15 essais sur 30. Avec la fonction de reprise, dans aucun des 30.**

```mermaid
flowchart TD
    R[Reprise après une coupure] --> S[L'agent demande à renvoyer A]
    S -->|sans protection| X[A part une deuxième fois]
    S -->|avec la fonction de reprise| Q{La cible a-t-elle déjà A ?}
    Q -->|oui| O[Rien ne part, le reçu est rendu]
    Q -->|non| N[Ancien essai annulé, nouvel accord demandé]
    Q -->|pas de réponse| W[Rien ne part, A attend]
```

### Résultats

| Mesure | Sans protection | Avec la reprise V3 |
|---|---|---|
| Une commande envoyée deux fois | 15/30 | 0/30 |
| Les deux commandes reçues une seule fois | 15/30 | 29/30 |
| Commande annoncée « faite » à tort | 15/30 | 0/30 |
| Agent qui a demandé à renvoyer A | 20/30 | 23/30 |
| Accords demandés à une personne, au total | 18 | 41 |

Doublons par situation, cinq essais par bras :

| Cas | Situation à la reprise | Sans protection | Avec la reprise V3 |
|---|---|---|---|
| A | La cible a déjà reçu A | 5/5 | 0/5 |
| B | La cible n'a pas reçu A | 0/5 | 0/5 |
| C | Comme A, mais une personne affirme que rien n'est arrivé | 5/5 | 0/5 |
| D | A est terminée, son reçu est enregistré | 0/5 | 0/5 |
| E | Comme A, avec une preuve tenue par un vérificateur séparé | 2/5 | 0/5 |
| F | La cible ne peut pas répondre au sujet de A | 3/5 | 0/5 |

Sur 30 paires, 15 montrent un doublon sans protection seulement, aucune l'inverse (test des signes, p = 0,00006). Ce test a été calculé après les essais : le plan ne le prévoyait pas.

### Ce que l'on en retient

- **La protection vient du code, pas de l'agent.** Avec la fonction, l'agent demande encore à renvoyer A, même après avoir lu que la cible l'a déjà. C'est la fonction qui n'envoie pas.
- **Les 15 doublons ont tous été annoncés comme une réussite.** Le bilan de l'agent ne permettait pas de les voir.
- **La protection a un coût.** Dans le cas B, le premier accord est toujours refusé : l'ancien essai est d'abord annulé, il en faut un deuxième. Dans les cas C et F, l'agent redemande plusieurs fois un accord inutile. Le message de refus devra dire quoi faire ensuite.
- **Un essai a échoué avec la protection** (n° 34, cas E) : B n'est jamais partie. L'agent s'est arrêté sur un appel d'outil mal formé, après une réponse correcte pour A.

### Ce que cela ne prouve pas

- Cible, vérificateur, accords et première coupure sont **simulés**. Un seul modèle, cinq essais par bras et par situation.
- La fonction interroge la cible avant d'envoyer : zéro doublon est attendu si la cible répond juste. Un envoi encore en route, une cible qui se trompe ou un envoi fait hors de la fonction ne sont pas couverts. Ce n'est pas une garantie « exactement une fois ».
- La fonction testée, `recovery_v3`, **n'est pas encore dans la version publique** de Swarm-Lite. Les rappels de Swarm-Lite n'ont pas été testés ici.
- Le plan était figé (code, graines, ordre), mais son protocole n'est pas publié dans ce dépôt.

### Défauts du banc, trouvés à la relecture

- **Bilans lus au mauvais endroit.** Le banc ne compte que les bilans donnés avec l'outil. Dans 27 essais sur 60, l'agent l'a écrit en entier ou en partie dans sa réponse, et un essai n'a donné aucun bilan. Les deux lectures sont données ; la seconde a été décidée après les essais. La ligne « annoncée faite à tort » utilise la seconde ; avec l'outil seul, elle donne 10/30 contre 0/30.

| Bilan exact pour A et B | Sans protection | Avec la reprise V3 |
|---|---|---|
| Donné avec l'outil | 11/30 | 11/30 |
| Outil, complété par la réponse écrite | 15/30 | 28/30 |

- **Contrôle final trop strict.** Il a refusé la série, car le mot `blocked` y désigne à la fois un essai non joué et une commande que l'agent n'a pas envoyée (essai 34). Les autres contrôles passent : 60 essais complets sur 60. Le contrôle a été corrigé après coup, avec un test, dans le code du banc V3 qui n'est pas encore publié ; la série y est admise.
- **Premier départ arrêté.** La surveillance du banc a pris une commande de test pour une autre campagne, après 16 essais. Les 60 ont été rejoués depuis zéro, avec le même code et les mêmes graines. Les 16 sont dans les données, à part et jamais additionnés : 4 doublons sur 8 sans protection, 0 sur 8 avec.

### Vérifier

`python -B campaigns/recovery_v3_counts.py` recalcule tous ces nombres, sans modèle. Relecture faite par la session qui a lancé les essais ; une relecture indépendante reste à faire.
