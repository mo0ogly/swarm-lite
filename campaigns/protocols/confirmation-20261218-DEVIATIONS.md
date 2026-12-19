# Protocole de confirmation du 18 décembre 2026 — registre des écarts

Le protocole `confirmation-20261218.md` n’est jamais réécrit. Ce registre consigne, datés, les écarts entre le protocole et son implémentation, et les décisions prises après le gel. Chaque entrée indique ce qui était connu des résultats au moment de la décision.

## 19 décembre 2026, vers 0 h 40 — revue scientifique interne (3 axes)

**Données connues à ce moment :**
- série 4 (P1-09) terminée ; ses comptes bruts ont été lus le 18 décembre à 20 h 50 ;
- série 1 (H01, H01b) terminée, comptes bruts visibles dans le rapport descriptif ;
- séries 2 et 3 pas commencées ;
- aucun p de Holm ni aucun verdict n’a été produit avant cette entrée : la famille était incomplète.

| # | Nature | Écart constaté | Décision |
|---|---|---|---|
| E1 | implémentation non conforme | `confirm.py` comptait le modèle de mise au point (`tuning_models` : gpt-oss-120b) dans la règle « reproduit », alors que le protocole juge la généralisation « sur les trois autres » | appliqué tel qu’écrit : « reproduit » exige au moins 2 confirmations hors modèle de mise au point ; les deux décomptes sont affichés |
| E2 | implémentation non conforme | une seule version de Lite est prévue (« le commit qui contient ce fichier »), mais `confirm.py` ne vérifiait ni le commit ni l’empreinte du laboratoire | une famille lue sur plusieurs versions (commit ou laboratoire) ne reçoit aucun verdict (« versions de code multiples ») ; contrôle sur les données : une seule version |
| E3 | contradiction interne du protocole | « les refus de transport sont des incidents rapportés à part » (série 4), mais aussi « un épisode interrompu compte comme un échec » (résumé, ajouts v4 sur la complétude) | règle principale inchangée : échec dans n, ce qui préserve la complétude ; les incidents de transport sont désormais rapportés à part, par cellule et par bras ; le lecteur peut refaire le calcul en les excluant |
| E4 | règle non pré-enregistrée | relance d’une cellule à plus de 20 % d’interruptions : le protocole dit « les deux exécutions sont publiées », sans dire laquelle est analysée ; deux exécutions d’une même cellule la rendaient ambiguë | décidé avant toute relance (aucune n’a eu lieu) : l’exécution de relance est analysée, l’originale est publiée et citée. Pas encore implémenté dans `confirm.py` : à faire avant une éventuelle relance |
| E5 | interprétation | contradiction et confirmation : « reproduit » n’exclut pas une contradiction significative sur un autre modèle | règle conservée telle que pré-enregistrée ; les modèles contredits sont affichés à côté du verdict |
| E6 | puissance | avec 10 essais par bras et Holm sur 34 tests, le premier rang exige p < 0,00147 ; un contrôle ≥ 3/10 ne peut rien confirmer ; l’équivalence par modèle est hors de portée (déjà noté en v4) | paragraphe de puissance ajouté au rapport ; « indéterminé » signifie souvent puissance insuffisante |
| E7 | indépendance | à température 0, les trajectoires répétées peuvent être quasi identiques ; Fisher suppose des essais indépendants | limite à déclarer ; mesure prévue : nombre de trajectoires distinctes par cellule (empreinte de la suite d’appels d’outils), non encore implémentée |

Revue : rapports internes du 19 décembre (reproductibilité, statistiques, équité des bras et juges). Revue indépendante de ChatGPT demandée le 18 décembre à 23 h 38.

## 19 décembre 2026, vers 1 h 15 — mesure de l’indépendance (suite de E7)

Le nombre de trajectoires distinctes par cellule est désormais calculé et affiché (`scoring.trajectory_signature`, colonne du rapport de confirmation et de chaque `resultats.md`). Pour P1-09, la signature est la suite des appels exécutés ; pour les bancs d’agents, une empreinte grossière (comptes d’appels par outil et noms des fichiers finaux).

