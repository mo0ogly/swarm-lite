# Envoyer une seule fois, même après une coupure

[English](VERIFIED-SEND.en.md)

**Le problème.** Un agent envoie une commande, puis la session s'arrête avant le reçu. À la reprise, il ne sait pas si la commande est arrivée. S'il la renvoie, elle peut partir deux fois.

**Ce que fait la commande.** `python -m swarm_lite.verified_send` interroge le destinataire avant d'envoyer. Dans le doute, elle suspend l'opération et n'envoie rien. Elle est facultative : rien dans Swarm-Lite ne l'appelle.

```mermaid
flowchart TD
    A["Opération déjà autorisée"] --> B["Interroger le destinataire"]
    B -->|"Un reçu"| C["Garder le reçu, ne rien envoyer"]
    B -->|"Muet, illisible ou plusieurs reçus"| S["Suspendre"]
    B -->|"Rien reçu"| D{"Une tentative déjà faite<br/>par cette commande ?"}
    D -->|"Non"| F["Interroger encore"]
    D -->|"Oui"| E["Demander au destinataire<br/>de fermer les anciennes"]
    E -->|"Fermées"| F
    E -->|"Impossible ou incertain"| S
    F -->|"Un reçu"| C
    F -->|"Toujours rien"| G["Noter la tentative, envoyer une fois"]
    G --> H["Interroger pour confirmer"]
    H -->|"Un reçu"| C
    H -->|"Autre réponse"| S
```

**Pourquoi « rien reçu » ne suffit pas.** La première commande peut être encore en route. Seul le destinataire peut la refuser quand elle arrivera. S'il ne sait pas le faire, l'opération reste suspendue et une personne décide.

## Mise en place

L'opérateur écrit un fichier de configuration, par exemple `envoi.json` :

```json
{"schema": 1, "journal": "envois.sqlite3", "seconds": 60,
 "lookup": ["./demander.sh", "{operation}"],
 "send": ["./envoyer.sh", "{operation}", "{attempt}"],
 "close": ["./fermer.sh", "{operation}", "{attempt}"]}
```

| Champ | Rôle |
|---|---|
| `lookup` | Affiche la liste JSON des références que le destinataire détient pour cette opération : `[]` s'il n'a rien, `null` s'il ne sait pas |
| `send` | Envoie l'opération une fois, avec son numéro de tentative. Ce qu'il affiche est ignoré |
| `close` | Fait refuser par le destinataire, pour cette opération, toute tentative dont le numéro ne dépasse pas celui-ci, puis affiche `true`. `null` si le destinataire ne sait pas le faire : `send` peut alors omettre le numéro |
| `seconds` | Temps laissé à chaque programme. Passé ce délai, le résultat d'un envoi est inconnu |
| `journal` | Fichier SQLite des tentatives et des reçus, dans le dossier de la configuration |

Les programmes sont lancés sans shell, dans le dossier de la configuration. `{operation}` y est remplacé par l'identifiant, `{attempt}` par le numéro de tentative, à partir de 1.

```sh
python -m swarm_lite.verified_send init envoi.json
python -m swarm_lite.verified_send run envoi.json CMD-42
```

`init` crée le journal une seule fois. Un journal absent est une erreur, jamais un journal vide : sinon les anciennes tentatives seraient oubliées.

**Donner cette commande à l'agent à la place du programme d'envoi.** Un agent qui peut lancer le programme lui-même contourne le contrôle.

## Deux appels en même temps, ou un appel interrompu

- Deux appels n'obtiennent jamais le même numéro. Pour un même numéro, un seul envoie, l'autre est suspendu.
- **Deux programmes d'envoi peuvent quand même démarrer, avec des numéros successifs.** Exemple : un premier appel a noté la tentative 1 sans l'avoir encore envoyée ; un second ferme la 1, puis envoie la 2. La 1 peut partir ensuite. **C'est le destinataire qui l'arrête**, en refusant le numéro fermé. Sans ce refus, il y a deux effets.
- Le numéro est donc obligatoire dans `send` et `close`. Seul `"close": null` permet de l'omettre : après une tentative sans effet visible, aucun autre envoi n'a alors lieu.
- Une tentative notée puis interrompue compte comme envoyée. Le journal ne peut pas savoir si le programme avait démarré.

## Réponses

| Code de sortie | Sens | Que faire |
|---|---|---|
| 0 | Effet confirmé. `reference` donne le reçu, `sent` dit si cet appel a envoyé. S'il n'a rien envoyé, `note` le dit en clair, en anglais | Continuer, et dire que la commande était déjà reçue quand `sent` vaut `false` |
| 3 | Suspendu. `reason` dit pourquoi, `cause` nomme le programme en échec, `sent` dit si cet appel a tenté un envoi | Ne pas renvoyer autrement. Rappeler la commande quand le destinataire répond, ou demander à une personne |
| 2 | Usage, configuration ou journal invalide. Rien n'est envoyé | Corriger |

## Limites

- La commande ne donne aucun droit : l'opération doit déjà être autorisée.
- Elle croit les programmes de l'opérateur. Un destinataire qui répond `true` à `close`, puis accepte quand même un numéro fermé, peut causer deux effets.
- Un journal remplacé ou restauré depuis une copie paraît valide, mais il a oublié des tentatives. Si sa continuité est incertaine, ne pas lancer la commande : une personne vérifie d'abord chez le destinataire.
- Tous les envois doivent passer par elle. Sans tentative dans son journal, elle considère qu'il n'y en a pas eu.
- L'agent a souvent les mêmes droits que la commande : il pourrait modifier la configuration ou le journal. Ce n'est pas un bac à sable.
- Ce n'est pas une garantie d'effet unique.
- **Mesurée sur un seul cas fictif, avec un seul modèle** ([120 essais](../campaigns/results/swarm-lite-verified-send-replay/RAPPORT-P0-02-COMMANDE.md), gpt-oss-120b) : 0 second envoi sur 40, contre 19 sur 20 sans rien. Le destinataire du banc est idéal. Six comptes rendus sur 40 disaient « envoyée » alors que `sent` valait `false` : lire la réponse, pas seulement `confirmed`.

## Pourquoi cette commande

Dans [notre comparaison sur la reprise](../campaigns/results/swarm-lite-p002-reprise-compare/RAPPORT-P0-02-REPRISE-COMPARAISON.md), les rappels seuls de Swarm-Lite n'ont pas empêché le second envoi : 19 fois sur 20, contre 17 sur 20 sans rien, sur un cas et avec un modèle. Les rappels arrivaient en fin de tour, après l'envoi. Certains agents avaient même interrogé le destinataire avant de renvoyer. La garde qui a arrêté le défaut dans cette étude était un outil du banc, pas une fonction de Swarm-Lite.

Le même contrôle existe comme fonction Python : [`reconcile`](../swarm_lite/recovery.py). L'appelant doit fournir `settled`, qui dit si une ancienne tentative peut encore aboutir.
