# D5-P85 — Pont P83 vers le journal conceptuel P84

P85 transfère les concepts candidats P83 dans le journal append-only P84.
Le transfert conserve l'identifiant, les formes, l'empreinte de preuve et
l'empreinte TRAIN.

Le transfert est idempotent : un concept déjà présent n'est pas réécrit.
Aucune validation n'est créée. Toute proposition importée conserve le statut
initial CANDIDAT. Les décisions restent séparées et doivent être documentées
par un évaluateur humain dans P84.

P85 n'exécute pas lui-même l'induction et ne modifie pas les rapports P83.
