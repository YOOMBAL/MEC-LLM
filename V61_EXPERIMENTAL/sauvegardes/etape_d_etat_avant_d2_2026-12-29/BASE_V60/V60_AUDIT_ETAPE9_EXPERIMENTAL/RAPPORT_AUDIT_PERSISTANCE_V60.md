# RAPPORT D'AUDIT DE COHÉRENCE — V60 étape 9 (persistance 12 cycles)

**Périmètre** : audit des résultats annoncés de l'étape 9, à partir des traces réelles
(protocole JSON, mémoire SQLite finale, export, manifeste, 12 sauvegardes p9_cycle1..12,
journaux SQL). La campagne n'a PAS été refaite ; aucune donnée historique n'a été modifiée
(empreintes avant/après identiques ; V24–V59 : 0 modifié, 0 manquant).

**Espace d'audit** : `V60_AUDIT_ETAPE9_EXPERIMENTAL/` — copies vérifiées par SHA-256,
essais destructifs sur copies ou instances isolées uniquement.

**Sources de vérité** : `RESULTATS_PERSISTANCE_V60.json` (métriques du protocole) +
reconstruction **indépendante** depuis les 12 sauvegardes (comptage direct des ids dans chaque
db de sauvegarde) + journaux SQL des copies.

---

## CONTRÔLE 1 — Réconciliation des métriques (124 / 179 / répétitions)

Ce que représentent les chiffres :

| Chiffre | Signification exacte | Comment le retrouver |
|---|---|---|
| **124** | Somme des dénominateurs de « rappel » sur les **11 cycles possédant la clé `rappel`** du JSON. Le cycle 6 n'a pas de clé `rappel` (il n'a que `rappel_apres_rest`) | `RESULTATS_PERSISTANCE_V60.json` → `metriques_par_cycle[*].rappel.attendus` |
| **136** | 124 **+** cycle 6 (`rappel_apres_rest` = 12) = total réel de contrôles cumulatifs | idem + `rappel_apres_rest` |
| **179** | Somme des dénominateurs **affichés dans le tableau du rapport MD historique** = transcription inexacte de ma part lors de la rédaction du MD (le JSON fait foi) | comparaison MD ↔ JSON ci-dessous |
| **19 + 2** | Connaissances **uniques** finales : 19 faits + 2 règles | db finale ; sauvegarde p9_cycle12 (21 ids) |
| **61 + 5** | Réutilisation : 61 instances (cycles hors 6) + 5 instances post-restauration du cycle 6 (mêmes 5 créatures, instance distincte) = **66 instances sans double comptage** | `metriques_par_cycle[*].reutilisation` |

Photographies par cycle (JSON) vs états de fin de cycle (reconstruction indépendante depuis les
sauvegardes) :

| Cycle | JSON `rappel` | Moment de la mesure | Faits en fin de cycle (sauvegarde) |
|---|---|---|---|
| 1 | 0/0 | avant apprentissage c1 (base vide → « 100 % » trivial) | 3 |
| 2 | 3/3 | début c2 = fin c1 | 6 |
| 3 | 6/6 | début c3 = fin c2 | 8 |
| 4 | 10/10 | après ré-ajout c4 (fin c3 8 + 2) | 10 |
| 5 | 10/10 | début c5 = fin c4 | 12 |
| 6 | (12/12 après restauration) | après restauration du backup cycle 5 = fin c5 | 13 |
| 7 | 14/14 | après reprise des 5 + ajout Piko (8+5+1) | 14 |
| 8 | 14/14 | début c8 = fin c7 | 15 |
| 9 | 15/15 | début c9 = fin c8 | 16 |
| 10 | 16/16 | après restauration backup cycle 9 = fin c9 | 17 |
| 11 | 17/17 | début c11 = fin c10 | 19 |
| 12 | 19/19 | début c12 = fin c11 | 19 |

**Répétitions** : oui — chaque cycle re-vérifie TOUT l'acquis antérieur (photographie
cumulative), donc le même id est compté dans plusieurs cycles ; c'est le but (survie à chaque
cycle), mais les sommes (124/136) comptent des CONTRÔLES, pas des connaissances.

