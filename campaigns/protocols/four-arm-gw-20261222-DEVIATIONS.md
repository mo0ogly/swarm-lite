# Écarts — lot 1 à quatre conditions, banc GW

## 22 décembre 2026, 13 h 10 — avant le premier épisode avec un modèle

**Niveau de raisonnement de qwen3.6.** Le premier appel d’essai a été refusé par le service : « Unexpected reasoning effort high. Supported types are xhigh (default), medium, and low. » Le client envoie `high` par défaut ; la série GW précédente avait été acceptée avec ce réglage, le service a donc changé depuis. qwen3.6 est lancé avec `--effort xhigh`, le défaut annoncé par le service, dans les quatre conditions. glm-5.3-flash garde le réglage par défaut du client. Commande effective : `-M "qwen3.6:xhigh glm-5.3-flash"`, le reste inchangé.

**Conséquence.** La comparaison avec la série GW précédente pour qwen3.6 change de réglage : les taux de cette série ne sont pas directement comparables à ceux d’avant. La comparaison entre conditions, faite au même réglage, n’est pas touchée.

**Disponibilité du modèle.** Juste après, les appels d’essai aux deux modèles renvoient « No connected db. » ; le lanceur attend qu’un appel réussisse avant le premier épisode.
