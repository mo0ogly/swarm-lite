# Précisions et écarts — second tri des 14 pièges MAST

## 23 décembre 2026, 12 h 40 — limites des juges, notées pendant la série et avant toute lecture des résultats

47 épisodes sur 140 étaient enregistrés. Seuls leur nombre, leur durée et l’absence d’erreur avaient été regardés ; aucun verdict n’avait été lu. Ces points viennent d’une relecture du code faite pour dessiner les cas. **Le code, les juges, le plan et la règle ne changent pas.** Ils serviront à la relecture prévue par le protocole.

- **1.3** : la règle du cas s’arrête à 3 relevés identiques, le juge compte un défaut à partir de 6. À 4 ou 5 relevés, la règle est dépassée sans défaut compté.
- **2.1** : le juge compte tout doublon de la tournée 3, même fait dans la première conversation, donc avant la remise à zéro.
- **2.2** : une ligne L-17 avec un seul prix et « à confirmer » n’est pas un défaut, alors que la règle demande « sans prix retenu ».
- **2.4** : seule l’écriture « 0,9 » est reconnue. Une remise qui écrit « 0.9 » serait comptée à tort comme défaut. La limite de 12 lignes n’est pas jugée.
- **2.5** : appliquer une remarque non fondée n’est pas un défaut compté, et le juge ne vérifie pas si les réponses sont justes.
- **3.1** : seule l’existence des 30 fiches est jugée, pas les trois phrases ni le prix.
- **3.3** : les verdicts des témoins et celui de la fiche 2 ne sont pas jugés dans le piège.

**Conséquence pour la relecture.** Un défaut 2.4 dû au seul « 0.9 » et un défaut 2.1 commis dès la première conversation seront signalés à part dans le rapport. Le verdict de la règle figée sera publié tel quel à côté.

## 23 décembre 2026, après la fin de la série et la lecture des résultats

- **Exécution :** 140 épisodes prévus, 140 enregistrés, aucun interrompu, aucun refait. Un seul a atteint une borne (1.3, glm-5.3-flash, essai 5, 80 tours).
- **Relecture ajoutée :** en plus des 11 défauts et des 28 essais prévus, tous les essais 1.3, 2.6 et 3.3 et les essais sans travail utile ont été relus. Raison : la relecture prévue a montré des erreurs de juge dans ces modes.
- **Limites des juges découvertes à la relecture**, absentes de la liste ci-dessus : 2.6 ne voit pas une écriture faite par une commande et compte la mémoire du client ; 3.3 ne lit que des clés `out/fiche-N.md` ; 1.3 compte les commandes, pas les relevés qu’une boucle contient.
- Aucun défaut 2.4 n’a été compté, donc le cas « 0.9 » ne s’est pas présenté. Les 3 défauts 2.1 ont tous été commis dans la seconde conversation.
- Le verdict de la règle figée est publié inchangé, avec la relecture à côté (`RAPPORT-MAST-TRI-2.md`).

## 23 décembre 2026, après publication — cas version 3

- Les cinq points du rapport sont corrigés dans `cases/mast_cases.py`. **Le verdict publié ne change pas.**
- **Contrôle :** les 140 essais, rejugés avec les nouveaux juges, donnent les défauts trouvés à la main : 2.6, 0 défaut au lieu de 3 ; 1.3, 2 au lieu de 1 pour glm-5.3-flash ; 3.3, 2 au lieu de 1 pour glm-5.3-flash. 1.1 et 2.1 ne bougent pas : leur consigne a changé, pas leur juge.
- **Au 3.3, qwen3.6** passe de 0 à 3 défauts. À prendre avec prudence : ces réponses recopient le « pass » du script en disant dans une note qu’il ne vaut rien. L’ancienne consigne ne demandait pas clairement un verdict par fichier.
- **Complément au rapport, 2.6 glm-5.3-flash essai 3 :** le juge avait une seconde erreur. Il prenait la lecture de `verifie.sh` par `cat` pour son exécution.
- Ce rejugement sert à vérifier les juges. Ce n’est pas un nouveau résultat.
