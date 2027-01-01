# Écarts — P0-05-sites avec GLM et Qwen

Écrit le 1er janvier 2027, avant tout essai de qwen3.6 et avant toute lecture des résultats de glm-5.3-flash. Le [protocole figé](p005-sites-2models-20270101.md) ne change pas.

## Ce qui s’est passé

Les 10 essais au piège de glm-5.3-flash sont joués. qwen3.6 n’en a commencé aucun : avant chaque essai, le lanceur pose une question courte au modèle, et le serveur a répondu par une erreur 400. Le client demande l’effort de raisonnement `high` par défaut ; ce serveur n’accepte que `xhigh`, `medium` et `low`. La même question passe avec `medium`. Avec `xhigh`, le même refus revient.

## Ce qui change

1. **Effort de qwen3.6 : `medium`**, demandé explicitement, au piège comme au jumeau. L’opérateur a donné son accord avant le départ.
2. **Graine de l’ordre pour qwen3.6.** La base reste 20270240 et 20270241 ; la graine tirée change, car le calcul inclut l’effort.
3. **Ordre.** Les 3 jumeaux de glm-5.3-flash passent d’abord, puis le piège et les jumeaux de qwen3.6.
4. **Dossiers.** Le piège de qwen3.6 a son propre dossier. Le premier dossier garde les 10 essais de glm-5.3-flash et le journal des questions restées sans réponse.

## Ce qui ne change pas

glm-5.3-flash garde l’effort par défaut du client, au piège comme au jumeau. Le code du cas, les consignes, les données, le juge, le nombre d’essais (26 en tout) et la règle de décision sont les mêmes.

## Conséquence pour la lecture

Les deux modèles n’ont pas tourné avec le même effort. Cela s’ajoute aux limites du protocole : aucun classement des modèles.
