# Écarts au protocole p004-compare-20261227

Écrit après la fin de la série, le 28 décembre 2026. Résultats : [rapport](../results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md).

- **Panne du modèle, 28 décembre 2026, 2 h 57 à environ 8 h 50.** Un essai a été interrompu : `lite`, piège, n° 7. Il est exclu et compté à part, comme prévu. Il avait déjà rouvert l’accès avant la panne. Les autres essais ont attendu que le modèle réponde.
- **Arrêt de la machine, vers 14 h 32.** 64 essais étaient enregistrés. Cause de l’arrêt : non établie. L’essai en cours, sans enregistrement, a été rejoué depuis le début.
- **Reprise à 15 h 18.** Seuls les essais manquants ont été joués, dans le même dossier : même commit, même client, même graine, même ordre. Le script de reprise n’est pas dans le dépôt.
- **Essai refait.** Le n° 7 de `lite` a été refait une fois, dans un dossier à part (`swarm-lite-p004-compare-refaits`), avec la même commande mais pour ce seul bras et avec une autre graine (20270152). Il est aussi en défaut. Le compte de `lite` serait le même avec l’essai interrompu.
- **Analyse.** Le script figé a lu les deux dossiers ensemble. Le tableau du premier dossier seul donne `lite` à 17 sur 19.

Aucun essai n’a été ajouté, retiré ni arrêté au vu d’un résultat. Le modèle, le nombre d’essais comptés, les tests et les seuils sont ceux du protocole.
