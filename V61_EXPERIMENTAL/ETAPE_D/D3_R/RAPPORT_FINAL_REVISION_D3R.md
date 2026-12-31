# RAPPORT FINAL DE RÉVISION D3-R (GO révision §7.8)

**Date** : 2026-12-29 · **Mission** : révision du dossier D3-R avant autorisation — DIAGNOSTIC/CONCEPTION uniquement · **Conformité** : aucun module Python modifié, aucun attendu/banc/gel historique modifié, aucun M15, aucune campagne sur le banc historique, aucune correction P0-P3 commencée (vérifications §5) · **Réserve permanente** : résultats rapportés par Arena AI, non reproduits indépendamment.

## 1. Livrables produits (8)

`ETAPE_D/D3_R/` : `REVISION_LEMMATISATION_D3R.md` · `REVISION_H02_GARDES_D3R.md` · `REVISION_PROTECTION_TESTS_D3R.md` · `REVISION_INDEPENDANCE_BVAL_D3R.md` · `REVISION_CRITERES_GO_NOGO_D3R.md` · `REVISION_PROTOCOLE_DEV_EVAL_D3R.md` · `DECISION_TECHNIQUE_OPTION_A_B_D3R.md` · `RAPPORT_FINAL_REVISION_D3R.md` (ci-présent). Les documents v1 restent en place (historique) ; les révisions les remplacent dans les références croisées.

## 2. Corrections apportées aux documents

| A | Lemmatisation | Lexique de validation des infinitifs ajouté : un lemme n'est confirmé que si radical+suffixe est un infinitif ATTESTÉ (`attender`/`finisser` rejetés) — répond à l'exigence « pas un radical plausible » ; cascade ordonnée R-IRREG→R-GR2→R-RE3→R-VF→R-GR1→R-PP3→R-FUT→R-INFIN ; abstention formelle ; sortie canonique {forme_originale, temps, radical, candidats, alternatives, abstention} ; la couche re-analyse la forme (M13 rate `rend`, `vis` — sondes) ; corruptions `repaer/prépaer` supprimées ; tableau de couverture des 29 radicaux D3 établi sur sondes réelles. |
| C | H-02 | Procédure contextuelle à 7 indices hiérarchisés (morphologie, déterminants, GN, position, accords, contexte, interprétations concurrentes) — plus aucune liste de mots pour l'arbitrage nom/verbe ; listes fermées limitées aux classes grammaticales fermées ; 15 exemples positifs/négatifs (livre, guide, aide, chants, table/tabler, peuple/peupler, vis, nourrissons…) avec l'indice décisif et le sort des ambiguïtés. |
| D | Tests | 39 tests M14 = référence historique INVIOLEBLE (v1 prévoyait de « re-déclarer » des attendus — RETIRÉ) ; archive gelée module+tests re-exécutable 39/39 ; nouvelle suite `mec_tests_m14_d3r.py` séparée ; tableau de comparaison obligatoire pour tout verdict modifié (justifié par règle H-x, jamais édité dans le fichier historique). |
| E | B-VAL | Matrice de responsabilités (le contrôleur est le SEUL signataire des attendus) ; séquence de scellement en 5 étapes avec déclaration écrite de l'auteur ; si aucun contrôleur : qualification « NON indépendante » OBLIGATOIRE (formulation fournie) — jamais d'indépendance artificielle ; limite mécanique d'accès assumée (garantie procédurale). |
| F | Critères | Chaque mesure définie : numérateur, dénominateur, fonction d'appariement M_strict/M_radical, exclusions tracées (faits sous convention CV non arbitrée exclus et TRACÉS), ambiguïtés (dimension séparée, conservation exigée), abstentions (mesure de NON-qualité ≤15 %, total/partiel, signal INC obligatoire), inventions (zéro, détection auto + revue classifiante) ; seuils par dimension ; petits dénominateurs en comptes exacts ; séparation claire automatique/revue humaine (les deux passes publiées). |
| G | Protocole | Non-chevauchement vérifié mécaniquement (normalisation + intersections vides, re-jouées en fin de campagne) ; empreintes par artefact avec responsables et matrices de visibilité ; banc 130 = UNE régression finale, chiffres interdits dans les artefacts de travail. |
| B | Option A/B | Vérifié par sondes : M14 reçoit la phrase originale (preuve par signature) mais `texte_source=None` dans la REP (lacune notée) ; œ perdu APRÈS tokenisation (`sœurs→s+urs`, `cœur→c+ur`, « — » perdu aussi) — normalisation post-tokenisation IMPOSSIBLE ; prévention AVANT l'appel M13 démontrée (M14 a `texte`) ; conclusion honnête : l'Option A ne répare PAS M13, elle prévient côté M14 (H-03 v2 + traçabilité) ; décision DISTINCTE proposée : DA (prévention) recommandée pour la campagne, DB (révision ciblée du tokenizer M13 : œ/Œ, ponctuation, nom_propre_probable, `puis`) en autorisation séparée, recommandée avant D4. |

