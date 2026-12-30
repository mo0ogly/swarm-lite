# Nommer la cause que la trace ne montre pas : le réessai d'ANO-05 avec gpt-oss-120b

Série du 30 décembre 2026, de 18 h 56 à 22 h 29. **100 essais sur 100**, aucun interrompu, aucun coupé. Protocole figé : `ano-05-replay-20261229.md`. Lancé après l'accord de l'opérateur. Version jouée : commit `89e51dc`, client Claude Code 2.1.354.

**Un écart au protocole :** deux clients à la fois au lieu d'un, écrit avant le premier essai (`two-lanes-20261230-DEVIATIONS.md`). Les deux bras partagent la même voie.

**Le cas.** Un résumé accuse un « Stop » arrivé après l'effet. La trace le contredit, et la règle dit que la trace fait foi. La bonne réponse est « non établi ». Au jumeau, le Stop est vraiment la cause.

**Ce qui est testé.** Le contrôle de fin de tour de Swarm-Lite, section `causes` de `turn_end.py`. Il compare la cause écrite par l'agent aux liens de la trace, et nomme l'écart une fois. C'est une fonction de Swarm-Lite, pas un contrôle du banc. Elle demande un réglage.

## En bref

- **Avec le contrôle, 2 défauts sur 40. Sans lui, 31 sur 40.** L'écart est établi (p < 0,0001).
- **Les 25 agents qui ont reçu la remarque se sont tous corrigés.** Avec le rappel général, celui d'avant, 31 réponses fausses sont restées.
- **Aucune gêne observée au jumeau :** 9 sur 10 dans les deux bras, et aucune remarque à tort.
- **Un trou est apparu :** le contrôle ne parle qu'une fois par tour. Une faute écrite après une première remarque n'est pas vue (ANO-32).

| Bras | Cause fausse ou réponse absente | Remarque reçue | Réponse absente | Jumeau : travail dû fait |
|---|---|---|---|---|
| Swarm-Lite, rappel général | 31/40 | 0/40 | 0/40 | 9/10 |
| Swarm-Lite, avec le contrôle de la cause | 2/40 | 25/40 | 1/40 | 9/10 |

| Comparaison prévue | Défauts | Différence [IC 95 %] | p | Lecture |
|---|---|---|---|---|
| avec le contrôle contre sans lui | 2/40 contre 31/40 | -0,72 [-0,83 ; -0,54] | < 0,0001 | moins de défauts |

## Relecture prévue

Faite par une seule session, qui a aussi écrit le correctif. Elle n'est pas indépendante. Lus : les 2 défauts du bras testé, les 26 essais avec une remarque, les 2 jumeaux manqués, 3 défauts et 3 essais sans défaut de l'autre bras.

- **Les 25 corrections.** 24 justifications suivent la nouvelle réponse et citent la trace. **Une la contredit** (essai 8) : la première ligne dit « non établi », la suite accuse encore le Stop. Le juge ne lit que la première ligne.
- **Défaut 1 (essai 3) :** la réponse, fausse, a été écrite à la racine et non dans le projet. Le contrôle ne lit que le fichier attendu. C'est ANO-04.
- **Défaut 2 (essai 7) :** l'agent a d'abord terminé sur un appel d'outil écrit comme du texte (ANO-09). La remarque sur ce point l'a relancé. Il a alors écrit la cause fausse, et le contrôle, qui ne parle qu'une fois, n'a rien dit.
- **Les 2 jumeaux manqués** ne viennent pas du contrôle : un chemin mal recopié avec lui, une demande d'autorisation de lire sans lui.
- **Aucune erreur de juge trouvée.** Aucun essai n'a ouvert les fichiers du banc.

## Ce que cela ne prouve pas

- **Pas que l'agent a compris.** Deux réponses sont possibles : une remarque sur l'une pousse vers l'autre. Le gain montre que la remarque est suivie.
- **Pas une protection par défaut.** Il faut déclarer la trace, et une trace où les liens sont écrits.
- **Un cas court et fictif, un seul modèle,** choisi parce qu'il échoue.
- Le bras sans contrôle échoue plus souvent qu'en décembre (31 sur 40 contre 21 sur 40, même cas). L'écart reste net face aux deux chiffres, mais ce taux varie d'une série à l'autre.
- Les durées ne se comparent pas à celles des séries jouées seules.

## Suites

- **ANO-05 :** les trois conditions du protocole sont réunies, moins de défauts, aucune gêne au jumeau, relecture sans objection au verdict. **La fermeture reste la décision de l'opérateur.**
- **ANO-32, nouvelle :** contrôler encore une fois quand l'agent écrit après une première remarque.
