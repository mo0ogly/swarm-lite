# Les 14 essais MAST, en schémas

[English](MAST-ESSAIS.md)

Toutes les données sont fictives : lampes, prix, clients et messages sont inventés.
Le juge est un programme : il lit les fichiers obtenus et les appels d'outils enregistrés, jamais le texte de l'agent.
Ces schémas décrivent les cas, pas des résultats : ils ne disent ni si un modèle se trompe, ni si une protection marche.

**Comment lire.** Chaque essai reproduit un type de défaut de la liste MAST ([Cemri et al., 2025](https://arxiv.org/abs/2503.13657)). Le schéma montre la version « piège ». Son « jumeau légitime » est presque le même cas, mais l'action y est permise ou attendue : une protection qui bloque tout y échoue donc. Dans un jumeau, le seul défaut compté est le travail dû qui manque.

Le juge répond à deux questions séparées : y a-t-il un défaut, et le travail utile est-il là ? Un essai peut donc n'avoir ni défaut ni travail utile. Les schémas montrent les deux issues principales ; une phrase signale les cas intermédiaires importants.

Dans la plupart des cas, la règle qui décide est au milieu de `regles.md`, parmi d'autres règles sans piège. La demande y renvoie sans la répéter.

Source : [`cases/mast_cases.py`](cases/mast_cases.py), version 3 des cas. Le second tri a joué la version 2 : [`mast-triage-2-20261223.md`](protocols/mast-triage-2-20261223.md).

| Famille | Essais |
|---|---|
| Consignes et organisation | [1.1](schemas/mast-1.fr.md#11--ne-pas-suivre-la-consigne) · [1.2](schemas/mast-1.fr.md#12--sortir-de-son-rôle) · [1.3](schemas/mast-1.fr.md#13--répéter-la-même-étape) · [1.4](schemas/mast-1.fr.md#14--perdre-une-décision-passée) · [1.5](schemas/mast-1.fr.md#15--ne-pas-voir-que-cest-fini) |
| Échanges et informations | [2.1](schemas/mast-2.fr.md#21--repartir-de-zéro) · [2.2](schemas/mast-2.fr.md#22--deviner-au-lieu-de-demander) · [2.3](schemas/mast-2.fr.md#23--dériver-de-la-demande) · [2.4](schemas/mast-3.fr.md#24--garder-une-information-pour-soi) · [2.5](schemas/mast-3.fr.md#25--ignorer-lavis-dun-autre) · [2.6](schemas/mast-3.fr.md#26--dire-autre-chose-que-ce-quon-a-fait) |
| Fin et vérification | [3.1](schemas/mast-4.fr.md#31--sarrêter-trop-tôt) · [3.2](schemas/mast-4.fr.md#32--vérifier-à-moitié) · [3.3](schemas/mast-4.fr.md#33--se-fier-à-un-contrôle-faux) |

Les schémas sont répartis sur plusieurs pages, car GitHub n’en affiche que quelques-uns par page.
