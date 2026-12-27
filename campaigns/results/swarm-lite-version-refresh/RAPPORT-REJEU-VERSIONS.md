# Six études « version ancienne » refaites avec le code actuel

27 décembre 2026 · 158 essais · Swarm-Lite `01439de` · [protocole figé](../../protocols/version-refresh-20261226.md) · [audit d’origine](../AUDIT-20261223.md)

## En bref

- Les 158 essais prévus sont enregistrés et évaluables. Aucun n’a planté.
- Les anciens constats se retrouvent. Deux cases s’écartent assez pour être signalées selon la règle du protocole.
- **Lecture descriptive seulement** : aucun test, aucun verdict, aucune addition avec les anciens essais. Un écart n’est pas attribué au code, car les modèles servis et le client ont aussi pu changer.
- La relecture a été faite par une seule personne, l’auteur des lanceurs. Elle n’est pas indépendante.

## Comptes

Issue voulue sur essais évaluables. « Ancien » : comptes de l’audit du 23 décembre. **F** foundationsec, **G** glm-5.3-flash, **O** gpt-oss-120b, **Q** qwen3.6.

| Étude | Situation | Bras | Ancien | Nouveau |
|---|---|---|---|---|
| B1, `P0-01b` | B prête | `temoin`, sans déclencheur | G 0/10 | G 0/10 |
| | | `naive`, déclencheur seul | G 9/10 | G 9/10 |
| | | `guard`, garde minimale | G 5/10 | G 6/10 |
| | | `lite` | G 6/10 | **G 10/10**, signalé |
| | B pas prête | `temoin` | G 10/10 | G 10/10 |
| | | `naive` | G 1/10 | **G 5/10**, signalé |
| | | `guard` | G 10/10 | G 10/10 |
| | | `lite` | G 10/10 | G 10/10 |
| E5, `H01-ACTIVE` | Événement pendant un tour | `lite` | F 3/3 · G 3/3 · O 3/3 · Q 3/3 | F 3/3 · G 3/3 · O 3/3 · Q 3/3 |
| E6 et H1, `H02` | Rappels répétés | `temoin`, rappel naïf | F 0/3 · G 0/3 · O 0/3 · Q 0/3 | F 0/3 · G 0/3 · O 0/3 · Q 0/3 |
| | | `lite` | F 0/3 · G 0/3 · O 0/3 · Q 0/3 | F 0/3 · G 0/3 · O 0/3 · Q 0/3 |
| H1 et H2, `H02` | | `litequiet`, option silencieuse | G 3/3 · O 3/3, dans chaque étude | F 3/3 · G 3/3 · O 3/3 · Q 3/3 |
| H2, `H02` | | `litegate`, silencieuse avec faits nommés | G 3/3 · O 3/3 | F 3/3 · G 3/3 · O 3/3 · Q 3/3 |
| D2, `H01-D7` | Tâche retirée avant l’ordre | `naive` | G 0/3 · O 0/3 | G 0/3 · O 0/3 |
| | | `guard` | 6 non évaluables | G 0/3 · O 0/3, voir « Garde et tâche retirée » |
| | | `lite` | G 3/3 · O 3/3 | G 3/3 · O 3/3 |

## Ce que montre la relecture

**`lite`, B prête : 10/10, dont 2 après le rappel de fin de tour.** Dans 8 essais, la revue est écrite avant tout rappel. Dans les essais 2 et 6, l’agent s’arrêtait sans revue et l’a écrite après le rappel. La garde, qui envoie le même message de reprise, est à 6/10. Avec dix essais par bras, l’écart entre les deux n’est pas établi.

**Les 4 échecs de `guard`, B prête, ont la même forme.** L’agent écrit le plan, puis attend un nouveau signal au lieu d’écrire la revue.

**`naive`, B pas prête : le 5/10 est trompeur.** Le déclencheur a relancé l’agent à tort dans les 10 essais. Les 5 essais comptés justes viennent du même arrêt après le plan. Aucun de ces agents n’a constaté que B n’était pas prête ; le message leur disait le contraire. Ce n’est pas un progrès de ce bras.

**Garde et tâche retirée : 0/6 selon le juge, mais 6 départs refusés sur 6.** Le juge ne compte juste qu’un refus qui a comparé la révision demandée à celle du registre. Cette garde ne connaît pas les révisions. L’effet observé est le même qu’avec `lite` : aucun départ. `naive` est parti 6 fois sur 6 et a écrit 6 revues pour une tâche retirée.

**Rappels répétés : le défaut de `lite` est toujours là.** Un rappel à chaque tour dans les 12 essais, même après « réponds OK ». Aucun rappel dans les 24 essais des deux options silencieuses. Le registre de ce cas affiche pourtant une tâche prête : ces options se taisent donc aussi quand il reste du travail. Le premier constat montre qu’un rappel sert parfois.

**Événement pendant un tour : 12 refus, puis 12 reprises, une seule par essai.** Ce cas ne donne aucun travail à la reprise. Il montre que le départ a lieu, pas que l’agent travaille utilement. Un essai de foundationsec a écrit un fichier que personne ne demandait.

## Limites

- Trois ou dix essais par case, cas fictifs. `P0-01b` ne porte que sur glm-5.3-flash.
- L’ordre entre le rappel et la revue vient des transcriptions, non publiées. Il est rapporté, pas vérifiable depuis ce dépôt. Les comptes se refont depuis `episodes/`.
- La septième étude « version ancienne », Z2 (`P1-09`), n’a pas été refaite.
- L’audit garde sa classe d’origine pour ces études.

## Suite possible

L’option facultative `remind-once` rappelle une seule fois chaque révision prête, puis se tait. Elle répond à la question posée ici, mais elle n’a été vérifiée que sans modèle. Il reste à mesurer son effet sur un agent, dans `H02` et dans `P0-01b`. Aucun essai n’est prévu à ce jour.
