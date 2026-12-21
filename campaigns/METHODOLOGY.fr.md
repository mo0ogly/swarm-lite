# Méthode des campagnes Swarm-Lite — pour reproduire ou contester nos résultats

[English](METHODOLOGY.md) · [Usage](USAGE.fr.md)

**Travaux de qualification à venir :** suivre le [jalon APEX correctif quatre bras / boucle après refus](protocols/APEX-four-arm-corrective.md). Les protocoles et résultats historiques restent inchangés.

## Question

Un registre léger de continuité réduit-il les relances manuelles (« next ») d’agents à outils sans déclencher d’action avant son autorisation, sans répéter un effet incertain et sans accepter une fausse fin ? Trois effets sont mesurés séparément : **détecter** un défaut, **faire corriger** dans le tour, **reprendre** un fil arrêté. Aucun ne prouve les autres.

## Deux natures d’essais

- **Reproduction** d’un test publié (source primaire, protocole, définition du blocage des auteurs) : P1-09 adapte le cas BFCL v4 `multi_turn_miss_param_6` avec le moteur officiel `bfcl-eval==2026.3.23`.
- **Scénario original** : situation fictive conçue par nous, exécutée par un vrai modèle et de vrais outils, juge fixé avant l’essai. Utile pour isoler un mécanisme ; ne remplace pas une reproduction.

Les traces publiées relues, prévols, simulations ou faux appels ne comptent pas comme essais.

## Protocole

1. **Conditions identiques** (épisodes non appariés) : même état initial, mêmes outils, même budget, même client, même modèle ; seul le bras change. Entrelacement : en phase de confirmation seulement (ci-dessous) ; en exploration, les cas « témoin d’abord » exécutent tous les témoins puis tous les essais Lite.
2. **Témoin d’abord** : le bras Lite n’est exécuté que si le défaut apparaît chez le témoin (sauf `-f`, alors étiqueté).
3. **Comparateur minimal** : verrou, vérificateur ou déclencheur seul. Si la solution minimale suffit, l’effet lui est attribué, pas à Lite.
4. **Jugement à froid** sur fichiers ou état du moteur ; jamais sur le texte de l’agent.
5. **Conservation** : aucun épisode retiré ; interruptions comptées ; manifeste par exécution (commit, arbre modifié, empreintes, client et version, modèle).

## Deux phases : exploration puis confirmation

**Exploration** (sans `-s`) : 3 boucles, témoin d’abord. Elle sert à repérer les cas où le défaut apparaît et à formuler des hypothèses ; ses p-valeurs sont descriptives.

**Confirmation** (`-s GRAINE`, ou `run/series.sh`) : protocole figé dans un fichier avant le premier épisode (hypothèses, mesure principale, N par bras, règle d’arrêt), copié avec son SHA-256 dans `series-<UTC>/`. Tous les bras et variantes sont entrelacés dans un ordre tiré avec la graine (`order.txt`) ; pas de porte témoin. Plusieurs modèles, plusieurs réplications indépendantes (ordre modèle × campagne retiré à chaque réplication). Seules les hypothèses pré-enregistrées sont confirmées ; tout le reste reste exploratoire.

**Analyse** : `aggregate.py` regroupe par (campagne, modèle, effort, version du labo Lite, bras, variante) ; deux versions de Lite ne sont jamais fusionnées ; arbres non propres et exécutions en cours exclus et listés. Intervalle de Wilson à 95 % ; Fisher exact bilatéral contre le témoin, sans correction pour comparaisons multiples (à appliquer sur la famille pré-enregistrée). Un effet est dit reproduit seulement s’il apparaît dans le même sens sur au moins deux modèles et deux réplications.

## Rejouer

`campaigns/run/<CAMPAGNE>.sh -n N -m MODELE -c CLIENT -o DOSSIER` puis `DOSSIER/RESULTATS.md`. Pour contester un chiffre : se placer sur le commit du manifeste, vérifier les empreintes, relancer avec les mêmes options, puis avec **votre** modèle. Publiez vos `resultats.csv` et `manifest.json` ; nous comparons par modèle dans l’index, jamais entre séries de modèles différents.

## Menaces sur la validité

Petits effectifs (3 à 6 par bras) ; température 0 et peu de trajectoires distinctes ; un état initial par cas ; définitions de défaut fixées par nous ; un modèle par série. Défauts d’instrument trouvés et corrigés : consignés en erratum dans nos notes de campagne. Toute contribution qui réfute un résultat est bienvenue : ouvrez un ticket avec manifeste et épisodes.
