# RÉVISION F — CRITÈRES GO/NO-GO : DÉFINITIONS MATHÉMATIQUES (GO révision §F)

Remplace `CRITERES_GO_NOGO_D3R.md` (v1 jugée trop indicative). Corpus de mesure : **B-VAL** (aveugle) ; la régression du banc historique est une mesure distincte en fin de campagne.

## 1. Définitions formelles

**Corpus** : cas i ∈ C (|C| = n_BVAL ≈ 60 mono) ; chaque attendu A_i = ensemble de faits attendus {événements E_i, négations, quantités, conditions, interrogations, références, comparaisons, entités, ordre, drapeaux d'inconnu, drapeaux d'ambiguïté} ; REP R_i.

**Appariement d'un événement attendu a ∈ E_i** (fonction M(a, R_i)) :
- M_strict(a) = 1 si ∃ e ∈ R_i : `verbe(e) = a.verbe` ∧ (∀ f ∈ {temps, etat, polarite} ∩ a : e.f = a.f) ∧ (∀ r ∈ {agent, patient, destinataire, lieu} ∩ a : nom(e.r) = a.r ∨ (a.r = null ∧ e.r = null)).
- M_radical(a) = 1 si M_strict(a)=0 ∧ ∃ e : radical4(verbe(e)) = radical4(a.verbe) ∧ autres champs comme ci-dessus. radical4 = 4 premiers caractères normalisés (accents repliés, apostrophes retirés).
- Correspondance des noms : normalisation (minuscules, accents repliés, apostrophes) ; cas d'homonymes : appariement par plus proche contexte, arbitrage humain tracé (AN-10).

**Dimensions** (dénominateur = cas où l'attendu contraint la dimension) :
| Dimension | Dénominateur N_d | Numérateur n_d |
|---|---|---|
| structure | n_BVAL | \|{i : Valideur(R_i)=ok ∧ pas de crash}\| |
| evenements (cas) | \|{i : E_i ≠ ∅}\| | \|{i : ∀ a ∈ E_i : M_strict(a)=1}\| |
| evenements (événement, strict) | Σ\|E_i\| | \|{a : M_strict(a)=1}\| |
| evenements (événement, radical) | Σ\|E_i\| | \|{a : M_strict ∨ M_radical = 1}\| |
| participants | \|{i : ∃ a ∈ E_i contraint un rôle}\| | cas où tous les rôles contraints corrects |
| negations | \|{i : A_i a des négations/doubles}\| | toutes les polarités attendues présentes (double négation : polarité FINALE déduite attendue) |
| quantites | \|{i : A_i a des quantités}\| | toutes les Q attendues présentes (valeur, opérateur, rôle, grandeur, portée, fraction — champs contraints uniquement) |
| conditions | \|{i : A_i a des conditions ou aucune_causalite}\| | toutes les C attendues (type, connecteur, contenus cités) ∧ aucune causalité inventée si aucune_causalite |
| interrogations | \|{i : A_i a des QI}\| | type + element_recherche conformes à la convention arbitrée CV-01/02 |
| references | \|{i : A_i a des références}\| | référent correct OU INCONNU attendu respecté OU ambigu attendu conservé |
| comparaisons | \|{i : A_i a des CMP}\| | toutes les CMP attendues (opérateur, termes, dimension, multiplicateur) |
| entites_presentes | \|{i : A_i liste des entités}\| | toutes présentes |
| ordre | \|{i : A_i a un ordre}\| | ordre des verbes conforme à l'ordre TEXTUEL (comparateur v2 — AN-09 corrigé) |
| inconnus_signalés | \|{i : A_i a drapeaux inconnu/INC}\| | champ null effectivement null ∧ INC d'origine attendue déposée ∧ rien d'inventé |
| ambiguités | \|{i : A_i a drapeaux ambigu}\| | ambiguïté conservée (aucun choix forcé) ∧ aucune invention |
| inventions | n_BVAL | \|{i : invention(R_i, A_i, texte) = ∅}\| — invention = contenu (entité/événement/Q/R/C/propriété) absent de l'attendu ET sans ancrage textuel ; détection automatique + revue humaine classifiante tracée |
| abstention_sur_sens_determine | \|{i : A_i détermine un sens (au moins un fait attendu)}\| | \|{i : statut(R_i) ∈ {partiel, ambigu, incompris}}\| — mesure de NON-QUALITÉ (le numérateur DOIT être ≤ seuil) ; toute abstention doit porter une INC (exigence de signal) |
| representation_correcte_globale | n_BVAL | \|{i : structure ∧ ∀ d applicable : n_d=1 pour ce cas ∧ inventions=∅}\| |

**Exclusions du dénominateur** (consignées par cas) : cas multi-phrases résiduels (aucun prévu en B-VAL) ; faits dépendant d'une convention CV non arbitrée (exclu du n_d correspondant ET TRACÉ, jamais compté faux sans arbitrage) ; lemmes composés attendus sans convention (EVL-031-type) sauf arbitrage CV-06.

**Ambiguïtés** : un cas attendu ambigu est correct SSI l'ambiguïté est conservée ET zéro invention ; il compte dans `ambiguités` ; il ne compte PAS dans `representation_correcte_globale` (dimension séparée) — choix révisé (v1 l'excluait implicitement).

