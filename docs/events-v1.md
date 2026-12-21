# Contrat JSONL v1

[English](events-v1.en.md)

Un objet JSON par ligne, en UTF-8 ; aucune ligne vide. Champs obligatoires et exclusifs :

- `schema` : entier 1, non booléen.
- `id`, `task` : identifiants opaques, 1–64 caractères ASCII parmi lettres, chiffres, point, tiret, soulignement ; premier caractère alphanumérique.
- `revision` : entier positif, au plus 2³¹ − 1.
- `kind` : `event_accepted`, `decision_recorded`, `action_observed`, `effect_confirmed`.
- `parent` : null sur `event_accepted`, sinon identifiant d’une ligne précédente du type immédiatement précédent, même tâche/révision.

Maximum : 10 000 lignes de 16 384 octets (terminateur compris). Le contenu ne doit contenir ni nom réel, ni ordre à exécuter, ni données métier ou personnelles. Un ID identique avec les mêmes champs est compté comme répétition ; un même ID avec des champs différents est refusé. Deux identifiants distincts ne sont jamais fusionnés. L’ordre de lecture est un ordre de déclaration, pas une preuve temporelle. La preuve d’une branche ne peut pas être utilisée pour une autre. S’il existe plusieurs branches, la synthèse est indéterminée : examiner séparément les relations entre les événements.

Le mot `effect_confirmed` décrit l’affirmation de la source, pas une vérification par la CLI. Aucune signature, attestation ou authentification du producteur n’est vérifiée. Le code 0 indique seulement que la trace est structurellement valide. Une absence de preuve ne vaut ni rejet métier ni ordre de relance. Le code 2 signale une entrée invalide, illisible ou indisponible, sans résultat partiel.

Le lecteur CLI ne contacte pas de réseau et n’écrit pas de journal. Fournir un fichier local ordinaire, stable et sous votre contrôle, ou passer par l’entrée standard. Ne pas utiliser de volume réseau ni de répertoire modifiable par un tiers non fiable. La CLI n’est pas une isolation de stockage ou un mécanisme de preuve d’intégrité.

`validate` renvoie `valid`, `unique_events` et `duplicates_input`. `summarize` renvoie la `task` et la `revision` demandées, `state` (type d’événement ou `unknown`), `unknown_reason` (`null`, `no_events` ou `multiple_branches`), les compteurs par type (`counts`), `duplicates_input` pour l’entrée entière et `meaning: declared_records_only_not_independent_verification`.

Éviter tout secret dans les arguments CLI : le parseur peut réafficher un argument invalide dans les diagnostics. Les erreurs de validation des enregistrements ne recopient pas le contenu JSONL.
