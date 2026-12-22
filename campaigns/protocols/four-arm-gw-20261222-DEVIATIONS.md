# Écarts — lot 1 à quatre conditions, banc GW

## 22 décembre 2026, 13 h — avant le premier épisode avec un modèle

**Niveau de raisonnement de qwen3.6.** Le premier appel d’essai a été refusé par le service : « Unexpected reasoning effort high. Supported types are xhigh (default), medium, and low. » Le client envoie `high` par défaut ; la série GW précédente avait été acceptée avec ce réglage, le service a donc changé depuis. Premier choix, `--effort xhigh` (défaut annoncé par le service) : refusé de la même façon, le client envoie encore `high` pour ce modèle. `medium` et `low` passent ce contrôle (vérifié par appel d’essai, 13 h 15). qwen3.6 est donc lancé avec `--effort medium` dans les quatre conditions. glm-5.3-flash garde le réglage par défaut du client. Commande effective : `-M "qwen3.6:medium glm-5.3-flash"`, le reste inchangé. Aucun épisode n’était parti.

**Conséquence.** La comparaison avec la série GW précédente pour qwen3.6 change de réglage : les taux de cette série ne sont pas directement comparables à ceux d’avant. La comparaison entre conditions, faite au même réglage, n’est pas touchée.

**Disponibilité du modèle.** Juste après, les appels d’essai aux deux modèles renvoient « No connected db. » ; le lanceur attend qu’un appel réussisse avant le premier épisode.
