# RAPPORT D4 — ACQUISITION DE CONNAISSANCES DEPUIS DES TEXTES FRANÇAIS

**Date :** 31 décembre 2026 · **Emplacement :** `RECHERCHE_D/d4/` · **Statut :** chaîne complète opérationnelle, 11/11 tests PASS
**Pré-requis vérifiés :** moteur D2 inchangé (`8859c67bfc69c2d1`), sceaux D2/D2-ter intacts, espace E 269/269.

## 1. Chaîne construite (fichier : `acquisition_d4.py`)

```
TEXTE → SEGMENTATION (offsets conservés)
      → ANALYSE H1 (front-end verrouillé, jamais modifié)
      → REPRÉSENTATION STRUCTURÉE (fragments contractuels)
      → EXTRACTION DE CANDIDATS (traçabilité 11 champs)
      → MÉMOIRE e1 (TOUJOURS statut hypothese, confiance ≤ 0.4)
      → RELATIONS e2 (ASSOCIATION candidates — JAMAIS CAUSALITE sans mécanisme)
      → INCONNUES e3 (déclarées, priorisées)
      → VUE e7 (récupération multi-entrées fonctionnelle)
```

**Traçabilité obligatoire par candidat (11 champs du mandat) :** identifiant unique global, texte source, emplacement (document/phrase/offsets), représentation structurée, provenance (document, date, titre, span justificatif, version moteur), date d'acquisition, statut épistémique, règles d'extraction appliquées, incertitudes, contradictions, historique de validation.

## 2. Discipline épistémique implémentée (l'essentiel du mandat)

| Type de fragment | Niveau D4 | Statut e1 | Jamais |
|---|---|---|---|
| FAIT / NEGATION / PROPRIETE | `rapportee` | `hypothese` (conf. 0.4) | jamais `validee` |
| REGLE_CANDIDATE | `hypothese` | `hypothese` (conf. 0.3) | jamais appliquée |
| FAIT avec argument `x` / AMBIGU | `incomplete` | `hypothese` (conf. 0.2) | jamais complété |
| INCONNU | `inconnue` | registre + e3 seulement | jamais un fait |
| FAIT+NEGATION même assertion | `conflit` marqué | les 2 côtés conservés | jamais résolu |

**Test d'invariant global :** après TOUS les scénarios, zéro statut `validee`, zéro `refutee`, tout en `hypothese`, confiance ≤ 0.41. **Une information extraite d'un texte ne devient jamais automatiquement une vérité — vérifié programmatiquement.**

## 3. Les 10 scénarios du mandat (documents réellement rédigés dans `documents_d4/`)

T1 texte simple · T2 multipropositions · T3 négations (zéro fait positif issu des phrases niées) · T4 conditionnel (règle candidate, zéro fait) · T5 contradictoire (contradiction conservée, résolution=AUCUNE) · T6 inconnues (vournel traçable, bazouiller jamais un fait) · T7+T8 même sujet/dates différentes (2 occurrences, 2 dates, aucune écrasement) · T9 synonymes passive/nominalisation → même identité conceptuelle `arroser(serre_A)` · T10 non vérifiable (lune/vournelage → inconnue, jamais e1-fait).

**Résultats : 11/11 PASS** (fichier `resultats_D4.json`, export mémoire `export_e1_doc05.json`).

## 4. Anomalies et corrections (boucle 9-11 du mandat)

1. `MoteurQuestionsHypotheses()` exige la mémoire en argument → plomberie corrigée.
2. **Bug réel détecté par T7 : identifiants de candidats collisionnaient entre documents** (compteur réinitialisé par document → deux `C-0001`). Corrigé par compteur partagé par exécution ; reproductibilité vérifiée (2 exécutions identiques).

## 5. Limites déclarées

- Le domaine est celui du lexique scellé D2 (serre) ; sur un domaine neuf, H1 produit des INCONNU — comportement correct mais couverture limitée (les 9 familles d'échecs D2-ter s'appliquent).
- La reliure e2 reste au niveau ASSOCIATION : la promotion éventuelle en CAUSALITE exige un mécanisme vérifié (e5) — volontairement hors D4.
- L'étape e5→e4→e6 de la chaîne (validation expérimentale → autoévaluation → décision) est conçue mais non automatisée dans ce premier cycle : la promotion de statut reste une opération séparée, jamais automatique.
- Sandbox sans LLM réel : l'analyse H1 est symbolique ; l'adaptateur LLM (Phase 5 du mandat) est la prochaine interface prévue, sans exécution simulée déguisée en réelle.

## 6. Prochaine tâche exécutable (déterminée)

**D5 — abstraction** : banc d'abstractions scellé AVANT prototypes ; bibliothèque de règles génériques (variables, limites de validité, exceptions, refus de généraliser) ; transfert sur domaines neufs ; distinction ressemblance lexicale ≠ analogie structurelle ≠ identité de mécanisme. Puis D6 interactif, adaptateur LLM, intégration globale.
