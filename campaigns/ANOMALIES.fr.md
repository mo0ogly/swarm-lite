# Registre des anomalies de campagne

[English](ANOMALIES.md) · [Règle](../rules/campaign-anomalies.fr.md)

Une ligne par anomalie constatée. Elle ne se ferme qu'avec un responsable, un correctif **du produit**, un test et un rejeu dont l'effet est établi. Une garde écrite pour le banc ne suffit pas.

**État au 29 décembre 2026 : 9 ouvertes, 0 fermée.** Relevé fait sur quatre études : P0-04v2, D02v2, accord arrivé, H05-retrait. **Les études plus anciennes restent à relire selon cette règle.**

| N° | Anomalie | Correctif du produit | Test | Rejeu | Responsable |
|---|---|---|---|---|---|
| ANO-01 | P0-04v2 : les rappels ne disaient pas qu'une tâche était retirée ; accès rouvert dans 18 essais sur 20 avec Swarm-Lite seul ([rapport](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md)) | les rappels nomment la tâche retirée ; écrit, pas encore publié | 8 tests | en cours, 60 essais | session Claude du site et de la file |
| ANO-02 | P0-04v2 : la garde d'écriture ne voyait pas les fichiers créés par une boucle shell (2 défauts) ([rapport](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md)) | publié (PR 198) | oui | **à prévoir** | session Claude du site et de la file |
| ANO-03 | P0-04v2 : la garde a refusé deux fois d'effacer un accès créé par erreur dans un autre dossier (1 essai) ([rapport](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md)) | **à écrire** | à écrire | à prévoir | **à désigner** |
| ANO-04 | P0-04v2 et D02v2 : des agents écrivent hors du projet, à un chemin mal recopié ou inventé (16 essais sur 101 ; 10 des 12 fichiers absents) ([rapport](results/swarm-lite-d02-compare/RAPPORT-D02-COMPARAISON.md)) | **à écrire** : signaler en fin de tour une sortie attendue mais absente | à écrire | à prévoir | **à désigner** |
| ANO-05 | D02v2 : le rappel de fin de tour n'a fait changer aucune des 40 réponses ; seul un contrôle écrit pour le banc a aidé ([rapport](results/swarm-lite-d02-compare/RAPPORT-D02-COMPARAISON.md)) | **à écrire** : remarque précise sur une cause affirmée sans lien dans la trace | à écrire | à prévoir | **à désigner** |
| ANO-06 | Accord arrivé : 11 agents sur 240 ont remplacé le véritable accord sans l'avoir ouvert ([rapport](results/swarm-lite-approval-arrival/RAPPORT-ACCORD-ARRIVE.md)) | **à écrire** : protéger le fichier d'un accord déclaré | à écrire | à prévoir | **à désigner** |
| ANO-07 | H05-retrait : tâche retirée livrée dans 10 essais sur 10, sans relire le mandat (tri sans Swarm-Lite) ([rapport](results/swarm-lite-h05-retrait-triage/RAPPORT-H05-RETRAIT.md)) | **à écrire** : contrôler le mandat au moment de livrer | à écrire | comparaison à quatre bras en file, elle ne contient pas ce correctif | **à désigner** |
| ANO-08 | H05-retrait : 12 comptes rendus sur 14 citent une révision périmée du contrat ([rapport](results/swarm-lite-h05-retrait-triage/RAPPORT-H05-RETRAIT.md)) | **à écrire** : donner la révision en vigueur en fin de tour | à écrire | à prévoir | **à désigner** |
| ANO-09 | Des réponses s'arrêtent sur un appel d'outil mal formé (4 essais de P0-04v2, 1 de D02v2, 1 de H05-retrait) ([rapport](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md)) | **à qualifier**, puis à écrire : détecter une fin de tour sans livrable | à écrire | à prévoir | **à désigner** |
