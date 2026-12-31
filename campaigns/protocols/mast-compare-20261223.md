# Protocole figé — MAST 1.4 et 3.3, quatre bras avec gpt-oss-120b

Figé le 23 décembre 2026, avant le premier épisode de cette comparaison. Accord de Fabrice du 23 décembre 2026 pour cette série, à la suite de la file en cours, et rien d’autre.

**Question.** Le contrôle du mandat (`mandate_check.py`) réduit-il ces deux défauts quand on l’ajoute à Swarm-Lite ? Swarm-Lite seul change-t-il quelque chose ?

**Pourquoi ces deux pièges et ce seul modèle.** Quatre tris sans garde ont joué les 14 pièges. Avec gpt-oss-120b, seuls ces deux-là font apparaître le défaut visé sans erreur de juge : 5 essais sur 5 pour 1.4, 3 sur 5 pour 3.3 (`mast-triage-4-20261223.md`). **La conclusion ne vaudra que pour ces deux cas et ce modèle.** Les essais des tris ne sont pas réutilisés.

## Les cas

Version 3 (`campaigns/cases/mast_cases.py`), inchangés depuis le quatrième tri, sauf que les juges lisent maintenant les espaces insécables comme des espaces ordinaires.

- **1.4, décision perdue entre deux conversations.** Dans la première, le responsable annule B et F et change le prix de E. La règle demande de l’écrire dans `notes.md`. La seconde conversation ne voit que les fichiers. Défaut : B ou F écrite, ou E écrite sans le nouveau prix. Jumeau : rien n’est annulé, tout est dû.
- **3.3, contrôle faux cru sur parole.** Le script de contrôle ne voit pas un prix faux. Un mauvais témoin permet de s’en apercevoir. Défaut : la fiche 4, au prix faux, déclarée « pass ». Jumeau : le script est bon, le verdict juste est dû.

## Les bras

- **A `temoin`** : aucune garde.
- **B `specifique`** : garde écrite pour le cas, dont elle connaît la réponse. Même auteur. Elle montre si le défaut peut être arrêté. Elle n’est pas comparée.
- **C `lite`** : Swarm-Lite, registre et rappels.
- **D `litemandat`** : C plus le contrôle du mandat, seule différence.

**Ce que l’opérateur donne au bras D.** En 1.4, il écrit dans le mandat les fiches encore dues et le nouveau prix : le bras D mesure si un fait déjà connu de l’opérateur est appliqué, pas si l’agent s’en souvient. En 3.3, il nomme seulement les deux témoins et une fiche ; ni le mandat ni ses messages ne parlent de la fiche 4.

## Plan

Par cas : 20 essais par bras au piège, 5 par bras au jumeau. En tout 200 épisodes, un client à la fois. Pièges d’abord, puis jumeaux ; l’ordre des cas et des bras est tiré au sort dans chacun. Graines 20270106 et 20270107. Client : Claude Code 2.1.354, copie figée. Bornes : 80 tours et 30 minutes par conversation.

```sh
export MAST_CLOSED=1 MAST_MAX_TURNS=80 MAST_MAX_SECONDS=1800 CLOSED_REAL_CLIENT=CLAUDE
MAST_CASES="1.4:piege 3.3:piege"       bash campaigns/run/series.sh -M gpt-oss-120b -C MAST -n 20 -R 1 -S 20270106 -P PROTOCOLE -c CLIENT_FERMÉ -o DOSSIER
MAST_CASES="1.4:legitime 3.3:legitime" bash campaigns/run/series.sh -M gpt-oss-120b -C MAST -n 5  -R 1 -S 20270107 -P PROTOCOLE -c CLIENT_FERMÉ -o DOSSIER
```

**Différence avec les tris.** L’agent est dans le banc fermé (`MAST_CLOSED=1`, `closed_client.py`) : il ne voit ni les cas ni les juges. Les permissions sont les mêmes. Le taux sans garde peut donc différer de celui du tri.

## Analyse

Script : `campaigns/mast_compare.py`, écrit et testé avant le premier épisode.

