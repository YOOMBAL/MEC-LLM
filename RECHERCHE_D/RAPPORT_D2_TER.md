# RAPPORT D2-TER — CONTRÔLE DE GÉNÉRALISATION DU FRONT-END (104 PHRASES INÉDITES)

**Date :** 31 décembre 2026 · **Sceau banc :** `75e9f409f32c922f878320328c9ec36accc07381bc08186ce6ef08eaf9eb0604`
**Moteur au moment de la mesure :** `8859c67bfc69c2d1` (identique au scellement — vérifié programmatiquement dans `evaluation_d2_ter.py`)
**Méthode :** 104 phrases françaises inédites (13 catégories × 8) rédigées + attendus dérivés du CONTRAT_REPRESENTATION.md scellé, SCELLÉS avant toute exécution ; aucune modification du moteur entre scellement et mesure ; ce banc ne servira jamais à corriger le code.

## 1. Résultats (mesure réelle, sorties brutes dans resultats_D2_ter.json)

| Architecture | F1 global | Exact |
|---|---|---|
| **H1 grammaire** | **0.891** | **0.68 (71/104)** |
| H3 hybride | 0.879 | 0.54 |
| H4 statistique | 0.847 | 0.53 |
| H2 récupération | 0.843 | 0.50 |

**Verdict honnête : le 1.00 des holdouts-1/2 ne se généralise PAS à un adversarial plus large.** H1 reste premier sur tous les jeux, mais 33 échecs révèlent 9 familles de causes racines nouvelles. Le verrou V1 est **partiellement résolu**, pas définitivement.

## 2. H1 par catégorie

Solides : nominalisations 1.00, propositions_coordonnées 0.88, conditions 0.88, informations_absentes 0.88, ambiguité 0.62 exact (F1 0.93).
Faibles : **phrases_longues 0.38 exact**, expressions_nouvelles 0.50, causalité 0.50, négation 0.62, accords 0.62, pronoms 0.62.

## 3. Familles de causes racines (documentées SANS correctif — interdit sur ce banc)

1. **Pluriel de surface non llemmatisé** (T-107/T-129/T-164/T-176/T-195) : « les feuilles » → arg `feuilles` ou `x` au lieu du lemme `feuille` du lexique ; nominalisation + pluriel → argument `x`.
2. **Valeur numérique perdue hors contexte canonique** (T-108/T-119/T-123/T-167/T-196) : `mesurer(X,N)` perd N en négation, subordination, coordination ; et la RELATION reconstruit `mesurer(X)` sans N alors que le FAIT l'a — deux chemins de liaison d'arguments incohérents.
3. **Mots hors lexique non capturés comme INCONNU** (T-115/T-151/T-152/T-156) : adverbes « bien/probablement », « doute », nom « clé » non émis INCONNU (filtrés comme mots-outils) — contredit la règle d'or 3.
4. **Causalité inter-objets mal liée** (T-153) : le prédicat de la clause causale est lié à l'objet de la clause principale (« la serre C a été arrosée » → arroser(serre_B) faux).
5. **Coordination plurielle + mesurer** (T-132) : « Les serres A et C ont été mesurées à 21 degrés » → ni OBJET ni FAIT (regex mesurer au singulier ; entités coordonnées perdues hors contexte négatif).
6. **Pronom non résolu en position d'argument** (T-145/T-201) : « elles doivent être traitées » → `traiter(x)` au lieu de l'entité antécédente.
7. **OBJET supprimé quand le verbe est inconnu** (T-177/T-179/T-199/T-202) : sans FAIT, les OBJET connus disparaissent (masquage par le gestionnaire d'inconnus) — contredit le contrat.
8. **Second prédicat des coordinations/relatives perdu** (T-110/T-120/T-131/T-168/T-172) : un seul fait extrait quand deux verbes coordonnés (actif) ou une relative + principale.
9. **Artefacts de normalisation** (T-112 PROPRIETE fantôme « pousse_rapide » ; T-203 INCONNU « serre_a » depuis « des serres »).

## 4. Limites déclarées (exigées par le mandat)

- **Ceci n'est PAS une validation indépendante** : l'auteur du moteur, le générateur du banc et l'évaluateur sont liés au même dispositif ; les attendus reflètent une compréhension du contrat, pas un consensus extérieur.
- Effet de co-conception toujours possible malgré le scellement (le générateur connaît les conventions du moteur).
- 4 items comportent des attendus « à risque » assumés (futur passif T-130 ✓ réussi, inversion interrogative T-186 ✓, imparfait actif T-127 ✗, coordination de VP actifs T-163 ✗).

## 5. Prochaines actions (déterminées)

1. **D4 acquisition** (enchaîné immédiatement) — les familles 2/4/6/8 deviennent des critères de vigilance pour l'extraction de candidats (jamais d'argument x en mémoire sans statut `incertain`).
2. **D2-quater (après D4)** : corrections des familles 1–9 évaluées sur un NOUVEAU banc inédit (jamais D2-ter).
3. Bancs et scellements conservés intacts.
