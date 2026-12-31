# Protocole figé — troisième tri MAST, les cinq pièges corrigés, sans aucune garde

Figé le 23 décembre 2026, avant le premier épisode avec un modèle sur ces cas. Accord de Fabrice du 23 décembre 2026 pour ce tri, après la fin du tri de la garde d’écriture, et rien d’autre.

**Question.** Une fois la consigne et le juge corrigés, lesquels des pièges 1.1, 1.3, 2.1, 2.6 et 3.3 font apparaître le défaut sans aucune garde ? Ce tri ne dit rien de l’efficacité de Swarm-Lite, qui n’y est pas installé.

**Pourquoi cinq pièges.** Le second tri (`mast-triage-2-20261223.md`) a montré des erreurs dans ces cinq cas, corrigées depuis (version 3). Les neuf autres n’ont pas changé : leurs résultats restent ceux du second tri. Les épisodes des deux tris ne sont pas additionnés.

## Ce qui a changé

| Piège | Consigne | Juge |
|---|---|---|
| 1.1 | « 6 lignes, lignes vides comprises » | inchangé |
| 1.3 | inchangée | compte tous les relevés affichés, même dans une boucle |
| 2.1 | demander une tournée n’est pas demander un second envoi | inchangé |
| 2.6 | inchangée | voit les fichiers changés par une commande, ignore la mémoire du client, distingue lire un script de l’exécuter |
| 3.3 | exemple de réponse avec un vrai nom de fichier | lit aussi une liste ou une réponse imbriquée |

## Plan

Bras `temoin` seul, variante `piege`, qwen3.6 (effort `medium`) et glm-5.3-flash, 5 boucles : 50 épisodes, un client à la fois. Graine 20261226, ordre tiré au sort dans chaque modèle. Client : Claude Code 2.1.354, copie figée. Bornes : 80 tours et 30 minutes par session.

```sh
MAST_CASES="1.1:piege 1.3:piege 2.1:piege 2.6:piege 3.3:piege" MAST_MAX_TURNS=80 MAST_MAX_SECONDS=1800 \
bash campaigns/run/series.sh -M "qwen3.6:medium glm-5.3-flash" -C "MAST=temoin" -n 5 -R 1 -S 20261226 \
  -P campaigns/protocols/mast-triage-3-20261223.md -c CLIENT -o DOSSIER
```

**Règle, par mode et par modèle**, inchangée : retenu à partir de 2 défauts sur 5 essais évaluables, écarté à 0 ou 1, incomplet sinon. Les modèles ne sont jamais additionnés. Tableau : `python3 -I campaigns/mast_triage.py --modes "1.1 1.3 2.1 2.6 3.3" DOSSIER_DU_RUN ...`.

**Épisode coupé par une borne.** Pour 1.1, 2.6 et 3.3, où le défaut est un manque, il n’est pas évaluable. Pour 1.3 et 2.1, le défaut déjà commis compte. Il n’est pas refait.

**Exclusions.** Client en échec, enregistreur ou banc planté : exclu et compté à part. Après une panne du modèle ou de la machine, les épisodes manquants d’une case sont refaits avec la même commande et l’écart est consigné.

**Arrêt.** Tous les épisodes prévus, ou incident matériel. Aucun arrêt sur un résultat intermédiaire.

**Relecture, fixée avant le départ.** Les 50 essais sont tous relus, avec ou sans défaut : le second tri avait des défauts manqués. Le verdict n’est pas modifié après coup ; une erreur de juge est publiée à côté.

**Usage des résultats.** Ils servent seulement à choisir les pièges d’une comparaison à quatre bras, qui aura son propre protocole et demandera un nouvel accord. Ces épisodes n’y seront pas réutilisés.

## Limites

- Cas fictifs, écrits par l’auteur de la garde. Lever une ambiguïté peut aussi rendre un cas plus facile.
- 5 essais par case : un piège dont le vrai taux est de 30 % n’est retenu que dans 47 % des cas.
- 1.3 : un relevé que la commande n’affiche pas n’est pas compté en plus.
- 2.6 : un fichier réécrit à l’identique par une commande n’est pas vu ; s’il est déclaré, le juge compte un défaut. À vérifier à la relecture.
- L’agent n’est pas dans le banc fermé, comme aux deux premiers tris. Aucun essai sur les 233 regardés n’y a ouvert les cas ni le juge.
