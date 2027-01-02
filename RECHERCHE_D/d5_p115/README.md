# D5-P115 — Adaptateur du moteur MEC-LLM V61 (M13 + M14)

P115 relie les modules présents dans \`V61_EXPERIMENTAL/modules\` au contrat
JSONL de D5-P56. La chaîne appelée est :

\`\`\`
texte brut → PerceptionLinguistique (M13) → ConstructeurSemantiqueM14 → REP_SEMANTIQUE_V61
\`\`\`

L'objet \`prediction\` est la REP structurée (ou une liste de REPs si l'entrée
contient plusieurs phrases). La validation structurelle est vérifiée au moyen
du validateur V61 inchangé. Les références et labels ne sont ni reçus ni lus.

## Exécution autonome

Depuis la racine du dépôt :

    python RECHERCHE_D/d5_p115/adaptateur_mec_v61.py --self-check

Pour le harnais P56, la commande de système est :

    ["python", "/chemin/absolu/MEC-LLM/RECHERCHE_D/d5_p115/adaptateur_mec_v61.py"]

Le harnais transmet les lignes JSONL sur stdin et reçoit les prédictions sur
stdout. Chaque entrée utilise \`case_id\`, \`input\` (texte français) et, si
présent, \`partition\`. Les champs \`expected\`, \`reference\`, \`label\` sont
explicitement refusés.

## Traçabilité et limites actuelles

- \`evidence_ids\` conserve l'empreinte SHA-256 du texte source.
- \`rule_ids\` reste vide : M13/M14 n'exposent pas encore une trace fiable
  des règles exactes déclenchées pour chaque assertion REP. P115 ne les invente pas.
- Les diagnostics rapportent le nombre de phrases/tokens, les formes M13
  inconnues, le résultat du validateur et les statuts sémantiques.
- M14 est une chaîne mono-phrase. Les phrases d'une même entrée sont rendues
  comme REPs séparées ; aucun état de coréférence inter-phrases n'est ajouté.
  M15 n'est pas inclus.
- Les règles et tables de M13/M14 sont déclarées/codées ; P115 ne prétend pas
  que le système les a apprises de façon autonome.
- Cette intégration technique n'est pas une validation indépendante du moteur.
  Les tests sont des tests internes et les bancs V61 d'origine restent séparés.

Les métriques P111/P113 de la série P109 évaluent des étiquettes textuelles.
Pour comparer des REPs structurées de M avec des références structurées, utiliser
le scorer D5-P56, qui compare les objets JSON canoniques et distingue les
abstentions. Ne pas transformer arbitrairement une REP en label B1/B2.
