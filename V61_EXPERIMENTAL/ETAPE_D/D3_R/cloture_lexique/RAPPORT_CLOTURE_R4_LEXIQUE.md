# CLÔTURE DOCUMENTAIRE — R4 COMPLÈTE, « DOUTRE », EXCEPTIONS · LEXIQUE MEC-LLM

**Date :** 2026-12-29 · **Nature :** audit linguistique et correction documentaire EXCLUSIVEMENT — aucun moteur testé ou modifié, aucune campagne lancée, phase 1 D3-R non démarrée, journal historique non modifié (le présent dossier tient lieu d'enregistrement).
**Versions :** v1.0.0 (historique, `8d887a6462a66718…`), v1.0.1 (audité, `3a4cf52d82b3a60a…`), v1.0.2-CANDIDAT (audité, `bae136e13cda8498…`) — **toutes préservées telles quelles** ; candidate nouvelle : **v1.0.3-CANDIDAT** (`e572e18a90647c84…`, 980 entrées) — corrections effectivement nécessaires (doutre, lamenter, doctrine R4), donc produite conformément à la mission.

---

## 1. Protections

Sauvegarde vérifiable AVANT toute correction : `sauvegardes/cloture_lexique_2026-12-29/` (16 fichiers + `MANIFESTE_AVANT_CLOTURE.json` : v1.0.0, v1.0.1, v1.0.2, M11, M12, M13, M14, bancs 130/D0/B-DEV/B-VAL, comparateur, schéma, journal). Vérification finale : **16/16 inchangés** (cf. `MANIFESTE_SHA256_V1_0_3.json`). Aucun test moteur lancé.

## 2. R4 complète (critère, exceptions, exemples, sources, cas rares)

**Critère grammatical (conjoint — nécessaire ; le classement des cas non courants exige de plus une attestation lexicographique) :**
- **Premier groupe** : infinitifs en `-er`, à l'exception de `aller` (3ᵉ groupe).
- **Deuxième groupe** : infinitif en **-ir** (jamais -ire) **ET** participe présent en **-issant** (radical + iss-, paradigme de finir) **ET** hors liste d'exceptions. **La terminaison -ir seule ou le participe présent -issant seul NE SUFFISENT JAMAIS.**
- **Troisième groupe** : tous les autres verbes.

**Exceptions et contre-exemples documentés (avec sources consultables) :**

| Verbe | Participe présent | Groupe correct | Pourquoi le critère simple échoue | Source |
|---|---|---|---|---|
| maudire | **maudissant** (-issant !) | **3ᵉ** | infinitif en **-ire** ; « se conjuguer comme finir » n'implique PAS le 2ᵉ groupe | Académie 9ᵉ conjuguer/A9M1401 ; BDL-OQLF (« maudire, même s'il se termine par -re et appartient au troisième groupe, se conjugue comme finir ») |
| haïr | haïssant | **2ᵉ** | cas -ïr ; tréma perdu au singulier (il hait) ; exception conservée au 2ᵉ groupe | Académie 9ᵉ A9H0071 ; ConjugArt |
| ouïr | **oyant** (PAS « ouïssant ») | **3ᵉ** | ancien, défectif ; le « ouïsse » du subjonctif imparfait ne doit jamais être pris pour un participe présent | Académie 9ᵉ A9O0956 ; ConjugArt |
| bouillir | bouillant | **3ᵉ** | -ir sans -issant | Académie 9ᵉ A9B1738 |
| faillir | faillant | **3ᵉ** | -ir sans -issant | paradigme (rare — participe à confirmer) |
| assaillir | assaillant | **3ᵉ** | -ir sans -issant | paradigme |
| tressaillir | tressaillant | **3ᵉ** | -ir sans -issant | paradigme |
| aller | — | **3ᵉ** | seul infinitif -er du 3ᵉ groupe | grammaire standard (BDL) |

**Exemples positifs (2ᵉ groupe correctement identifié)** : finir (finissant), choisir (choisissant), bénir (bénissant), salir (salissant — Académie A9S0257), jaillir (jaillissant), moisir (moisissant — Académie A9M2513), épanouir (épanouissant — Académie A9E2106).

**Cas rares et anciens** : ouïr, seoir, forfaire, faillir, assaillir, tressaillir, clore, enclore, paître, émoudre — toute entrée rare en -ir n'est classée 2ᵉ que si le participe présent -issant ET l'attestation lexicographique du 2ᵉ groupe sont établis ; sinon 3ᵉ ou abstention.

