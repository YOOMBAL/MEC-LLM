# D5-P80 — Paquet d'annotation indépendante

**Statut : infrastructure d'annotation préparée ; aucun évaluateur indépendant n'a encore annoté les données.**

## Objectif

P80 prépare une évaluation humaine distincte du moteur. Les paires proviennent des classes P74 gelées sur TRAIN ; les exemples contextuels sont extraits exclusivement de TEST.

Les paquets présentent les deux formes et des contextes locaux, mais n'incluent ni scores de similarité, ni prédictions, ni nom des classes du moteur, ni catégorie grammaticale cible.

## Flux de travail

1. Construire les classes sur TRAIN et figer leur empreinte.
2. Préparer un paquet depuis les paires des classes TRAIN et les seuls contextes TEST.
3. Générer un gabarit vierge distinct pour chaque évaluateur.
4. Chaque évaluateur attribue OUI, NON ou INDETERMINE à chaque item, sans voir les réponses du moteur ni celles des autres évaluateurs.
5. Soumettre les annotations au scorer séparé.
6. Examiner l'accord brut, le kappa de Cohen et les désaccords. Ne pas traiter un consensus comme une vérité de référence automatique.

## Question d'annotation

« Les deux formes présentent-elles des contextes d'emploi comparables dans les exemples fournis ? »

Les évaluateurs peuvent répondre :
- OUI
- NON
- INDETERMINE

## Exécution

    python -m unittest discover -s RECHERCHE_D/d5_p80 -p "test_*.py" -v

## Limites

Les évaluateurs voient des paires sélectionnées par le système ; ce biais de sélection doit être décrit. Le paquet ne garantit pas à lui seul l'indépendance des évaluateurs, leur compétence ou la représentativité du TEST. Aucun jugement humain réel n'est fourni dans le dépôt. L'accord mesure la reproductibilité entre évaluateurs, pas la vérité linguistique.
