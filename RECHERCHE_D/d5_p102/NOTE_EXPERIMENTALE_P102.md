# Note expérimentale P102 — révision guidée par contre-exemples

## Question
Un contre-exemple peut-il aider à proposer une version plus précise d'une règle candidate, sans effacer la règle initiale ni transformer une coïncidence en connaissance validée ?

## Méthode
P102 consomme le dossier append-only P101. Chaque observation enrichie doit correspondre exactement à un événement du journal (identifiant, type témoin/contre-exemple, groupe source et référence de preuve). L'antécédent doit être présent. Les formes sont décrites par cinq propriétés orthographiques mécaniques : initiale, finale, classe de longueur, présence d'apostrophe et présence de tiret.

Sur les témoins TRAIN, le module propose une condition simple seulement si elle est commune à tous les témoins, absente de tous les contre-exemples, avec au moins deux formes et deux groupes sources distincts. Ce sont des critères de génération, pas des preuves de validité.

Une validation distincte peut ensuite mesurer les cas couverts, les témoins et les contre-exemples. Elle n'est jamais réinjectée dans l'induction et ne modifie pas la proposition.

## Résultat technique
Le module fournit des candidats traçables et un évaluateur séparé. Il conserve l'empreinte du journal P101, la règle originale et le statut explicitement non validé. Aucun candidat n'est promu automatiquement.

## Limites majeures
- Les caractéristiques sont orthographiques et non grammaticales ou sémantiques.
- Les formes et groupes sont fournis par l'appelant ; P102 ne vérifie pas l'authenticité des sources.
- Le seuil de deux témoins/groupes ne garantit pas l'indépendance réelle.
- Une condition qui sépare parfaitement TRAIN peut être un surajustement.
- Une validation sans contre-exemple observé ne démontre pas la règle.
- Les tests synthétiques vérifient le comportement du logiciel, pas une découverte sur le français.

## Conclusion
P102 ajoute une boucle contrôlée : contradiction -> proposition d'affinement -> évaluation séparée -> décision humaine ultérieure. Le résultat est une hypothèse candidate, jamais une règle acquise.