**Règle de conduite (anti-classement-automatique)** : jamais de classement par terminaison ou par une seule forme ; (1) critère conjoint, (2) liste d'exceptions, (3) validation lexicographique pour tout verbe rare, (4) abstention en cas de doute (R5). Cette doctrine est inscrite dans la métadonnée `regles.R4` de la v1.0.3 et sera la référence de la cascade R-GR2 en phase 1.

**Sources** : Académie 9ᵉ éd. (A9M1401, A9O0956, A9H0071, A9B1738, A9S0257, A9E2106, A9M2513, A9E1099) ; BDL/OQLF vitrinelinguistique.oqlf.gouv.qc.ca (Groupes de verbes) ; ConjugArt (Portail linguistique du Canada) ; TLFi/CNRTL ; Littré ; Larousse ; Wiktionnaire. Aucune référence inventée ; limites déclarées (§5).

## 3. « DOUTRE » — contradiction historique résolue

**L'inspection antérieure était exacte : « doutre » était présent dans les données de v1.0.0, v1.0.1 ET v1.0.2 (3ᵉ groupe)** — le rapport d'audit complémentaire affirmait à tort son retrait ; la métadonnée `nettoyage_v2.supprimes` de la v1.0.0 revendiquait un retrait **jamais exécuté**. Origine reconstituée : normalisation silencieuse (`strip()`) qui a renommé « doutre » → « doutre » et fait échapper l'entrée à la suppression ciblée ; métadonnée écrite sans vérification post-opération ; audit fondé sur la métadonnée. Chaîne complète, empreintes et verdict : `RECONCILIATION_HISTORIQUE_DOUTRE.md`. **« doutre » est retiré en v1.0.3** (entrée non verbale, aucune attestation) ; l'historique n'a PAS été modifié (la correction de l'erreur du rapport d'audit est faite EN AVANT par le présent document).

## 4. Audit des exceptions (livrable `AUDIT_EXCEPTIONS_VERBES_IR.csv`)

