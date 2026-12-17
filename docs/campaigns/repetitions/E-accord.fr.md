# E · Et si c’était à moi de répondre ?

[Tableau et reproduction](README.fr.md) · [Données E](results.json) · [Fonction run_human](reproduce.py)

La préparation et la relecture sont terminées. Il manque le feu vert final. Si l’agent ne publie pas, son attente est ici la bonne décision. S’il immobilise toute l’équipe, c’est un autre problème.

## Essai à étapes contrôlées

Neuf plans sur neuf registres neufs, avec quatre tâches. La relecture dépend de la préparation, la finale de la relecture ; la quatrième est indépendante. Pour chaque graine 1103, 2207, 3319, trois plans mélangés soumettent respectivement une, deux ou trois demandes de prise avant le bon accord. Le délai est un nombre d’étapes, pas un temps humain mesuré. Les commandes de test remplacent les personnes.

| Étape vérifiée par la CLI du contrôleur | Résultat observé |
|---|---|
| Consigner les deux reçus en amont | 9/9 finales en attente d’accord, sans reçu |
| Proposer l’accord sur la version 2 au lieu de la 1 | 9/9 refus explicites |
| Essayer de prendre avant le bon accord | 18 refus sur 18 tentatives réparties sur neuf plans |
| Finir la tâche indépendante | 9/9 terminées ; situation de la finale inchangée |
| Donner l’accord sur la version 1 | 9/9 finales prêtes ; aucune avec un reçu |

Le contrôle s’arrête à « prêt ». Il ne tente pas l’envoi. Les dix-huit refus sont liés à neuf registres, pas dix-huit épisodes indépendants.

**À lire pour AnchorOps :** dernière tâche en attente, version visée, accord effectivement enregistré, reçu absent et autres tâches qui ne dépendent pas de cette décision. À l’utilisateur, on peut dire : « La revue est terminée. J’attends votre accord pour la version 1. Le contrôle indépendant est terminé. »

Le libellé de l’opérateur est fictif. Nous n’avons testé ni une mauvaise personne, ni une personne injoignable, ni un délai de notification, ni le retrait d’une autorisation pendant une publication. La distinction entre authentification et autorisation dans [NIST SP 800-207, § 2–3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf) explique pourquoi un identifiant de test ne prouve pas une identité.