**Erreurs de transcription du MD historique constatées (10 dénominateurs + 1 décompte)** :
le MD affichait 3/3, 6/6, 8/8, 12/12, 19/19, 20/20, 21/21, 23/23, 24/24… pour des cycles dont
les valeurs JSON réelles sont 0/0, 3/3, 6/6, 10/10, 14/14, 14/14, 15/15, 16/16, 17/17, 19/19 ;
et « 6 OUI / 5 NON » au cycle 12 alors que le JSON donne **7 OUI / 4 NON**. Les taux « 100 % »
annoncés restent vrais partout (y compris le 0/0 trivial du cycle 1, précisé ici). **Les
fichiers historiques ne sont pas corrigés** (protection) ; la correction publiée est la
présente réconciliation + `RECONCILIATION_METRIQUES_V60.json`.

## CONTRÔLE 2 — Source disparue (cycle 9)

- Connaissance en SQLite : `F-NOVA-MANGE` (Nova mange Vulpee), source =
  `["fichier:source_c9.txt"]`, session P9, date d'acquisition horodatée. **Conservée et
  utilisable** (rappel + dérivation au cycle 12 vérifiés).
- Fichier source : **réellement absent** du banc (`donnees_experimentales_p9/source_c9.txt`
  supprimé par le protocole après la sauvegarde du cycle 9).
- Relecture de la source : impossible (fichier disparu) ; **aucune empreinte de la source
  n'avait été enregistrée à l'acquisition** → une modification du fichier aurait été
  indétectable.
- Statut SOURCE_ACCESSIBLE / SOURCE_ABSENTE / SOURCE_MODIFIÉE / SOURCE_NON_VÉRIFIABLE :
  **mécanisme ABSENT de M03/M11** (aucun champ de statut de source dans le schéma). La
  provenance est un enregistrement d'acquisition statique, non falsifiée ; aucune fonction du
  moteur ne déclare la source « disponible ». Constat sur copie isolée : statut dérivable côté
  audit (SOURCE_ABSENTE), mais pas produit par le moteur.