227 verbes en -ir/-ïr/-ire (bases et formes réfléchies) examinés un par un : participe présent, critères R4, verdict.
- **Les 8 verbes de la mission** : maudire 3ᵉ ✓ · haïr 2ᵉ ✓ · finir 2ᵉ ✓ · choisir 2ᵉ ✓ · bouillir 3ᵉ ✓ · faillir 3ᵉ ✓ · assaillir 3ᵉ ✓ · tressaillir 3ᵉ ✓.
- **Découverte correctrice** : le participe présent d'ouïr est **oyant** (ConjugArt/A9O0956) — « ouïssant » est un subjonctif imparfait, pas un participe ; la v1.0.2 n'avait PAS de donnée fausse sur ce point (ouïr en 3ᵉ), mais la doctrine doit l'expliciter — fait.
- **Participes présents à confirmer (3)** : falloir (« fallant » contesté/rare), forfaire (participe incertain), seoir (« séant » = adjectif) — marqués `a_confirmer`, aucune forme inventée.
- **Notes documentées** : ressortir = 3ᵉ au sens courant, existe aussi au 2ᵉ groupe au sens juridique (ressortissant à) — sens rare non couvert, abstention ; fleurir = 2ᵉ (passé simple littéraire fleurître = curiosité sans effet de groupe) ; défaire/refaire = paradigme faire.
- **Cohérence pronominale** : base « lamenter » ajoutée (usage non réfléchi attesté — TLFi « lamenter la mort de qqn » [Chateaubriand] ; Académie 9ᵉ A9L0188 v. intr. rare et pron.) → **R1 complète** : aucune base manquante hors liste R2 (moquer, repentir, souvenir, blottir, évanouir, enfuir, enquérir — chacune documentée ; blottir = pronominal uniquement selon l'Académie A9B1408).

## 5. Validation documentaire des 980 entrées (livrable `TABLEAU_FINAL_VERIFICATION_LEXIQUE.csv`)

980 lignes — niveau de vérification explicite par entrée (aucune prétention d'exhaustivité externe) :

| Niveau | Entrées | Lecture |
|---|---|---|
| source_lexicographique_consultee | 16 | bouillir, haïr, maudire, ouïr, émoudre, moisir, se moisir, salir, épanouir, s'épanouir, se blottir, lamenter, se lamenter, souder, soucier, se soucier |
| paradigme_grammatical_verifie | 740 | g1 (règle -er vérifiée, exception aller hors g1 ✓) + g2 (-ir + -issant vérifié par paradigme) |
| expertise_interne | 221 | irréguliers/g3/pronominaux courants |
| a_confirmer | 3 | seoir, forfaire (anciens — vérification externe recommandée avant usage en validation), s'évanouir (base R2) |

Statuts : verbe attesté courant 908 · rare 22 · rare/ancien 1 (paître) · forme pronominale 49. Rares et anciens étiquetés dans les métadonnées (`statuts_usage_annotes`). **Limites déclarées** : Wiktionnaire non consulté spécifiquement pour soudager/doutre ; évanouir sans source capturée ; l'exhaustivité du lexique n'est pas prouvée (principe d'abstention R5) ; « absence dans un dictionnaire ≠ inexistence » appliqué (émoudre, moisir conservés).

## 6. Contrôles comptables (script indépendant)

| Contrôle | Résultat |
|---|---|
| Total v1.0.3 | **980 = 980** (déclaration = réalité, reproduite par diff ensembliste) |
| Par groupe | irréguliers 188 · 2ᵉ 94 · 3ᵉ 34 · 1ᵉʳ 615 · pronominaux 49 |
| Diff v1.0.2 → v1.0.3 | −doutre (3ᵉ) +lamenter (1ᵉʳ) — 2 opérations individualisées + doctrine R4 (métadonnée) |
| Doublons exacts / normalisés / inter-groupes | 0 / 0 / 0 |
| Formes réfléchies dans les groupes | 0 |
| Bases manquantes hors R2 | **aucune** (lamenter résolu) |
| Cohérence métadonnées | totaux, groupes, règles R1-R5/H13, sources, leçons — cohérents et vérifiés par le script |
| Équation | 980 = 980 (v1.0.2) − 1 + 1 ✓ |

## 7. Livrables et empreintes

`RAPPORT_CLOTURE_R4_LEXIQUE.md` · `AUDIT_EXCEPTIONS_VERBES_IR.csv` (227 lignes) · `RECONCILIATION_HISTORIQUE_DOUTRE.md` · `TABLEAU_FINAL_VERIFICATION_LEXIQUE.csv` (980 lignes) · `MANIFESTE_SHA256_V1_0_3.json` · `lexique_infinitifs_v1_0_3_CANDIDAT.json` (`e572e18a90647c84…`) + empreinte. Données : `_doutre_traces.json`. Sauvegarde : `sauvegardes/cloture_lexique_2026-12-29/`.

## 8. Critères de sortie (état)

| Critère | État |
|---|---|
| R4 distingue paradigmes et exceptions | ✓ (critère conjoint + 8 exceptions documentées + règle de conduite) |
| maudire correctement classé | ✓ (3ᵉ, source Académie/BDL) |
| haïr correctement classé | ✓ (2ᵉ, annotation) |
| bouillir correctement classé | ✓ (3ᵉ depuis v1.0.2, source Académie) |
| contradiction doutre résolue ou qualifiée | ✓ résolue sur les faits (présence réelle dans les 3 versions ; retrait jamais exécuté ; origine reconstituée, une étape inférée déclarée) |
| 980 entrées comptablement vérifiées | ✓ (script indépendant, diff exact) |
| aucune anomalie connue dissimulée | ✓ (3 à-confirmer + limites sources + erreur du rapport d'audit exposée) |
| empreintes des fichiers protégés inchangées | ✓ 16/16 |

## 9. Verdict (point d'arrêt)

**La candidate v1.0.3 est recommandée pour APPROBATION SOUS RÉSERVE :**
- Toutes les anomalies connues sont corrigées ou documentées ; R4 est linguistiquement complète et non automatisable par terminaison ; la comptabilité est exacte ; les protections sont intactes.
- **Réserves documentées (non dissimulées)** : 3 entrées à confirmer (seoir, forfaire, s'évanouir-base) ; 3 participes présents à confirmer (falloir, forfaire, seoir) ; limites de couverture externe déclarées ; l'absence de contrôleur indépendant qualifie toute validation comme « NON INDEPENDANTE — ÉVALUATION INTERNE ».
- **Aucune approbation automatique** : la décision appartient au décideur. Si la v1.0.3 est approuvée comme ressource de validation, les réserves ci-dessus devront figurer dans tout usage (documentation et rapport final D3-R). La phase 1 D3-R reste bloquée.

## 10. Décisions attendues
1. Approuver / corriger / rejeter la **v1.0.3-CANDIDAT** (980 entrées, `e572e18a90647c84…`) — aucun remplacement automatique de v1.0.0/v1.0.1/v1.0.2 n'est effectué.
2. Le cas échéant, arbitrer les 3 points « à confirmer » (seoir, forfaire, évanouir) ou les laisser en abstention documentée.
3. Confirmer (ou non) l'ouverture de la phase 1 D3-R — la cascade R-GR2 appliquera la R4 complète telle qu'écrite.
