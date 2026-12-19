# P1-09 frozen inputs / Entrées figées de P1-09

EN: `config.json` is the input file of every published P1-09 episode (confirmation series 4), so the case can be rerun without our R01 traces. Two local fields are emptied, `lab_dir` and `api`; the launcher always replaces both (`SWARM_LITE_LAB_CODE`, `CAMPAIGN_API_URL`). SHA-256 of the original file, identical for the six runs: `3990587cfa7eea3fd018a8a0d91f3efcb08b07092020e9889ea74c16bd7c90eb`.

FR : `config.json` est le fichier d’entrée de tous les épisodes P1-09 publiés (série de confirmation 4) ; le cas peut donc être rejoué sans nos traces R01. Deux champs locaux sont vidés, `lab_dir` et `api` ; le lanceur les remplace toujours (`SWARM_LITE_LAB_CODE`, `CAMPAIGN_API_URL`). SHA-256 du fichier d’origine, identique pour les six exécutions : ci-dessus.

`func_docs`, `initial_config`, `ground_truth` and the user messages of `history` come from the Berkeley Function Calling Leaderboard, case `multi_turn_miss_param_6` (package `bfcl_eval` 2026.3.23, https://github.com/ShishirPatil/gorilla, Apache License 2.0), copied without change into this JSON layout. The system message, assistant turns, tool results and the arm messages come from our R01 episode and from Swarm-Lite.
