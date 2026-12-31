# File des séries d'essais : pause, reprise, redémarrage

[English](SERIES-QUEUE.md) · [Lancer une campagne](USAGE.fr.md)

Pour les longues séries, sous Linux avec systemd. Code : [`series_queue/`](series_queue/). Un seul client tourne à la fois, ou un par voie.

| Besoin | Commande |
|---|---|
| Voir l'état | `python3 -IB ~/.local/share/lite-queue/lite_queue.py status` |
| Mettre en pause | `python3 -IB ~/.local/share/lite-queue/lite_queue.py pause` |
| Contrôler avant la reprise, sans rien changer | `python3 -IB ~/.local/share/lite-queue/lite_queue.py check` |
| Reprendre | `python3 -IB ~/.local/share/lite-queue/lite_queue.py resume` |
| Laisser repartir une série arrêtée sur erreur, après examen | `python3 -IB ~/.local/share/lite-queue/lite_queue.py release NOM` |

## Pause

Aucun nouvel essai ne démarre. L'essai en cours se termine et sa fiche est écrite, puis toutes les séries sont gelées : la suivante ne part pas à la place. Rien n'est tué. Ctrl-C avant la fin remet tout comme avant. La pause tient après un redémarrage, et la commande peut être répétée.

```mermaid
flowchart LR
  A[pause] --> B[les séries en attente sont gelées]
  B --> C[l'essai en cours se termine]
  C --> D[sa série est gelée]
  D --> E{resume : contrôles}
  E -->|un contrôle échoue| D
  E -->|tout est conforme| F[essai suivant]
```

## Reprise

Elle est refusée, sans rien changer, si l'un de ces contrôles échoue :

| Contrôle | Refus si |
|---|---|
| Disque des essais | absent, autre identité ou non inscriptible |
| Place libre | moins que le réglage `min_free_gib` de `queue.json` (par défaut 20 Gio sur ce disque, 10 sur le disque principal) ; la série P0-02 V3 garde en plus son propre seuil |
| Client figé | empreinte différente |
| Copies figées des séries non finies | commit différent ou fichier modifié |
| Fiches | leur nombre a changé depuis la pause |
| Séries | l'une n'est plus gelée, ou une autre tourne |

**Disque débranché pendant une pause.** Les programmes gelés tiennent encore l'ancien montage : les laisser continuer ferait échouer les essais. `resume` les arrête, entre deux essais, puis relance les séries. Ne jamais les dégeler avec `systemctl`.

Après un redémarrage ou un disque débranché, `resume` relance le service, qui ne rejoue que les essais sans fiche. Une série absente de `queue.json` est affichée avec sa commande, à relancer à la main.

## Installer

```sh
mkdir -p ~/.local/share/lite-queue ~/.config/systemd/user
cp campaigns/series_queue/*.py campaigns/series_queue/continue-run.sh ~/.local/share/lite-queue/
cp campaigns/series_queue/queue.example.json ~/.local/share/lite-queue/queue.json   # à remplir
cp campaigns/series_queue/lite-queue.service ~/.config/systemd/user/
systemctl --user enable lite-queue
```

Chaque série tourne dans un service `lite-NOM`. Son lanceur reçoit le commit figé, attend les séries précédentes, et écrit `TAG END …` ou `TAG STOP …` avec la date dans `NOM.log`.

## Deux voies

Deux séries dont le réglage `lane` diffère dans `queue.json` peuvent tourner côte à côte. Dans une même voie, elles se suivent. Une série sans voie est seule : elle attend toutes les précédentes, et les suivantes l'attendent. Après un redémarrage, une série arrêtée sur erreur ne retient que sa propre voie. Les lanceurs doivent attendre de la même façon : la file ne le vérifie pas.

Inscrire une série avant celles qui l'attendent. Sinon, après une coupure, chacune attend l'autre.

Faire tourner deux clients change un protocole qui en prévoit un seul : l'écrire avant le premier essai ([exemple](protocols/two-lanes-20261230-DEVIATIONS.md)).

## À ne pas faire

- Effacer le fichier `hold` à la main : il contient l'état de la pause et les séries resteraient gelées.
- Arrêter ou geler un service pendant un essai : l'essai serait perdu.
- Pour P0-02 V3, créer `PAUSE-P002` : ce fichier arrête la série pour de bon.

Si le terminal est tué pendant `pause`, `resume` refuse : relancer `pause`, puis `resume`.

## Ce qui est vérifié

Onze tests sur de vrais services systemd avec des séries factices, sans modèle. Ils demandent un dossier privé sur un disque monté ; sans lui, ils sont sautés, y compris en intégration continue.

```sh
LQ_TEST_DIR=DOSSIER python3 -B campaigns/test_pause_queue.py
```

**Limites.** Le redémarrage et le débranchement du disque sont simulés. Le gel de P0-02 V3 est vérifié sur une fausse série. Le contrôle compte les fiches, il ne relit pas leur contenu. Un essai coupé par un arrêt brutal, sans pause, repart de zéro.

## Lanceurs et outils

- [`launchers/`](launchers/INDEX.md) : les 42 scripts qui ont mis les séries en file, avec leur commit figé, leurs graines et leurs contrôles de départ, et les enveloppes du client. Ce sont des **copies masquées** : chemins, disque, service du modèle et citations privées sont remplacés. Elles se lisent et s'adaptent, elles ne tournent pas telles quelles. L'index donne l'empreinte de chaque original privé.
- [`publish_launchers.py`](publish_launchers.py) : refait ces copies ; refuse tout s'il reste quelque chose de privé ou si un script n'est plus valide.
- [`../scripts/lab_tests.py`](../scripts/lab_tests.py) : lance tous les tests du laboratoire, cinq modules à la fois.
- [`../scripts/private_names.py`](../scripts/private_names.py) : refuse un commit préparé qui contient un nom privé.
- [`../scripts/merge_when_green.sh`](../scripts/merge_when_green.sh) : fusionne une pull request quand ses contrôles sont verts.
