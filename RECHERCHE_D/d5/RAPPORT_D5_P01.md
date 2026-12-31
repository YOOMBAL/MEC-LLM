# RAPPORT D5-P01 — prototype d'abstraction typée

Date : 31 décembre 2026
Branche : `dev/d5-abstraction`
Qualification : prototype expérimental initial — non validé hors de son domaine contractuel.

## Livrables
- `abstraction_d5.py` : types Variable, Atome, RegleAbstraite, FaitStructure, ResultatTransfert ; unification exacte ; contrôles de domaine, préconditions, exceptions et types ; empreinte SHA-256 de règle.
- `test_abstraction_d5.py` : 10 tests.
- `README_D5_P01.md` : contrat et limites.

## Exécution locale du module de test
**10/10 PASS**, 0 échec, 0 erreur.

Couverture : candidate conservée comme hypothèse, prémisse non validée signalée, domaine hors validité, précondition manquante, exception active, incompatibilité de type, prédicat différent malgré proximité lexicale, prémisse absente, liaison incohérente des variables, provenance obligatoire.

## Ce que cela démontre
Le prototype réalise une unification symbolique exacte sur des atomes et des types déclarés. Il refuse les cas testés hors contrat et ne promeut pas une conclusion au statut de fait.

## Ce que cela ne démontre pas
- Aucune compréhension du langage naturel.
- Aucune reconnaissance de synonymes ou paraphrases.
- Aucune analogie sémantique ouverte.
- Aucune validation de la vérité des prémisses.
- Aucun transfert général vers des domaines arbitraires.
- Aucune évaluation indépendante.

## Prochaine étape
D5-P02 : banc DEV/VAL d'au moins 120 situations, VAL scellé avant exécution, séparation entre correspondance lexicale et structure relationnelle, cas de composition, contre-exemples et transferts inter-domaines. Le prototype P01 ne doit pas être déclaré validé par ses seuls tests unitaires.
