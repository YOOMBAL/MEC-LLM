# NOTE EXPÉRIMENTALE P115 — Adaptateur MEC-LLM réel M13/M14

**Statut :** adaptateur technique du pipeline V61 implémenté ; aucune expérience
VAL indépendante ni preuve de généralisation.

## Source moteur

P115 importe les modules existants :
- \`mec_m13_perception_v61.PerceptionLinguistique\`
- \`mec_m14_semantique_v61.ConstructeurSemantiqueM14\`
- \`mec_validateur_semantique_v61.ValideurSemantique\`
- \`SCHEMA_DONNEES_SEMANTIQUES_V61.json\`, schéma REP 1.0.0.

Aucun des modules V61 n'est réécrit par cet adaptateur. Les entrées sont
transmises sous forme de texte brut uniquement. Les références ne font pas
partie du contrat reçu par P115 et les champs de référence ou de label sont
refusés.

## Sortie

La prédiction est l'objet REP issu de M14. Les sorties structurellement
invalides provoquent une abstention. Les identifiants de preuve fournis
représentent uniquement l'empreinte du texte source ; ils ne relient pas
encore chaque assertion à un sous-segment précis. Les identifiants de règles
restent vides car le moteur ne publie pas une trace d'activation par assertion.

## Périmètre exclu

M15 et la coréférence inter-phrases ne sont pas intégrés. Une entrée à plusieurs
phrases est transformée en une liste de REPs indépendantes, sans résolution de
référents entre les phrases. Le moteur M13/M14 s'appuie sur les règles/tables
codées de V61 ; il ne s'agit pas encore d'un moteur qui apprend de nouvelles
règles grammaticales à partir du corpus.

## Tests et qualification

Les tests de P115 vérifient le contrat, l'appel M13→M14, la conformité REP,
l'absence de labels/références en entrée, la stabilité de l'empreinte source et
le transport JSONL. La suite historique M13/M14 est exécutée en CI pour
détecter les régressions.

Ces tests sont internes. Aucune donnée VAL indépendante, aucun résultat de
comparaison scientifique M vs B0/B1/B2 et aucune découverte linguistique
nouvelle ne sont revendiqués.
