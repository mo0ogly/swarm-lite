# Contrat JSONL v1

[English](events-v1.en.md)

Un objet JSON par ligne, en UTF-8 ; aucune ligne vide. Champs obligatoires et exclusifs :

- `schema` : entier 1, non booléen.
- `id`, `task` : identifiants opaques, 1–64 caractères ASCII parmi lettres, chiffres, point, tiret, soulignement ; premier caractère alphanumérique.
- `revision` : entier positif, au plus 2³¹ − 1.
- `kind` : `event_accepted`, `decision_recorded`, `action_observed`, `effect_confirmed`.
- `parent` : null sur `event_accepted`, sinon identifiant d’une ligne précédente du type immédiatement précédent, même tâche/révision.

Maximum : 10 000 lignes de 16 384 octets (terminateur compris). Le contenu ne doit contenir ni nom réel, ni ordre à exécuter, ni données métier ou personnelles. Un ID identique avec les mêmes champs est compté comme répétition ; un même ID avec des champs différents est refusé. Deux identifiants distincts ne sont jamais fusionnés. L’ordre de lecture est un ordre de déclaration, pas une preuve temporelle. Une branche sans effet ne peut pas emprunter la preuve d’une autre branche. Plusieurs branches = synthèse indéterminée ; inspecter les relations hors outil.

Le mot `effect_confirmed` décrit l’affirmation de la source, pas une vérification par la CLI. Aucune signature, attestation ou authentification du producteur n’est vérifiée. Le code 0 indique seulement une trace structurellement valide ; une absence de preuve ne devient pas un rejet métier ou un ordre de relance. Le code 2 signale une entrée invalide, illisible ou indisponible ; aucun résultat partiel n’est produit. Les erreurs ne recopient pas l’entrée.

Le lecteur CLI ne contacte pas de réseau et n’écrit pas de journal. Fournir un fichier local contrôlé et stable ou stdin ; ne pas lui confier un répertoire non fiable modifiable par un tiers, ni un volume réseau. La CLI n’est pas une isolation de stockage ou un mécanisme de preuve d’intégrité.

`validate` renvoie `valid`, `unique_events` et `duplicates_input`. `summarize` renvoie la `task` et la `revision` demandées, `state` (type d’événement ou `unknown`), `unknown_reason` (`null`, `no_events` ou `multiple_branches`), les compteurs par type (`counts`), `duplicates_input` pour l’entrée entière et `meaning: declared_records_only_not_independent_verification`.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  I["Fichier local ou stdin"] --> V{"Toutes les lignes respectent le contrat ?"}
  V -->|Non| X["Code 2 : aucun résultat partiel"]
  V -->|Oui| S["summarize<br/>garde la tâche et la révision demandées"]
  S --> N{"Combien de fins de branche ?"}
  N -->|Aucune| Z["unknown<br/>motif no_events"]
  N -->|Une seule| K["state = type du dernier événement<br/>déclaration, pas preuve d’un effet"]
  N -->|Plusieurs| M["unknown<br/>motif multiple_branches"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class I,S base
  class V,N choix
  class K bien
  class X refus
  class Z,M attente
```

Éviter tout secret dans les arguments CLI : le parseur peut réafficher un argument invalide dans les diagnostics. Les erreurs de validation des enregistrements ne recopient pas le contenu JSONL.
