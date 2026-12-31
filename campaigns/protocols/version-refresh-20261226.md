# Protocole figé — études « version ancienne » refaites avec le code actuel

Figé le 26 décembre 2026, avant le premier essai. Accord de Fabrice du 26 décembre 2026 (« lance toutes les campagnes obsolètes ou en attente »). Après le premier essai, ce texte ne change plus ; tout écart va dans un fichier `-DEVIATIONS`.

**Question.** L’[audit du 23 décembre](../results/AUDIT-20261223.md) classe sept études « OK, version ancienne » : leur résultat vaut pour un code qui a changé depuis. Que donnent les mêmes cas avec le code actuel ?

## Ce qui est refait

| Bloc | Études de l’audit | Cas et situations | Bras | Modèles | Boucles | Essais |
|---|---|---|---|---|---|---|
| A | B1 | `P0-01b`, B prête et B pas prête | temoin, naive, guard, lite | glm-5.3-flash | 10 | 80 |
| B | E5 | `H01-ACTIVE` | lite | les quatre | 3 | 12 |
| C | E6, H1, H2 | `H02` | temoin, lite, litequiet, litegate | les quatre | 3 | 48 |
| D | D2 | `H01-D7`, tâche retirée avant l’ordre (`late`) | naive, guard, lite | glm-5.3-flash, gpt-oss-120b | 3 | 18 |

Total : **158 essais**. « Les quatre » : foundationsec, glm-5.3-flash, gpt-oss-120b et qwen3.6 (effort `medium`, comme à l’origine). Le bloc C réunit trois études du même cas et donne l’option silencieuse à foundationsec et à qwen3.6, qui ne l’avaient jamais eue. Durée estimée : 4 à 8 heures.

## Ce qui n’est pas refait, et pourquoi

- **Z2 (`P1-09`, 12 décisions)** : banc à part, par API directe, avec un relais local à préparer. Reste « version ancienne ».
- **Les 35 études « obsolètes »** : chacune est déjà remplacée par une étude meilleure sur la même question, ou sa question n’a plus d’objet. Les rejouer n’apprendrait rien.
- **Les 26 études « à refaire »** : leur cas, leur juge ou leur plan est en défaut. Les rejouer telles quelles redonnerait le même défaut. Une partie a déjà un cas corrigé, avec son propre protocole.

## Exécution

Un client à la fois, Claude Code 2.1.354 en copie figée, ordre tiré au sort, graine 20270140 plus le rang du bloc. Avant chaque essai, le modèle est interrogé hors du temps de l’essai, avec 12 heures d’attente au plus.

```sh
S="bash campaigns/run/series.sh -R 1 -w 43200 -P campaigns/protocols/version-refresh-20261226.md -c CLIENT"
ALL="foundationsec glm-5.3-flash gpt-oss-120b qwen3.6:medium"
P001B_VARIANTS="nominal early" $S -M "glm-5.3-flash" -C "P0-01b=temoin,naive,guard,lite" -n 10 -S 20270141 -o DOSSIER
$S -M "$ALL" -C "H01-ACTIVE" -n 3 -S 20270142 -o DOSSIER
$S -M "$ALL" -C "H02=temoin,lite,litequiet,litegate" -n 3 -S 20270143 -o DOSSIER
D7_VARIANTS="late" $S -M "glm-5.3-flash gpt-oss-120b" -C "H01-D7=naive,guard,lite" -n 3 -S 20270144 -o DOSSIER
```

## Lecture, fixée d’avance

- **Descriptif seulement.** Aucun test, aucun verdict : trois essais par case ne permettent pas de conclure, et la série ne s’ajoute pas à l’ancienne.
- Pour chaque case : issue voulue sur évaluables, à côté du compte ancien. Les essais interrompus ou plantés sont exclus et comptés à part.
- Une case dont le compte s’écarte d’au moins 2 essais sur 3, ou 4 sur 10, est signalée et ses traces sont relues. Un écart n’est pas attribué au code : les modèles servis et le client ont aussi pu changer.
- Sont relus en plus : tous les échecs de `lite`, `litequiet` et `litegate`, et tout départ après retrait dans le bloc D.
- L’audit garde sa classe d’origine ; la nouvelle mesure est citée à côté, avec son commit.

**Arrêt.** Les 158 essais, ou incident matériel. Aucun arrêt au vu d’un résultat intermédiaire. Un essai perdu dans une panne est signalé, pas remplacé en silence.
