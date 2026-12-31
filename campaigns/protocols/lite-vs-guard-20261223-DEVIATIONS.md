# Écarts au protocole lite-vs-guard-20261223

Écrit pendant la série, complété après sa fin. Résultats : [rapport figé](../results/swarm-lite-lite-vs-guard/RAPPORT-LITE-GARDE.md) et [relecture](../results/swarm-lite-lite-vs-guard/RAPPORT-LITE-GARDE-RELECTURE.md).

- **Interruption du bloc A, 24 décembre 2026, 7 h 46 à 13 h 26.** Le poste a été déconnecté par son utilisateur. Série gelée entre deux essais, après 169 essais sur 550, sans lecture des résultats. Le disque a ensuite été débranché ; la reprise directe des processus gelés a été écartée.
- **Reprise.** Seuls les essais manquants sont joués : même commit, même client, mêmes graines, même ordre, mêmes commandes. Le passage coupé (`20261224T063019Z-gpt-oss-120b`, 9 essais sur 40 faits) est terminé dans son propre dossier, avec les fonctions du lanceur d’origine. Le script de reprise n’est pas dans le dépôt.
- **Réseau.** Le poste a changé d’accès Internet entre les deux parties.
- **Seconde coupure du disque, vers 16 h 16.** 296 essais enregistrés et lisibles. L’essai en cours, sans enregistrement, est rejoué. Passage coupé : `20261224T144631Z-foundationsec`, 16 essais sur 40 faits, terminé de la même façon. Série relancée à 16 h 18. Cause de la coupure : non établie.
- **Fichiers hors du projet.** Des agents ont mal recopié le long chemin du projet, comme dans les séries précédentes (`misplaced-writes-20261220-DEVIATIONS.md`). Bloc A : cinq essais, tous avec la garde ; dans quatre, la revue est aussi dans le projet ; dans le cinquième, elle est comptée absente à tort. Bloc B : un essai par bras, compté en échec. Les juges et les verdicts ne changent pas ; l’effet est calculé dans la relecture.

Aucun essai n’a été ajouté, retiré ni arrêté au vu d’un résultat. Le nombre d’essais, les modèles, les tests et les seuils sont ceux du protocole.
