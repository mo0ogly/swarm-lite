# Écarts — gardes écrites par des modèles

## 20 décembre 2026, 14 h — avant le premier épisode compté

**Constat.** L’essai de contrôle (`glm-5.3-flash`, bras `bref`) a été arrêté à la main après 28 minutes. La garde était écrite depuis 14 minutes. L’agent, puis un sous-agent qu’il avait lancé, demandaient sans fin à exécuter leurs tests : environ 300 commandes, presque toutes refusées. Le banc n’a pas de limite de temps.

**Cause.** Le shell n’était pas autorisé, mais il restait proposé à l’agent.

**Correction.** Le shell et les sous-agents ne sont plus proposés (`--disallowedTools`). Les droits ne changent pas : ces commandes étaient déjà refusées. La consigne, le juge, les modèles, les effectifs et la graine ne changent pas.

**Ordre.** Les mesures « ordre périmé » et « garde d’écriture » passent avant celle-ci. Elles sont indépendantes.

**Limite.** Les auteurs ne peuvent pas tester leur programme. Un développeur le ferait ; les oublis peuvent donc être plus nombreux que dans la pratique.