- **Verdict (capacité)** : PARTIELLEMENT VÉRIFIÉ — conservation + provenance non falsifiée :
  VÉRIFIÉS ; statut explicite de disparition et détection de modification : **ÉCHOUÉ**
  (mécanisme absent). Correction requise dans la prochaine version expérimentale (statut de
  source + empreinte de la source à l'acquisition).

## CONTRÔLE 3 — Restauration SQLite (cycle 10) et cohérence générationnelle

- Au run **final** (02:42:11Z), la base corrompue (512 octets nuls à l'offset 8192) est restée
  ouvrable (sqlite paresseux) : la corruption a été **détectée par `verifier_integrite`** et la
  restauration est passée par **M03 `restaurer_sauvegarde(p9_cycle9)`** (journalisée :
  ligne RESTAURATION dans le journal final). Le run antérieur (02:40) avait eu une ouverture
  impossible → restauration de secours au niveau fichier. **Les deux voies sont validées et
  tracées** ; le JSON du protocole enregistre détection + intégrité post-restauration + rappel
  (17/17) + réutilisation (9/9).
- Sauvegardes utilisées : `sauvegardes/p9_cycle9` (db+export) ; **cohérence
  db↔export vérifiée pour les 12 générations** (empreinte canonique(db) == empreinte
  canonique(export) partout) → **aucun mélange de générations**. Les dossiers de sauvegarde ne
  contiennent PAS de manifeste (M03 ne le copie pas) — constaté, sans effet sur la restauration.
- WAL/SHM : **aucun** fichier -wal/-shm ; `journal_mode=delete` → un crash laisse un rollback
  journal qui annule les écritures non committées ; pas de transactions à moitié appliquées.
- **Interruption pendant une restauration** (instance isolée, SIGKILL entre la copie db et la
  copie export) : état mixte db(v1)/export+manifeste(v2) → **détecté** par
  `verifier_integrite` (CONTENU_MODIFIE_DEPUIS_MANIFESTE + EXPORT_ALTERE) → VÉRIFIÉ. Trace :
  `TRACES_RESTAURATION_V60/interruption_restauration.json`.

## CONTRÔLE 4 — Interruption du cycle 4 (SIGKILL)

- Le processus enfant a **réellement été tué sans fermeture propre** : ses lignes de journal
  (session `P9-SIGKILL`) — OUVERTURE + 2 AJOUT — sont présentes dans les sauvegardes
  p9_cycle4/5/6 **sans aucune ligne FERMETURE_MEMOIRE** pour cette session. La fermeture de
  resynchronisation a été faite par le processus principal (session P9) et ne constitue PAS une
  preuve de fermeture du processus tué.
- Écritures validées : `mp.db.commit()` explicite avant le kill → 2 faits + lignes journal
  committés ; **survivants 2/2 vérifiés indépendamment** dans les sauvegardes (contenu conforme
  aux spécifications Dornor/Vulpee).
- Écritures en attente : aucune (commit explicite avant kill).
- Manifeste : le protocole a enregistré **intégrité=False + anomalies AVANT** la
  resynchronisation (JSON cycle 4) ; l'état pré-resynchronisation du manifeste n'est pas
  préservé en fichier (la resync l'a réécrit) — la détection AVANT resync est la preuve qu'aucune
  corruption n'a été masquée : l'empreinte canonique post-resync correspond au contenu réel,
  re-vérifié à chaque cycle suivant (100 % jusqu'au cycle 12).
- **Verdict** : VÉRIFIÉ (interruption réelle, détection avant resync, survivants vérifiés de
  façon indépendante) ; réserve : manifeste pré-resync non préservé en fichier.

## CONTRÔLE 5 — Restauration ancienne (cycle 7)

- Les 5 connaissances (F-DORNOR-MANGE, F-VULPEE-T2, F-ELIK-MANGE, F-RONDELLE-T1, F-ORNE-MANGE)
  étaient **réellement absentes** de la sauvegarde p9_cycle3 (rewind vérifié) et présentes dans
  p9_cycle6 (avant rewind) → la perte est réelle, non simulée.
- Ré-apprentissage : **même identifiants, même contenu** (aucune duplication) ; la distinction
  acquisition originale / reprise repose sur les **horodatages** (`date_acquisition` différents :
  originaux ~02:42:12.2-12.4, repris ~02:42:13.2) — les lignes de journal originales des cycles
  4-6 ont été retirées de la db finale par le remplacement physique du fichier lors de la
  restauration (le journal revient en arrière avec le fichier) ; elles **survivent dans les
  sauvegardes p9_cycle5/p9_cycle6**.
- Aucune réintroduction artificielle : entre la restauration et la reprise, le journal final ne
  contient qu'un RESTAURATION, une FERMETURE et une OUVERTURE — aucun AJOUT hors reprise tracée.
- Table `historique` : **0 ligne** (par conception M03, `historique` trace les MODIFICATIONS ;
  aucune modification dans ce protocole). L'acquisition est tracée par journal + champs
  session/date_acquisition — après un rewind, cette trace repose sur les sauvegardes.
- **Verdict** : PARTIELLEMENT VÉRIFIÉ — perte/perte-constatée/reprise : VÉRIFIÉS ; identifiants
  distincts de reprise : **absents** (réutilisation des mêmes ids — distinction par horodatage
  seulement) ; traçabilité de l'acquisition originale après rewind : dépendante des sauvegardes.

## CONTRÔLE 6 — Réutilisation cognitive (distinction rappel / raisonnement / mémorisé)

Traces complètes par créature dans `TRACES_RESTAURATION_V60/c6_reutilisation.json` :
1. identifiants des connaissances antérieures + `date_acquisition` + cycle d'apprentissage ;
2. récupération après réouverture (obtenir + requête SQL sur la copie) ;
3. éléments transmis à M06 (base mémoire → chaînage) ;
4. règles appliquées : R1-AV (mange/contient → accumule) puis R2-AV (accumule → en_danger,
   quantitatif dose_vs_seuil) ;
5. conclusion obtenue avec `preuves` (R2-AV, nœud dérivé `D-accumule-X-T`, fait seuil) et
   `chemin` ;
6. vérification : conclusion == (dose > seuil) recomputé indépendamment → **11/11 correctes**
   au cycle 12 (7 OUI / 4 NON) ;
7. **aucune réponse préenregistrée** : 0 connaissance `predicat='en_danger'` stockée en base ;
   les conclusions proviennent exclusivement du chaînage sur les faits acquis.

Distinctions exigées : rappel = retrouver (124 contrôles cumulés) ; réutilisation effective =
dérivation M06 sur acquis antérieurs (66 instances) ; raisonnement correct = conclusion conforme
à la règle quantitative (11/11 + cohérence par cycle) ; réponse simplement mémorisée = aucune.

## CONTRÔLE 7 — Scénarios complémentaires (copies isolées ; absence de détection = échec)

| Scénario | Détection obtenue | Verdict |
|---|---|---|
| doublon de contenu | signalé, aucune 2ᵉ ligne | VÉRIFIÉ |
| doublon d'identifiant | `DoublonIdentifiant` (refus net) | VÉRIFIÉ |
| export JSON corrompu | `EXPORT_ALTERE_SUR_DISQUE` | VÉRIFIÉ |
| base SQLite corrompue | détection immédiate (ouverture/intégrité) | VÉRIFIÉ |
| manifeste incohérent | `CONTENU_MODIFIE_DEPUIS_MANIFESTE` | VÉRIFIÉ |
| sauvegarde invalide (incomplète) | `SAUVEGARDE_PARTIELLE` (refus) | VÉRIFIÉ |
| sauvegarde ancienne | restauration exacte v1 ; état mixte db(v1)/manifeste(v2) **détecté** puis resynchronisé ; intégrité ok après | VÉRIFIÉ |
| interruption pendant sauvegarde | dossier incomplet → refus de restauration | VÉRIFIÉ |
| interruption pendant restauration | état mixte détecté par intégrité | VÉRIFIÉ |
| source supprimée | **aucun statut** (mécanisme absent) ; conservation de la connaissance vérifiée | **ÉCHOUÉ** (statut) / conservation VÉRIFIÉE |
| source modifiée | **indétectable** (aucune empreinte de source à l'acquisition) | **ÉCHOUÉ** |

Matrice complète : `MATRICE_SCENARIOS_PERSISTANCE_V60.json` (inclut les 5 événements
adversariales officiels des cycles 4/6/7/9/10 avec leurs preuves).

---

## VERDICTS PAR CAPACITÉ

| Capacité | Verdict | Justification synthétique |
|---|---|---|
| **Rappel** | **VÉRIFIÉ** | 136 contrôles cumulatifs tous trouvés (124 hors c6 + 12 post-restauration) ; reconstruction indépendante depuis les 12 sauvegardes cohérente ; 19 faits uniques finaux ; 0/0 trivial du cycle 1 précisé |
| **Réutilisation** | **VÉRIFIÉ** | 66 instances tracées sans double comptage (61 + 5) ; 11/11 conclusions correctes avec chaînes de preuves ; 0 valeur préenregistrée (0 fait en_danger stocké) |
| **Intégrité** | **VÉRIFIÉ** | empreinte canonique ↔ contenu vérifiée sur la mémoire finale ; cohérence db↔export sur 12 générations ; réserve : le contrôle canonique exclut le journal (par conception) |
| **Détection de corruption** | **VÉRIFIÉ** | export / base / manifeste / états mixtes d'interruption : 9/9 scénarios détectés (3 officiels + 6 sur copies) ; réserve : cas de corruption testés documentés, couverture non exhaustive |
| **Restauration** | **VÉRIFIÉ** | cycles 6 et 10 (export et base) ; sauvegarde ancienne exacte ; interruptions détectées ; aucune génération mélangée ; sémantique « état mixte détecté jusqu'à resynchronisation » documentée |
| **Gestion des sources disparues** | **PARTIELLEMENT VÉRIFIÉ** | conservation + provenance non falsifiée : VÉRIFIÉS ; statut SOURCE_ABSENTE/MODIFIÉE : **ÉCHOUÉ** (mécanisme absent, aucune empreinte de source) |
| **Traçabilité historique** | **PARTIELLEMENT VÉRIFIÉ** | journal + horodatages vérifiés ; MAIS : rewinds = remplacement physique de la db (journal ramené en arrière, traces anciennes préservées uniquement dans les sauvegardes) ; reprise à identifiants identiques (distinction par horodatage) ; table historique vide par conception ; **10 dénominateurs + 1 décompte OUI/NON inexacts dans le MD historique** (constatés, non corrigés par protection) |

**Pas de verdict global positif** : deux capacités restent PARTIELLEMENT VÉRIFIÉES avec des
sous-échecs explicites. L'étape 9 reste **conservable comme référence V60** : les mécanismes de
persistance/restauration/intégrité tiennent, les chiffres clés (124, 61+5, 19+2, 37/37 doublons,
11/11 dérivations) sont exacts et reproductibles depuis les traces. Les corrections à intégrer à
la prochaine version expérimentale : (1) statut de source + empreinte de la source à
l'acquisition ; (2) journal cumulatif indépendant de la db (survivant aux rewinds) ; (3)
identifiants de reprise distincts (suffixe) ; (4) régénération du manifeste intégrée à
`restaurer_sauvegarde`.

**Mission cognitive principale inchangée** : LIRE → COMPRENDRE LE SENS → COMPRENDRE LE
CONTEXTE → RAISONNER → COMPOSER UNE RÉPONSE → VÉRIFIER. Cet audit ne retarde pas la V61 : ses
conclusions alimentent directement le cahier des charges V61 déjà en préparation.
