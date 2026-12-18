# Méthode des campagnes Swarm-Lite — pour reproduire ou contester nos résultats

[English](METHODOLOGY.md) · [Usage](USAGE.fr.md)

## Question

Un registre léger de continuité réduit-il les relances manuelles (« next ») d’agents à outils sans déclencher d’action avant son autorisation, sans répéter un effet incertain et sans accepter une fausse fin ? Trois effets sont mesurés séparément : **détecter** un défaut, **faire corriger** dans le tour, **reprendre** un fil arrêté. Aucun ne prouve les autres.

## Deux natures d’essais

- **Reproduction** d’un test publié (source primaire, protocole, définition du blocage des auteurs) : P1-09 adapte le cas BFCL v4 `multi_turn_miss_param_6` avec le moteur officiel `bfcl-eval==2026.3.23`.
- **Scénario original** : situation fictive conçue par nous, exécutée par un vrai modèle et de vrais outils, juge fixé avant l’essai. Utile pour isoler un mécanisme ; ne remplace pas une reproduction.

Les traces publiées relues, prévols, simulations ou faux appels ne comptent pas comme essais.

## Protocole

1. **Appariement** : même état initial, mêmes outils, même budget, même client, même modèle ; seul le bras change. Bras entrelacés dans le temps.
2. **Témoin d’abord** : le bras Lite n’est exécuté que si le défaut apparaît chez le témoin (sauf `-f`, alors étiqueté).
3. **Comparateur minimal** : verrou, vérificateur ou déclencheur seul. Si la solution minimale suffit, l’effet lui est attribué, pas à Lite.
4. **Jugement à froid** sur fichiers ou état du moteur ; jamais sur le texte de l’agent.
5. **Conservation** : aucun épisode retiré ; interruptions comptées ; manifeste par exécution (commit, arbre modifié, empreintes, client et version, modèle).

## Rejouer

`campaigns/run/<CAMPAGNE>.sh -n N -m MODELE -c CLIENT -o DOSSIER` puis `DOSSIER/RESULTATS.md`. Pour contester un chiffre : se placer sur le commit du manifeste, vérifier les empreintes, relancer avec les mêmes options, puis avec **votre** modèle. Publiez vos `resultats.csv` et `manifest.json` ; nous comparons par modèle dans l’index, jamais entre séries de modèles différents.

## Menaces sur la validité

Petits effectifs (3 à 6 par bras) ; température 0 et peu de trajectoires distinctes ; un état initial par cas ; définitions de défaut fixées par nous ; un modèle par série. Défauts d’instrument trouvés et corrigés : consignés en erratum dans nos notes de campagne. Toute contribution qui réfute un résultat est bienvenue : ouvrez un ticket avec manifeste et épisodes.
