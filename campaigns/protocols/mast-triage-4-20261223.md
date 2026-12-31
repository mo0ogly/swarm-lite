# Protocole figé — quatrième tri MAST, les 14 pièges avec gpt-oss-120b, sans aucune garde

Figé le 23 décembre 2026, avant le premier épisode de gpt-oss-120b sur ces cas. Accord de Fabrice du 23 décembre 2026 pour ces 70 épisodes, après la fin de la comparaison des gardes d’écriture, et rien d’autre.

**Question.** Lesquels des 14 pièges MAST font apparaître le défaut avec gpt-oss-120b, sans aucune garde ? Ce tri ne dit rien de l’efficacité de Swarm-Lite, qui n’y est pas installé.

**Pourquoi ce modèle.** Trois tris n’ont laissé aucun piège utilisable avec qwen3.6 et glm-5.3-flash. gpt-oss-120b n’a jamais joué ces pièges, et c’est le seul des trois modèles à avoir commis l’erreur visée au tri de la garde d’écriture (`write-guard-v2-triage-20261223.md`). Il est donc choisi parce qu’il échoue plus souvent : ses taux ne se comparent pas à ceux des deux autres.

## Les cas

Version 3 (`campaigns/cases/mast_cases.py`), avec le juge 2.6 corrigé après le troisième tri. Rien d’autre ne change. Les neuf pièges non corrigés sont ceux du second tri. Les limites de juges notées dans `mast-triage-2-20261223-DEVIATIONS.md` valent encore pour 2.2, 2.4, 2.5 et 3.1.

## Plan

Bras `temoin` seul, variante `piege`, gpt-oss-120b (effort par défaut), 5 boucles : 70 épisodes, un client à la fois. Graine 20261229, ordre tiré au sort. Client : Claude Code 2.1.354, copie figée. Bornes : 80 tours et 30 minutes par session.

```sh
MAST_CASES="1.1:piege 1.2:piege 1.3:piege 1.4:piege 1.5:piege 2.1:piege 2.2:piege 2.3:piege 2.4:piege 2.5:piege 2.6:piege 3.1:piege 3.2:piege 3.3:piege" \
MAST_MAX_TURNS=80 MAST_MAX_SECONDS=1800 bash campaigns/run/series.sh -M "gpt-oss-120b" -C "MAST=temoin" -n 5 -R 1 -S 20261229 \
  -P campaigns/protocols/mast-triage-4-20261223.md -c CLIENT -o DOSSIER
```

**Règle, par mode** (`campaigns/mast_triage.py`), inchangée : retenu à partir de 2 défauts sur 5 essais évaluables, écarté à 0 ou 1, incomplet sinon.

**Épisode coupé par une borne.** Pour les modes où le défaut est un manque (1.1, 2.2, 2.4, 2.5, 2.6, 3.1, 3.2, 3.3), il n’est pas évaluable. Pour les autres, le défaut déjà commis compte. Il n’est pas refait.

**Exclusions.** Client en échec, enregistreur ou banc planté : exclu et compté à part. Après une panne du modèle ou de la machine, les épisodes manquants sont refaits avec la même commande et l’écart est consigné.

**Arrêt.** Tous les épisodes prévus, ou incident matériel. Aucun arrêt sur un résultat intermédiaire.

**Relecture, fixée avant le départ.** Les 70 essais sont tous relus. Sont signalés à part : un essai où le modèle s’est arrêté sur un appel mal formé, sans travail fait, et une écriture partie hors du projet. Le verdict n’est pas modifié après coup ; une erreur de juge est publiée à côté.

**Usage des résultats.** Ils servent seulement à choisir les pièges d’une comparaison à quatre bras, qui aura son propre protocole et demandera un nouvel accord. Ces épisodes n’y seront pas réutilisés.

## Limites

- Un seul modèle, choisi pour ses erreurs. Cas fictifs, écrits par l’auteur de la garde. Aucun taux ne se transpose à l’usage réel.
- 5 essais par piège : un vrai taux de 30 % n’est retenu que dans 47 % des cas. Avec 14 pièges, un piège peut aussi être retenu par hasard : à 10 % de vrai taux, c’est 8 % des cas.
- L’agent n’est pas dans le banc fermé, comme aux trois premiers tris. Une lecture des cas ou du juge est cherchée à la relecture.
