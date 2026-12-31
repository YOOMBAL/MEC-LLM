# LIMITES ET ANOMALIES — MEC-LLM V25

**Date :** 2026-12-28
**Statut :** VALIDÉ SOUS RÉSERVE

---

## 1. LIMITES SCIENTIFIQUES

### L1 — Induction limitée à deux formes de régularité
L'inducteur ne produit que :
- « tout K possède_propriete P » ;
- « tout K est_un C ».

Il ne découvre ni nouvelles relations, ni nouvelles propriétés, ni nouvelles
classes. Toute régularité d'une autre forme est hors de portée.

### L2 — Le seuil de support est un choix, pas une preuve
Le seuil par défaut est 3 observations. Un support de 3 reste compatible avec
une coïncidence. Le statut HYPOTHESE signifie « régularité plausible, non
validée », jamais « loi ».

### L3 — Dépendance à la hiérarchie fournie
La classe candidate est l'ancêtre commun le plus spécifique **dans la
hiérarchie fournie**. Si celle-ci est incomplète ou fausse, la candidate
hérite de ses défauts. Une hiérarchie de profondeur 0 donne A_VERIFIER.

### L4 — Aucune découverte de loi scientifique
Les régularités mesurées portent sur des jeux construits pour l'expérience.
Le rapport ne revendique aucune loi, aucune compréhension linguistique, aucune
intelligence générale.

### L5 — Non-réflexivité (héritée de V24)
`x est_un x` n'est pas déduit (test U26 de V24). Une instanciation de règle
sur la classe elle-même peut donc échouer.

### L6 — Héritage des négations conservateur
Sans règle R7 explicite, une négation parente donne `A_VERIFIER`, jamais une
certitude. C'est un choix de prudence : le moteur préfère l'incertitude
déclarée à une conclusion injustifiée.

### L7 — Détection des contradictions limitée aux faits explicites
Le détecteur voit les oppositions entre faits en mémoire. Une contradiction
entre une déduction et un fait est traitée par F1/F2 (CONTREDIT), pas par le
détecteur global.

---

## 2. ANOMALIES DÉTECTÉES ET CORRIGÉES (boucle fermée)

| N° | Anomalie | Cycle | Correction | Test de non-régression |
|---|---|---|---|---|
| A1 | Double comptage d'un sujet contradictoire (couverture + contre-exemple) | 1 | Un sujet compte une fois ; précision = couverture / (couverture + contre) | J3 (évaluateur : 0 écart) |
| A2 | Support sans les négatives (J2 : INSUFFISANT au lieu de PARTIELLE) | 1 | Support = positives + négatives | J2 |
| A3 | Observations de test non enregistrées (précision de test 0,0) | 1 | `tester()` enregistre les observations de test | J6 |
| A4 | Règle de propriété validée inapplicable | 1 | `appliquer_regle` gère les règles de propriété avec F1 | EXP_VALIDATION_HUMAINE, cycle 4.3 |
| A5 | Comptage du journal faux (93 au lieu de 28) | 1 | Comptage limité aux lignes d'expérience | Vérification 14/14 |

Aucune anomalie n'a été dissimulée : les 5 ont été reproduites, diagnostiquées,
corrigées et re-testées avec la suite complète.

---

## 3. ANOMALIES DE L'AUDITEUR (transparence)

| N° | Anomalie | Correction |
|---|---|---|
| B1 | Signature `_evaluer_groupe` modifiée sans mettre à jour l'appel (NameError) | Appel corrigé ; re-test complet |
| B2 | Vérifications J6 placées avant l'enregistrement des observations de test | Bloc de test déplacé avant les vérifications |
| B3 | Comparaison de reproductibilité trop stricte (empreintes hachant les dates) | Exclusion documentée des empreintes ; comptes vérifiés identiques |

**Enseignement :** un outil de vérification doit être vérifié lui-même. Les
anomalies B1–B3 étaient des défauts de l'outil, pas du système — et elles ont
été corrigées comme telles.

---

## 4. QUESTIONS ENCORE OUVERTES

1. Faut-il un seuil de support adaptatif (fonction du nombre de classes) ?
2. Faut-il apprendre de nouvelles relations, ou rester sur les formes actuelles ?
3. Comment traiter une hiérarchie contradictoire (deux parents opposés) ?
4. Faut-il une mesure de confiance graduée plutôt que des statuts discrets ?
5. La transitivité de l'identité (R8) doit-elle rester une règle séparée de la
   symétrie (R6) ? (Décision V25 : oui, tracabilité distincte.)
