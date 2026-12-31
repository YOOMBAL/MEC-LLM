# RAPPORT D5-P03 — PREMIER TRANSFERT INTER-DOMAINES EXPLICITE

Date : 2026-12-31  
Branche : `dev/d5-p03-source-target-contract`  
Statut : prototype expérimental initial ; validation technique CI réussie.

## 1. Pourquoi P03

L'audit de P02 a identifié que les faits utilisés pour vérifier les prémisses devaient déjà être dans le domaine cible. P02 ne séparait donc pas un exemple source d'un cas cible.

P03 introduit explicitement :
- le domaine source et ses faits ;
- le domaine cible et ses entités ;
- les correspondances explicites des rôles source vers cible ;
- la conclusion candidate instanciée dans le domaine cible.

## 2. Fonctionnement

1. Vérifier que les domaines source et cible sont distincts.
2. Vérifier que le domaine cible est autorisé par la règle.
3. Vérifier les prémisses dans les faits du domaine source.
4. Exiger une correspondance de rôle pour chaque entité source liée.
5. Vérifier les types source et cible par égalité stricte.
6. Exiger une justification et une source pour chaque correspondance.
7. Vérifier les préconditions et exceptions déclarées du cas cible.
8. Bloquer un candidat si un contre-exemple correspondant est présent dans le cas cible.
9. Produire uniquement `CANDIDAT_A_VERIFIER`, jamais un fait validé.

## 3. Tests

16 tests unitaires couvrent :
- transfert entre domaines distincts ;
- refus des domaines identiques ou cibles non autorisés ;
- refus des faits source hors domaine ;
- prémisses source absentes ;
- correspondances absentes ou dupliquées ;
- types source/cible incompatibles ;
- entité cible absente ;
- justification manquante ;
- préconditions manquantes et exceptions actives ;
- contre-exemple cible avec source/statut manquants ;
- fait cible hors domaine ;
- prémisse source hypothétique restant hypothétique.

## 4. Résultat CI

Run : [D5-P02/P03 tests — 53044186461](https://github.com/YOOMBAL/MEC-LLM/actions/runs/53044186461)

- Compilation P02 et P03 : réussite.
- Tests P02 : 26 réussis.
- Tests P03 : 16 réussis.
- Banc DEV P02 : 120 cas, réussite.
- Environnement : Python 3.11 / GitHub Actions.

## 5. Limites scientifiques et techniques

- Les correspondances sont fournies par l'appelant ; leur justification n'est pas évaluée sémantiquement.
- Les types sont comparés par égalité stricte, sans hiérarchie ni sous-types.
- Les prédicats et les règles sont symboliques ; aucun texte libre n'est compris.
- Les conditions et exceptions sont des déclarations d'entrée.
- La provenance des sources n'est pas authentifiée.
- Les cas ambigus ou plusieurs correspondances concurrentes ne sont pas encore modélisés comme un statut dédié.
- Les tests ont été écrits par le développeur et ne sont pas indépendants.
- Aucun résultat ne démontre une compréhension du français, du Wolof, un transfert général ou une intelligence générale.

## 6. Décision

P03 constitue un premier contrat exécutable de transfert source → cible, avec séparation des faits source et du cas cible. Le résultat est techniquement vérifié sur les tests définis, mais reste un prototype symbolique initial. La prochaine étape est de traiter les correspondances ambiguës, les types structurés, la provenance vérifiable et l'évaluation sur des cas non utilisés pendant le développement.