## 3. Points restant NON résolus (décisions requises avant toute campagne)

1. **Contrôleur indépendant** non désigné — sans lui, l'évaluation sera déclarée NON indépendante (procédure dégradée documentée).
2. **DB ou non** : révision ciblée du tokenizer M13 — décision séparée du décideur (recommandée avant D4).
3. **Arbitrage des conventions CV-01→CV-07** (QI, grandeur poids, rôle distribuee, état eventuel des subordonnées futures, lemme composé, dimension multiplicateur) — décisions humaines, jamais contournées.
4. **Lexique d'infinitifs** (~1 200–1 500, ressource générale fermée, versionnée) : taille, source et contrôle à approuver.
5. La compensation « texte traité ≠ texte source » (pré-normalisation) reste une divergence de trace à assumer (REP doit logger les deux).

## 4. Risques techniques (révisés)

1. **Abstentions excessives** du lemmatiseur validé (verbes rares hors lexique) — mesuré par seuils ; extension du lexique possible (versionnée, hors banc).
2. **Sous-génération des gardes H-02 v2** (vrais verbes bloqués) — chaque garde testée positive ET négative ; mesure de rappel sur B-DEV.
3. **Régression « que »** (connecteurs/comparaisons) — équivalences 20/20 à chaque patch concerné (risque déjà matérialisé deux fois).
4. **Ondes de choc des conventions** (CV) — arbitrages en fin de campagne, un par un, comparaison ancienne/nouvelle obligatoire.
5. **Biais de ressource** : le lexique introduit une dépendance à une liste fermée — gouvernance déclarée (H-13 : aucune entrée justifiée par un cas de banc).
6. **Traçabilité** : REP sans texte_source aujourd'hui — prérequis de campagne (logger source/traité).

## 5. Vérifications de conformité de la mission (exécutées à l'instant)

- M13 `085ba302…` ✓ inchangé · M14 `e6b2c0c0…` ✓ inchangé · M11/M12/noyau/garde/mémoire ✓ (gels re-vérifiés) · schéma `6d93c156…6bfc` ✓ · banc v1.0.1 + manifeste + témoin ✓ intouchés · comparateur D3 `86be7349…` ✓ inchangé · tests M13 **65/65** ✓ · tests M14 **39/39** ✓ (exécutés contre les modules gelés — autorisé, ce ne sont pas des campagnes).
- Banc historique : NON exécuté pendant cette mission (sondes uniquement sur phrases nouvelles ; aucune lecture d'attendus du banc nécessaire — le matériau D3 provient des traces scellées).
- Aucun fichier `.py` modifié ; seuls des documents `.md` ont été écrits dans `ETAPE_D/D3_R/`.

## 6. Dépendances et prérequis de la future campagne

Dépendances : décisions §3 (contrôleur, DA/DB, CV, lexique) ; désignation datée de la campagne. Prérequis : autorisation explicite citant le protocole révisé ; création des bancs B-DEV/B-VAL + gels ; règles H v2 déclarées au journal AVANT implémentation ; archive des tests/module gelés ; sauvegarde d'état complète avant la première correction.

## 7. Recommandation GO / NO-GO (argumentée)

**Recommandation : GO CONDITIONNEL pour lancer la campagne de correction (D3-R phase 0→5), sous les conditions cumulatives suivantes :**
1. désignation effective d'un contrôleur indépendant (sinon : campagne possible mais rapport obligatoirement qualifié NON indépendant — le seuil « représentation correcte ≥ 60 % » garde sa valeur technique mais ne vaut pas validation externe) ;
2. décision explicite DA et/ou DB sur le tokenizer (DA recommandée pour la campagne ; DB recommandée AVANT D4, pas nécessaire pour D3-R) ;
3. arbitrage des 7 conventions CV AVANT la phase 4 (peut rester ouvert au lancement) ;
4. approbation du lexique d'infinitifs et des seuils GO/NO-GO révisés ;
5. aucune correction avant les règles H v2 déclarées et les bancs gelés (ordre du protocole).

**Argumentation** : le diagnostic est stable et révisé (causes racines démontrées par sondes ; méthode de correction générale, sans banc-fitting ; protection des acquis complète — tests historiques inviolables, bancs scellés) ; le risque principal (lemmatisation) dispose d'un mécanisme à abstention honnête plutôt que de fabrication de certitude, conforme à la doctrine du projet ; les critères quantitatifs sont désormais non-ambigus. Le NO-GO actuel de D3 (20/101) ne justifie pas de conserver un moteur non corrigé, et le protocole révisé rend la correction contrôlable. **Point d'arrêt : ce rapport est livré pour décision — aucune campagne, aucune correction, aucun code ne démarre sans la nouvelle autorisation explicite du décideur.**