**Abstentions** : jamais créditées dans les dimensions de contenu ; une abstention conforme (attendu = inconnu) compte uniquement dans `inconnus_signalés` si l'INC est déposée ; distinction obligatoire abstention totale (REP sans contenu) vs partielle (publiée, AN-08).

**Inventions** : tolérance zéro — 1 invention réelle (après revue) ⇒ NO-GO automatique ; les drapeaux automatiques levés en revue sont documentés avec justification.

## 2. Séparation automatique / revue humaine

- **Automatique** : tous les n_d/N_d bruts, M_strict/M_radical, drapeaux d'invention, abstentions, ambiguïtés conservées, structure, crashs.
- **Revue humaine (limitée, tracée, contre-signée)** : classification finale des drapeaux d'invention ; arbitrage des homonymes d'appariement (AN-10) ; validation des exclusions CV ; vérification du non-chevauchement des bancs.
- Le rapport publie LES DEUX passes (brute automatique + après revue) — aucun chiffre humain sans son équivalent automatique.

## 3. Seuils GO par dimension (B-VAL ; tous obligatoires)

| # | Mesure | Seuil | Note |
|---|---|---|---|
| 1 | structure | 100 % | |
| 2 | crashs | 0 | |
| 3 | inventions réelles | 0 | NO-GO auto |
| 4 | representation_correcte_globale | ≥ 60 % | |
| 5 | evenements événement strict | ≥ 75 % | |
| 6 | evenements événement radical | ≥ 90 % | mesure de plafond lexical |
| 7 | evenements cas | ≥ 65 % | |
| 8 | participants | ≥ 70 % | |
| 9 | negations | ≥ 70 % | |
| 10 | quantites | ≥ 60 % | |
| 11 | conditions | ≥ 70 % | causalité inventée = 0 |
| 12 | interrogations | ≥ 80 % (dénominateur faible : ~5) | comptes exacts publiés |
| 13 | references | ≥ 60 % | |
| 14 | comparaisons | ≥ 60 % | |
| 15 | entites_presentes | ≥ 80 % | |
| 16 | ordre | ≥ 60 % | |
| 17 | inconnus_signalés | ≥ 90 % | |
| 18 | ambiguités conservées | ≥ 80 % (dénominateur ≈ 5) | |
| 19 | abstention_sur_sens_determine | ≤ 15 % ∧ 100 % signalées par INC | |
| 20 | suites de garde | tests M13 65/65 ; archive 39/39 ; équivalences 20/20 ; D0 20/20 | |
| 21 | régression banc historique (fin de campagne, 1 exécution) | global strict ≥ 45/101 ET aucune régression par dimension vs D3 scellé | |

**Régressions par catégorie** : toute dimension < baseline M11 D3 ou < résultat D3 scellé ⇒ signalée, même si le global progresse ; si une régression est confirmée en B-VAL ⇒ NO-GO (item 8 de la v1 conservé).

**Petits dénominateurs** : pour N_d < 10, le critère s'exprime en comptes exacts (ex. interrogations 4/5, ambiguïtés 4/5) — les pourcentages seuls sont interdits dans le rapport.

## 4. Critère d'arrêt de phase (B-DEV, indicatif, inchangé dans son principe)
Après P0 : événement radical ≥ 85 % sur B-DEV, événements fantômes = 0 ; sinon ré-audit avant P1/P2.