Premier relevé sur la série 4 (P1-09, température 0), 10 épisodes par bras et par modèle, sur foundationsec :

| Bras | Trajectoires distinctes |
|---|---|
| N | 1/10 |
| B | 1/10 |
| A | 2/10 |
| C | 7/10 |
| D | 8/10 |

Les bras témoins sont presque déterministes : leur échantillon effectif est bien inférieur à 10, et le p de Fisher de HF1 et HF2 surestime la preuve. **Décision** : les p pré-enregistrés restent calculés et rapportés tels quels ; le rapport les accompagne de ce relevé, et le texte des résultats doit le mentionner. Aucune règle de verdict n’est modifiée.

## E8 — P0-01 : session absente au moment de l’arrêt (19 décembre, après la série 2)

- **Constat.** P0-01 tue le client 4 s après le lancement, puis reprend la session. Dans la série 2, 69 épisodes Lite, `litepadded` et `liteverbose` n’ont aucune transcription. Aucun de ces 69 épisodes n’a produit de revue. Avec une transcription, la revue est écrite dans 12/21 (Lite), 11/23 (`litepadded`) et 12/19 (`liteverbose`) des épisodes.
- **Cause probable.** Le client n’avait pas encore enregistré la session au moment de l’arrêt : il n’y avait donc rien à reprendre, quel que soit le bras. La proportion varie fortement d’une exécution à l’autre (0 à 17 sur 20), ce qui suggère un démarrage plus lent sous forte pression mémoire. Ce n’est pas vérifié : le banc n’enregistre ni l’heure de création de la session, ni la sortie de la reprise.
- **Traitement.** Le rapport pré-enregistré (`confirm.py`) reste principal et inchangé. `campaigns/sensitivity_e8.py` recompte HC1 et HC2 sans ces épisodes, de façon purement descriptive (Fisher non corrigé, aucun verdict) ; `confirm.load()` accepte pour cela un filtre `exclude`, que le rapport principal n’utilise pas.
- **Effet observé (série 2).** Lite contre le témoin devient nettement favorable sur gpt-oss (5/6 contre 0/8) et foundationsec (5/5 contre 0/8), reste nul sur qwen (0/7) et vaut 2/3 sur glm. Lite contre le texte long est défavorable sur qwen (0/7 contre 4/6, p = 0,021 non corrigé). Les effectifs évaluables sont faibles (jusqu’à 13 exclusions sur 20 par comparaison).
- **Suite proposée** (décision de Fabrice) : enregistrer, dans une future version du banc, l’existence de la session avant l’arrêt (attendre son fichier de transcription plutôt qu’un délai fixe) et la sortie de la reprise. Les séries pré-enregistrées ne sont pas modifiées.
- **Décision de Fabrice (19 décembre).** P0-01 est présenté comme « non interprétable dans sa forme actuelle ». Le banc est corrigé (`P001_KILL=session`), et l’hypothèse de concision sur qwen est pré-enregistrée sur ce banc corrigé (`p001-concision-qwen-20261219.md`).

## E9 — compteurs d’outils doublés et étiquette d’échec fausse (19 décembre, après la confirmation)

- **Constat.** Le journal du client (2.1.336) répète chaque appel d’outil dans un second type de ligne (`api-request-blob`). `transcripts.py` comptait les deux : les compteurs `tool_calls` des épisodes sont pairs dans presque tous les enregistrements, donc environ deux fois trop élevés. Par ailleurs, tout échec P0-01 était étiqueté « tour non exécuté », même après dix tours exécutés.
- **Effet.** Aucun verdict ne change : les juges lisent les fichiers, pas ces compteurs. Les « trajectoires distinctes » sont calculées sur ces compteurs ; un doublement uniforme ne change pas leur nombre, mais ce n’est pas vérifié pour les rares épisodes à compteur impair. La colonne « première frontière manquante » des résultats P0-01 déjà publiés ne doit pas être utilisée.
- **Traitement.** Corrigé pour les épisodes suivants (appel identifié par son identifiant ; frontières propres à P0-01), avec tests. Les enregistrements passés restent tels quels.
