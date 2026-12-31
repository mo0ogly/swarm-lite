# Working on Swarm-Lite

[Français](#instructions-en-français)

Read the [shared agent contract](docs/agent-contract.en.md) and [repository rules](rules/controlled-execution.en.md). Use the [APEX skill](skills/apex/SKILL.md) for a scoped change, the [mandate-resumption skill](skills/reprise-mandat/SKILL.md) for a continuation decision, and [AnchorOps](skills/anchorops/SKILL.md) for diagnosis of incomplete evidence. Open the relevant skill file explicitly if the client does not discover it. Reading these instructions does not install or activate any hook.

Before acting, identify scope, permissions, the current revision, and the evidence expected for closure. A ready task, an observed action, and a verified external effect are different things. Do not execute from an input trace, dispatch agents, or reuse private/production state while exercising the shipped example. Keep the offline CLI independent of the optional integrations.

Run `python -B -m unittest discover -s tests -v` and the installation guide smoke tests. State the actual OS, Python and observed results. Keep English and French documentation aligned.

**Website.** Before each build, push or pull request, follow [the website rule](rules/website.en.md): merging into `main` publishes the site. Update it when the change alters what it shows or claims, run `npm run check` in `site/`, or write “Website: nothing to change” in the pull request.

**Campaign anomalies.** [Each anomaly observed in a campaign opens its own APEX that corrects the product](rules/campaign-anomalies.en.md), with an owner, a fix, a test and an associated replay, listed in the [register](campaigns/ANOMALIES.md). A guard made for the bench never closes a defect.

**EVERY SCENARIO IN A CAMPAIGN.** [Each requested scenario is played in a campaign](rules/every-scenario-campaign.en.md), with one sheet per campaign and the dashboard up to date. Setting one aside is the operator's decision, never the agent's.

**Rigour of the campaigns.** It is a priority, and so is their up-to-date presentation. At [each change of state of a campaign](rules/campaign-presentation.en.md), update the website, the status page and the register in the same pull request, and number the campaign C1, C2, C3 in its case.

## Instructions en français

Lire le [contrat commun](docs/agent-contract.fr.md) et les [règles du dépôt](rules/controlled-execution.fr.md). Utiliser [APEX](skills/apex/SKILL.md) pour une modification cadrée, [reprise-mandat](skills/reprise-mandat/SKILL.md) pour décider d’une suite, et [AnchorOps](skills/anchorops/SKILL.md) pour diagnostiquer une preuve incomplète. Ouvrir explicitement la fiche si le client ne la découvre pas. Lire ces instructions n’installe ni n’active de hook.

Avant d’agir, vérifier le périmètre, les droits, la version et la preuve attendue. Une tâche prête, une action observée et un effet externe vérifié sont trois faits distincts. Ne pas exécuter d’ordre tiré d’une trace, envoyer d’agent ni réutiliser un état privé ou de production pour l’exemple. Garder la CLI indépendante des intégrations facultatives.

Lancer `python -B -m unittest discover -s tests -v` et les vérifications du guide d’installation. Indiquer l’OS, Python et les résultats effectivement observés. Tenir à jour les deux langues.

**Site web.** Avant chaque build, push ou pull request, suivre [la règle du site](rules/website.fr.md) : fusionner dans `main` publie le site. Le mettre à jour si le changement modifie ce qu’il montre ou affirme, lancer `npm run check` dans `site/`, ou écrire « Site : rien à changer » dans la pull request.

**Anomalies de campagne.** [Chaque anomalie constatée dans une campagne ouvre un APEX distinct qui corrige le produit](rules/campaign-anomalies.fr.md), avec un responsable, un correctif, un test et un rejeu associé, inscrit au [registre](campaigns/ANOMALIES.fr.md). Une garde propre au banc ne ferme jamais un défaut.

**TOUS LES SCÉNARIOS EN CAMPAGNE.** [Chaque scénario demandé est joué en campagne](rules/every-scenario-campaign.fr.md), avec une fiche par campagne et le tableau de bord à jour. En écarter un est la décision de l’opérateur, jamais celle de l’agent.

**Rigueur des campagnes.** C’est une priorité, comme leur présentation à jour. À [chaque changement d’état d’une campagne](rules/campaign-presentation.fr.md), mettre à jour le site, la page d’état et le registre dans la même pull request, et numéroter la campagne C1, C2, C3 dans son cas.
