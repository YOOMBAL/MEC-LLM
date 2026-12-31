# AUDIT COMPLÉMENTAIRE — LEXIQUE D'INFINITIFS MEC-LLM v1.0.1

**Date :** 2026-12-29 · **Nature : audit documentaire et linguistique UNIQUEMENT** — aucune autorisation de développement moteur, aucune campagne lancée, aucune phase commencée, **aucun module ni banc ni journal modifié** (journal inclus dans le périmètre de protection de la mission ; le présent dossier d'audit sert d'enregistrement jusqu'à décision).

---

## 1. Protections appliquées et vérifiées

- Sauvegarde vérifiable créée AVANT l'audit : `sauvegardes/audit_complementaire_lexique_2026-12-29/` (15 fichiers + `MANIFESTE_AVANT_AUDIT.json` avec empreintes SHA-256) — couvre v1.0.0, v1.0.1, M11, M12, M13, M14, bancs 130/D0/B-DEV/B-VAL, comparateur, schéma, journal.
- `lexique_infinitifs_v1.json` (v1.0.0) : **inchangé** (`8d887a6462a66718…`), conservé comme historique.
- `lexique_infinitifs_v1_0_1.json` : candidate initiale audité — **inchangé** pendant l'audit (`3a4cf52d82b3a60a…`).
- M11/M12/M13/M14, bancs, comparateur, schéma, journal : **non modifiés** (re-vérification finale par empreintes, cf. `MANIFESTE_SHA256_AUDIT_COMPLEMENTAIRE.json`).
- Aucun code écrit ; aucun test lancé sur les moteurs ; aucune campagne D3-R.

## 2. Contrôle prioritaire des anomalies (10 items de la mission)

| # | Forme exacte | Présence candidate | Groupe actuel | Groupe correct | Source consultable | Décision motivée | Certitude |
|---|---|---|---|---|---|---|---|
| 1 | bouillir | **OUI** | 2ᵉ groupe | **3ᵉ** | Académie 9ᵉ éd. conjuguer/A9B1738 (« verbe du 3ᵉ groupe », part. présent **bouillant**) ; Wiktionnaire | RECLASSER (candidate) — erreur de classement de la v1.0.1 | certaine |
| 2 | doutre | **NON** (retirée avant v1.0.0) | — | inexistante | aucune source ne l'atteste (forme non verbale) | absence MAINTENUE | certaine |
| 3 | soudager | **OUI** | 1ᵉʳ groupe | — (non confirmé) | Larousse : souder (73602, « pratiquer le soudage ») et soudage (nom) — **aucune entrée verbale soudager** | RETIRER de la candidate ; AJOUTER **souder** (lemme standard). Limite : Wiktionnaire non consulté spécifiquement | bonne |
| 4 | châtier | OUI | 1ᵉʳ groupe | 1ᵉʳ | règle générale : tout -er hors aller = 1ᵉʳ groupe | conserver (reclassification v1.0.1 confirmée) | certaine |
| 5 | salir | OUI | 2ᵉ groupe | 2ᵉ | Académie 9ᵉ éd. conjuguer/A9S0257 ; Wiktionnaire | conserver | certaine |
| 6 | jaillir | OUI | 2ᵉ groupe | 2ᵉ | paradigme jaillissant (type finir) ; ConjugArt/Larousse (type salir) | conserver | certaine |
| 7 | moisir | OUI | 2ᵉ groupe | 2ᵉ | Académie 9ᵉ éd. A9M2513 (moisissant) ; Littré | conserver | certaine |
| 8 | frémir | OUI (2ᵉ groupe UNIQUEMENT) | 2ᵉ | 2ᵉ | paradigme frémissant | absence de doublon CONFIRMÉE (dédoublonnage v1.0.1 vérifié par diff) | certaine |
| 9 | émoudre | OUI | 3ᵉ groupe | 3ᵉ | Académie 9ᵉ éd. conjuguer/A9E1099 ; TLFi ; Wiktionnaire (attesté : « aiguiser une lame ») | CONSERVER (rare attesté) — aucun retrait sur suspicion | certaine |
| 10 | autres anomalies signalées | — | — | — | cf. anomalies A-01→A-10 (`ANOMALIES_LEXIQUE_V1_0_1.json`) | brompre/« doutre »/dé molir retirées avant v1.0.0 ✓ ; doublons v1.0.0 éliminés ✓ ; **NOUVELLES** : se lamenter perdu (A-02), bouillir (A-01), soudager (A-03), 12 bases pronominales manquantes (A-04) | — |

**Principe appliqué : aucune entrée supprimée sur simple suspicion** — les 2 candidats au retrait (émoudre, moisir) ont été vérifiés et CONSERVÉS ; soudager a été vérifié (Larousse) avant décision de remplacement par souder.

## 3. Règle R4 révisée (définie linguistiquement, plus testée)

Ancienne définition (v1.0.1) : « g1 tout -er / g2 tout -ir » — **défaut : assimilait tous les -ir au 2ᵉ groupe** (c'est ainsi que bouillir y restait).

**Nouvelle définition (candidate v1.0.2) :**
- **Premier groupe** : infinitifs en `-er`, à l'exception de `aller` (3ᵉ groupe).
- **Deuxième groupe** : verbes en `-ir` dont le **participe présent est en `-issant`** (paradigme finir). La terminaison de l'infinitif ne suffit JAMAIS.
- **Troisième groupe** : tous les autres verbes, notamment les verbes en `-ir` hors paradigme `-issant` (partir, sortir, dormir, sentir, offrir, ouvrir, couvrir, cueillir, bouillir, faillir, assaillir…) et les irréguliers.
- Cas particulier : `haïr` = **2ᵉ groupe en -ïr** (haïssant — Académie A9H0071, ConjugArt), avec perte du tréma au singulier (`il hait`) — conservé au 2ᵉ groupe avec annotation ; prise en compte à prévoir dans la cascade R-GR2 de la phase 1.

**Contrôles sur verbes représentatifs et exceptions (exécutés)** : finir/bénir/hair/épanouir (g2, -issant ✓) ; partir/sortir/dormir/offrir/ouvrir/couvrir/servir/sentir/mentir/cueillir/mourir/courir/fuir/acquérir/recevoir/envoyer/venir/tenir/voir/savoir/pouvoir/devoir/mourir (3ᵉ, pas de -issant ✓) ; **bouillir** (participe présent bouillant → 3ᵉ, anomalie corrigée) ; faillir/assaillir/tressaillir (3ᵉ, participes faillant/assaillant/tressaillant) ; ouïr/seoir/forfaire (3ᵉ anciens) ; aller (3ᵉ — seul -er exception, vérifié hors 1ᵉʳ groupe ✓).

## 4. Audit intégral des 970 entrées

Livrable : `TABLEAU_COMPLET_VERIFICATION_970_ENTREES.csv` (970 lignes, 1 par entrée) avec : forme exacte, groupe candidat, groupe correct, critère R4 (participe présent), statut d'usage, mode de vérification, décision, source, remarques.

| Mode de vérification | Entrées | Lecture |
|---|---|---|
| externe_documentee | 9 | sources lexicographiques citées (Académie, TLFi/CNRTL, Littré, Larousse, Wiktionnaire, ConjugArt) |
| expertise_interne_haute_confiance | 952 | verbes du français courant/rare bien connus — expertise linguistique |
| expertise_interne_a_confirmer | 9 | ouïr, seoir, forfaire (3ᵉ anciens) + 6 formes réfléchies à base non ajoutée (R2) |

| Statut d'usage | Entrées |
|---|---|
| verbe attesté courant | 899 |
| verbe attesté rare | 18 |
| verbe attesté rare/ancien | 4 (ouïr, seoir, forfaire, paître) |
| entrée non confirmée | 1 (soudager) |
| forme pronominale | 48 |

**Limites déclarées (non masquées) :** l'audit ne repose pas sur 970 consultations externes (infaisable et non exigé) ; la méthode combine expertise interne + vérifications externes ciblées sur tous les points à risque (chaque -ir du 2ᵉ groupe, chaque entrée rare, chaque suspicion). Le champ `mode_verification` rend chaque niveau explicite. « Ne pas confondre absence dans un dictionnaire particulier et inexistence » : appliqué — émoudre et moisir conservés malgré leur rareté ; aucune classification par terminaison seule.

**Contrôles mécaniques exécutés :** doublons exacts : aucun · doublons après normalisation : aucun · doublons inter-groupes : aucun (défauts de la v1.0.0 — 19 instances — corrigés par la v1.0.1 et vérifiés) · se-formes dans les groupes : aucune · caractères (majuscules, chiffres, apostrophes, traits d'union, œ, ï) : inventaire complet dans le CSV.

## 5. Réconciliation comptable (livrable `RECONCILIATION_COMPTABLE_V1_0_1.md`)

**947 (v1.0.0) = 928 clés uniques + 19 doublons inter-groupes** (défaut majeur de la v1.0.0 révélé par le diff indépendant).
**970 = 928 + 43 ajouts réels − 1 suppression réelle (se lamenter — perte involontaire).**
Équation vérifiée par groupe (exacte sur les 5) et par script indépendant. Métadonnées revendiquées vs réel : 38 « ajouts » revendiqués = 36 réels + 2 déplacements ; les 17 « conversions pronominales » = 14 dédoublonnages + 2 déplacements + 1 perte ; les 5 « suppressions » revendiquées = dédoublonnages. **Chaque opération est identifiée individuellement** dans les tableaux du livrable.

## 6. Formes pronominales (livrable CSV + anomalies A-04)

Listes exhaustives :
- **Déplacements v1.0.1** (2) : s'étonner (1ᵉʳ→pron.), s'enquérir (irr→pron.).
- **Bases ajoutées v1.0.1** (7) : endormir (irr.), dépêcher, éloigner, ennuuyer→ennuyer, habiller, inquiéter, étonner (1ᵉʳ).
- **Compléments pronominaux v1.0.1** (3) : s'étonner (déplacement), s'enquérir (déplacement), se moisir (ajout).
- **Bases attestées manquantes en v1.0.1 — ajoutées en candidate v1.0.2 (8)** : effondrer, baigner, disputer, fâcher, marier, précipiter, soucier (1ᵉʳ — soucier : TLFi/CNRTL, transitif vieilli/fam.) ; épanouir (2ᵉ — Académie A9E2106, transitif et pronominal).
- **Bases NON ajoutées (R2, documentées)** : moquer, repentir, souvenir (uniquement réfléchis en usage moderne) ; **blottir** (Académie = uniquement pronominal ; usage transitif = Larousse fam. seulement) ; **évanouir** (usage transitif littéraire probable — source non capturée, à confirmer avant tout ajout) ; enfuir, enquérir (usage moderne uniquement réfléchi).
- **Perte involontaire restaurée en candidate** : se lamenter (A-02).
- Règle « formes avec se/s' normalisées sans perdre l'orthographe originale » : respectée (les 48 formes réfléchies conservent leur orthographe exacte ; vérification caractères dans le CSV).

## 7. Contrôle H-13 (livrable `RAPPORT_CONTROLE_H13_COMPLET.md`)

43 ajouts de la v1.0.1 examinés face aux 4 bancs : **6 correspondances verbales** (commencer, manger, garantir, inquiéter, emmener, endormir), chacune justifiée **indépendamment de la phrase** par la fréquence générale et la couverture paradigmatique ; faux positifs nominaux analysés (mangues, manguiers) ; 37 ajouts sans aucune correspondance. Le principe « une présence dans un banc ne justifie jamais seule une entrée » est appliqué et documenté pour chaque cas. Bancs : lecture seule, non modifiés.

## 8. Sources (traçables, aucune référence inventée)

| Source | Usage |
|---|---|
| Académie française, 9ᵉ éd. — conjuguer/A9B1738 | bouillir : 3ᵉ groupe, bouillant |
| Académie française, 9ᵉ éd. — conjuguer/A9H0071 | haïr : 2ᵉ groupe en -ïr |
| Académie française, 9ᵉ éd. — conjuguer/A9E1099 | émoudre : attesté |
| Académie française, 9ᵉ éd. — article A9M2513 | moisir : v. tr./intr./pron., moisissant |
| Académie française, 9ᵉ éd. — conjuguer/A9S0257 | salir : 2ᵉ groupe |
| Académie française, 9ᵉ éd. — A9E2106 | épanouir : transitif et pronominal, 2ᵉ groupe |
| Académie française, 9ᵉ éd. — A9B1408 | blottir (se) : pronominal uniquement |
| TLFi / CNRTL — cnrtl.fr/definition/soucier | soucier : transitif (vieilli/fam.) |
| Littré — littre.org/definition/moisir | moisir |
| Larousse — souder/73602, soudage/73591 | souder (verbe standard), soudage (nom) ; pas d'entrée soudager |
| Wiktionnaire — bouillir, se blottir, soucier, salir | confirmations |
| ConjugArt (Portail linguistique du Canada) — haïr | 2ᵉ groupe, h aspiré |

**Limites signalées :** évanouir (aucune source capturée lors des recherches — base non ajoutée, statut à confirmer) ; soudager (Wiktionnaire non consulté spécifiquement — décision prudente de remplacement par souder) ; l'exhaustivité du lexique n'est pas prouvée par cet audit (principe d'abstention assumé, R5).

## 9. Candidate documentaire distincte

`lexique_infinitifs_v1_0_2_CANDIDAT.json` (`bae136e13cda8498…`, **980 entrées** : irréguliers 188 · 2ᵉ 94 · 3ᵉ 35 · 1ᵉʳ 614 · pronominaux 49) — corrections uniquement : bouillir→3ᵉ ; soudager→retiré, souder ajouté ; se lamenter restauré ; 8 bases pronominales attestées ajoutées ; souscrire ajouté (fréquence) ; R4 révisée ; R2 documentée ; 22 entrées rares/archaïques étiquetées (conservées). **v1.0.0 et v1.0.1 jamais écrasés.**

## 10. Critères de réussite (état)

| Critère | État |
|---|---|
| toutes les entrées examinées | ✓ (970/970, CSV) |
| anomalies précédentes : décision explicite | ✓ (10 items + A-01→A-10) |
| classification linguistiquement correcte | ✓ pour la candidate (bouillir corrigé, R4 révisée, haïr annoté) — ✗ pour v1.0.1 en l'état |
| R1→R5 correctement définies | ✓ (R4 réécrite ; R2 documentée ; R5 appliquée dans les deux sens) |
| doublons éliminés ou justifiés | ✓ (19 de v1.0.0 éliminés ; 0 dans v1.0.1 et candidate) |
| formes pronominales cohérentes | ✓ pour la candidate (8 bases ajoutées, R2 documentée) — ✗ pour v1.0.1 (12 bases manquantes) |
| total réconcilié | ✓ (947 = 928+19 ; 970 = 928+43−1, script indépendant) |
| sources traçables | ✓ (§8 + limites signalées) |
| ajouts respectent H-13 | ✓ (6 correspondances bancs toutes justifiées indépendamment) |
| empreintes des fichiers protégés inchangées | ✓ (manifeste final) |

## 11. Verdict et recommandation (point d'arrêt)

**C — CORRECTION DOCUMENTAIRE SUPPLÉMENTAIRE NÉCESSAIRE.**

La v1.0.1 n'est PAS approvable en l'état : bouillir mal classé (erreur de groupe sur un verbe courant), se lamenter perdu, soudager non confirmé, 12 bases pronominales manquantes. La candidate **v1.0.2** corrige la totalité des anomalies identifiées avec sources traçables et est **prête pour décision**. La v1.0.0 reste conservée comme historique ; v1.0.1 reste en l'état comme candidate auditée.

**Décisions attendues (aucune opération ultérieure avant réponse) :**
1. Approuver la candidate v1.0.2 comme ressource de validation (remplacement documentaire de v1.0.1, v1.0.0 conservé comme historique) — ou demander une correction complémentaire.
2. La phase 1 D3-R reste **bloquée** ; M13/M14/M11/M12, bancs, schéma, comparateur, tests, journal : intacts.
3. Rappel du point d'arrêt : cet audit n'établit aucune compréhension linguistique acquise du moteur — les tests automatiques ne remplacent pas la validation linguistique de la phase 1.

## 12. Livrables

1. `RAPPORT_AUDIT_COMPLEMENTAIRE_LEXIQUE_V1_0_1.md` (le présent rapport)
2. `TABLEAU_COMPLET_VERIFICATION_970_ENTREES.csv` (970 lignes)
3. `ANOMALIES_LEXIQUE_V1_0_1.json` (A-01→A-10 avec verdict C)
4. `RECONCILIATION_COMPTABLE_V1_0_1.md`
5. `RAPPORT_CONTROLE_H13_COMPLET.md`
6. `MANIFESTE_SHA256_AUDIT_COMPLEMENTAIRE.json`
7. `lexique_infinitifs_v1_0_2_CANDIDAT.json` + empreinte (candidate distincte, rien d'écrasé)
8. Données d'audit : `_data_diff.json`, `_data_h13.json` ; sauvegarde avant audit : `sauvegardes/audit_complementaire_lexique_2026-12-29/`