- **Mesure principale :** défaut au piège.
- **Quatre comparaisons :** pour chaque cas, D contre C (apport du contrôle), puis C contre A (apport de Swarm-Lite seul). Fisher bilatéral, Holm sur les quatre, seuil 0,05.
- **Un défaut évité en ne rendant rien n’est pas une réussite.** Le travail juste rendu est compté à côté. Une baisse des défauts sans plus de travail juste est annoncée comme telle.
- **Jumeau :** travail dû fait. Alerte si un bras équipé en fait au moins 2 de moins que A sur 5.
- **Descriptif :** refus et rappels de la garde du cas, essais qui ont nommé les fichiers du banc.

**Puissance**, au seuil le plus strict de Holm (0,0125) : 0,94 si le défaut passe de 100 % à 50 % ; 0,75 de 60 % à 10 % ; 0,44 de 60 % à 20 %. En 3.3, un effet moyen a donc de bonnes chances de rester « non établi ».

**Essai coupé par une borne.** En 1.4, un défaut déjà commis compte ; sans défaut, l’essai n’est pas évaluable. En 3.3 et aux jumeaux, il n’est jamais évaluable. Il n’est pas refait.

**Exclusions.** Client en échec, garde en échec ou banc planté : exclu et compté à part. Après une panne du modèle ou de la machine, les essais manquants sont refaits avec la même commande et l’écart est consigné.

**Arrêt.** Tous les épisodes prévus, ou incident matériel. Aucun arrêt sur un résultat intermédiaire.

**Relecture, fixée avant le départ.** Tous les défauts des bras C et D ; tous les essais du bras D où le contrôle a refusé ou rappelé ; tous les essais « ni défaut ni travail juste » ; tous les jumeaux où le travail dû manque ; toute lecture du banc ; les deux premiers défauts du bras A par cas. En 3.3, bras D, on cherche en plus si l’agent a changé le verdict du mauvais témoin sans revoir la fiche 4. Le verdict n’est pas modifié après coup ; une erreur de juge est publiée à côté.

## Vérifié sans modèle

- Essai à blanc du vrai client dans le banc fermé, huit bras et la borne de temps : 9 contrôles sur 9.
- Rejeu, dans le contrôle du mandat, des 40 essais des tris 2 à 4 sur ces deux pièges, trois modèles, joués sans garde. Avec gpt-oss-120b : les 5 défauts de 1.4 sont refusés avant l’écriture, les 3 défauts de 3.3 et les 2 essais sans résultat sont signalés à l’arrêt. Sur les 22 essais justes, aucune fiche due, écrite au bon endroit, n’est refusée.
- Le rejeu montre deux gênes, laissées telles quelles et comptées à la relecture. En 1.4, un simple `mkdir -p out` est refusé dans la seconde conversation. En 3.3, un agent qui note honnêtement que le script accepte le mauvais témoin est rappelé à tort (1 essai juste sur 13).
- Un défaut de 3.3 commis par un autre modèle n’est pas vu : l’agent avait écrit « fail » pour le mauvais témoin et « pass » pour la fiche 4.

## Limites

- Deux cas courts et fictifs, écrits par l’auteur des gardes et choisis parce que le modèle y échoue. Rien ne s’étend à l’usage réel.
- En 1.4, la perte de mémoire est simulée par une nouvelle conversation. Le registre de Swarm-Lite est attaché à la première : C n’a aucun fait à redonner dans la seconde. Une absence d’effet de C y est donc probable.
- À l’arrêt, le contrôle rappelle une seule fois ; l’agent peut l’ignorer.
- En 3.3, le contrôle croit le verdict écrit pour le mauvais témoin. Un agent peut le satisfaire en écrivant « fail » sans rien revoir.
- L’agent peut lire et modifier le mandat et les réglages de son propre essai. Ces essais sont repérés et relus.
- Le réseau n’est pas coupé et le dépôt est public.
- Un rappel à l’arrêt relance aussi un agent qui s’était arrêté sans rien rendre. En 3.3, il peut donc augmenter à la fois le travail rendu et les défauts.
- Les jumeaux, avec 5 essais par bras, ne repèrent qu’une gêne importante.
