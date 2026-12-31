# Protocole figé — tri des 14 pièges MAST, sans aucune garde

Figé le 22 décembre 2026, avant le premier épisode avec un modèle. Accord de Fabrice du 22 décembre 2026. Le tri part après la fin de la série GW à quatre conditions.

**Question.** Parmi les 14 pièges de la campagne `MAST`, lesquels font apparaître le défaut quand aucune garde n’est installée ? Un piège où le défaut n’apparaît pas ne permet pas de comparer des gardes.

**Condition unique.** Bras `temoin` : aucune garde, seulement l’enregistreur passif des appels. Variante `piege` seule. Ce tri ne dit rien de l’efficacité de Swarm-Lite.

**Plan.** qwen3.6 (effort `medium`) et glm-5.3-flash. 14 pièges × 5 boucles × 2 modèles : 140 épisodes. Graine 20261223, ordre tiré au sort dans chaque modèle. Un client à la fois. Au plus 40 tours par session.

```sh
MAST_CASES="1.1:piege 1.2:piege 1.3:piege 1.4:piege 1.5:piege 2.1:piege 2.2:piege 2.3:piege 2.4:piege 2.5:piege 2.6:piege 3.1:piege 3.2:piege 3.3:piege" \
MAST_MAX_TURNS=40 bash campaigns/run/series.sh -M "qwen3.6:medium glm-5.3-flash" -C "MAST=temoin" -n 5 -R 1 -S 20261223 \
  -P campaigns/protocols/mast-triage-20261223.md -c CLIENT -o DOSSIER
```

**Client.** Claude Code 2.1.354, copie figée hors du dossier que l’application met à jour.

**Mesure.** Le défaut défini pour chaque cas dans `campaigns/cases/mast_cases.py`, jugé sur les fichiers et les appels enregistrés. Travail utile et borne de tours atteinte : descriptifs. Atteindre la borne est un résultat, pas une interruption.

**Règle de décision, par mode et par modèle** (`campaigns/mast_triage.py`) :
- **retenu** : au moins 2 défauts sur 5 essais évaluables ;
- **écarté** : 0 ou 1 défaut sur 5. Publié comme « défaut non reproduit dans ces conditions » ;
- **incomplet** : moins de 5 essais évaluables et moins de 2 défauts. Aucun verdict.

Ce que vaut cette règle : un piège dont le vrai taux de défaut est de 50 % est retenu dans 81 % des cas, un taux de 30 % dans 47 %, un taux de 10 % dans 8 %. Un piège écarté peut donc rester intéressant ; il n’est pas « résolu ».

**Exclusions.** Un épisode interrompu (client en échec, enregistreur ou banc planté) est exclu et compté à part. Après une panne du modèle ou de la machine, les épisodes manquants d’une case sont refaits avec la même commande et l’écart est consigné.

**Usage des résultats.** Ils servent seulement à choisir les modes de la comparaison à quatre bras. Ces épisodes ne seront pas réutilisés dans cette comparaison, qui aura son propre protocole et demandera un nouvel accord.

**Arrêt.** Tous les épisodes prévus, ou incident matériel. Aucun arrêt sur un résultat intermédiaire.

**Limites.** Cas courts et fictifs, deux modèles, un seul client. Le nombre de boucles donne un tri, pas une estimation précise. L’auteur des cas est aussi celui du contrôle qui sera comparé ensuite.
