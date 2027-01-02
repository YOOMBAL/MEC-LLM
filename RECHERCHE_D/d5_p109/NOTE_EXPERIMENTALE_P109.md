# D5-P109 — Contrat de caractéristiques et baselines

## Avancée
P109 définit un contrat JSONL commun à trois baselines du protocole P56 :
- B0 : abstention systématique ;
- B1 : correspondance lexicale exacte issue d'exemples TRAIN déclarés ;
- B2 : motifs symboliques explicitement fournis et gelés.

Les trois systèmes produisent les champs P56 : case_id, prediction, abstain,
rule_ids et evidence_ids. Les collisions lexicales et les conflits entre motifs
entraînent une abstention plutôt qu'une décision arbitraire.

## Frontière essentielle
P109 ne réalise pas l'analyse du français et n'extrait pas de caractéristiques
depuis une phrase. Le champ features doit être fourni par un extracteur séparé,
qui reste à définir et à valider. Le lexique B1 n'apprend que des correspondances
exactes ; B2 applique des motifs déclarés, il ne les découvre pas. Aucun
adaptateur MEC-LLM complet n'est encore homologué.

## Tests
Les tests sont synthétiques. Ils valident le contrat, les abstentions, les
conflits, les traces et le refus de champs de référence dans l'entrée. Ils ne
mesurent aucune performance linguistique.

## Étape suivante
Définir et tester un extracteur de caractéristiques linguistiques à partir des
phrases françaises, avec versionnement et traçabilité. Puis connecter le moteur
MEC-LLM comme système M, sans lui donner accès aux références VAL.
