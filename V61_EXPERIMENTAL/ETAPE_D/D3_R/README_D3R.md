# D3-R — AUDIT DES ÉCHECS ET PLAN DE CORRECTION DE M13/M14 — INDEX

**Date** : 2026-12-29 · **Statut** : DIAGNOSTIC UNIQUEMENT — aucun module modifié, aucun attendu modifié, aucun gel modifié, aucune nouvelle campagne sur le banc historique, aucun M15 créé (interdictions §8 respectées, vérifiées par empreintes en fin de mission — cf. `PROTECTIONS_D3R.md`).
**Entrée** : `RAPPORT_D3.md` (NO-GO fidélité stricte 20/101) · **Sortie** : diagnostic technique + plan de correction + protocole de re-développement, en attente de décision explicite.

## Correspondance demandes ↔ livrables

| Demande | Fichier |
|---|---|
| §2 Analyse des 7 problèmes (8 champs chacun) | `ANALYSE_7_PROBLEMES_D3R.md` |
| §3 Lemmatisation (priorité absolue) | `ETUDE_LEMMATISATION_D3R.md` |
| §4 Audit des erreurs de structure (attribution M13/M14) | `AUDIT_STRUCTURE_D3R.md` |
| §5 Audit du banc D3 + registre d'anomalies | `AUDIT_BANC_D3R.md` |
| 1. Rapport de diagnostic M13 | `DIAGNOSTIC_M13_D3R.md` |
| 2. Rapport de diagnostic M14 | `DIAGNOSTIC_M14_D3R.md` |
| 3. Tableau des causes racines | `CAUSES_RACINES_D3R.md` |
| 4. Plan de correction par priorité (+ 7. risques de régression) | `PLAN_CORRECTION_D3R.md` |
| 5. Proposition de règles générales | `REGLES_GENERALES_D3R.md` |
| 6. Nouveau protocole de développement et d'évaluation | `PROTOCOLE_DEV_EVAL_D3R.md` |
| 8. Critères quantitatifs GO/NO-GO | `CRITERES_GO_NOGO_D3R.md` |
| 9. Proposition de campagne D3-R | `CAMPAGNE_D3R.md` |
| 10. Protections et empreintes à conserver | `PROTECTIONS_D3R.md` |

## Conclusions principales (aperçu)

1. **Cause racine n°1 (43 non-conformités)** : le lemmatiseur M13 produit des RADICAUX (pas des lemmes) pour toute forme hors tables (« examine »→« exam », « coupée »→« coup », « attends »→« attend ») et une convention imparfait→« +er » fausse pour les 2e/3e groupes (« finissait »→« finisser », « attendaient »→« attender »). M14 consomme ces radicaux sans couche de canonicalisation générale (table manuelle de 96 entrées, calée sur le banc de développement D2).
2. **M13 détruit des mots** : le tokenizer perd « œ » (classe de caractères sans U+0153) → « sœurs »→« s »+« urs » ; la catégorisation transforme TOUT mot en « -e » en forme verbale ambiguë (« école »→événement « ecol ») et n'a ni catégorie nom propre ni adverbe (« Pout »→« po », « Saint-Louis »→« saint-lou », « Soudain »→participant).
3. **M14 abstient mais n'invente pas** (0 invention réelle en D3) ; ses gardes anti-fantômes laissent passer les radicaux plausibles (« pu », « ecol », « po », « cher », « desormer ») faute de politique « nominal d'abord ».
4. **Conventions moteur ↔ banc divergentes** (QI oui_non/fait, grandeur poids vs autre, rôle distribuee, état eventuel des subordonnées futures) — à réconcilier par règles déclarées lors d'une campagne autorisée, jamais en touchant les attendus historiques.
5. **Méthode** : le banc de développement D2 (20 phrases, vocabulaire proche des tables développées) a créé un ajustement implicite ; le nouveau protocole impose deux bancs inédits (développement élargi + validation dont les attendus sont contrôlés par une autre personne que l'auteur), le banc D3 historique restant réservé à la régression finale.

**Point d'arrêt** : ce dossier est livré pour décision ; aucune correction ne commence sans nouvelle autorisation explicite et une campagne clairement identifiée (`CAMPAGNE_D3R.md`).
