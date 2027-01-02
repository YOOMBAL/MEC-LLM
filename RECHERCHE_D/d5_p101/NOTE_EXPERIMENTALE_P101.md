# D5-P101 — Révision traçable des règles candidates

## But
Permettre au moteur de réagir à une observation contradictoire sans effacer les observations précédentes, réécrire silencieusement une règle ou confondre corroboration et validation.

## Protocole
1. Geler une copie de la règle candidate et son empreinte.
2. Ajouter les observations sous forme d'événements append-only : témoin ou contre-exemple.
3. Relier chaque observation à une référence de preuve et à un groupe source.
4. Vérifier la chaîne d'empreintes et détecter toute altération.
5. Si un contre-exemple apparaît, suspendre l'usage prédictif et demander un examen humain.
6. Enregistrer séparément toute décision humaine : maintien, restriction ou retrait, avec justification et référence du décideur.

## Invariants
- La règle d'origine n'est jamais réécrite.
- Le journal est append-only dans l'API : chaque ajout retourne un nouveau dossier.
- Les événements sont chaînés par empreintes SHA-256.
- Une corroboration ne valide jamais automatiquement une règle.
- Un contre-exemple ne déclenche pas un rejet irréversible automatique : il déclenche une suspension et une décision humaine.
- La décision humaine ne modifie ni la règle d'origine ni les observations historiques.

## Limites
Les empreintes détectent des modifications accidentelles ou non coordonnées, mais ne constituent pas une signature numérique ni une protection contre un administrateur capable de recalculer toute la chaîne. Les groupes sources sont déclaratifs et doivent être audités. Le module ne démontre aucune découverte grammaticale.
