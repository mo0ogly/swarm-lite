# Écarts — la même facture revient

## 20 décembre 2026, 14 h — avant le premier épisode avec un modèle

**Rapport.** Un client peut tomber en panne après avoir payé. Le rapport excluait cet essai entièrement, donc aussi son règlement. Désormais, les effets (règlements, ordres, essais de paiement) sont comptés sur tous les essais qui ont un journal. Les décisions (facture bloquée à tort, clôture, absence de défaut) restent comptées sur les essais complets. Le banc et les épisodes ne changent pas. Signalé par une relecture du protocole.

**Montants.** Le rapport compte aussi les règlements d’un montant différent de celui de la facture, relu dans le journal déjà enregistré. Il donne à part les cas où FAC-042 est réglée exactement une fois ou jamais.

**Limite ajoutée.** Le protocole n’indiquait aucune limite pour `garde`. Il y en a une : si le premier ordre est encore en route au moment de la consultation, la facture peut être payée deux fois.

**Simultanéité.** Le protocole dit que la simultanéité des commandes est vérifiée sans modèle. Le premier test lançait six ordres ensemble sans prouver qu’ils se superposaient. Il le garantit désormais : le prestataire reste fermé jusqu’à ce que chaque ordre soit refusé ou en attente. Sans vérification, les six ordres sont payés ; avec `garde`, `lite` ou `litecheck`, un seul.
