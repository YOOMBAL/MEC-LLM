# RAPPORT — CORRECTIONS A–D (M03v61), intégration isolée et validée

**Date** : 2026-12-29 (gel du code V61 : 2026-12-29T03:33:11.107Z, vérifié).
**Portée** : corrections A–D de la PARTIE 4 de la mission V61, intégrées dans
`V61_EXPERIMENTAL/modules/mec_memoire_persistante_v61.py` par **héritage** de la classe V60
(importée depuis `BASE_V60/modules`, copie vérifiée SHA-256, jamais réécrite) ; le code V60 est
injecté du contexte V61 par réaffectation documentée des attributs de module (aucune ligne V60
modifiée).

**Résultat : 26/26 tests réussis — verdicts A, B, C, D : VÉRIFIÉS** (preuves reproductibles :
`python3 tests/mec_tests_m03v61.py` sur banc propre `tests_m03v61_banc/`, sortie identique).

## Protection vérifiée en fin d'intégration (conditions obligatoires)

| Condition | Preuve |
|---|---|
| V24–V60 strictement intacts | garde V60 : `ok=True, modifiés=0, manquants=0` ; ré-hash complet de V60_EXPERIMENTAL : 0 divergent depuis l'inventaire |
| BASE_V60 en lecture seule | 363 fichiers re-hashés : 0 divergent ; garde V61 refuse toute écriture vers BASE_V60 (`PROTECTION_ABSOLUE`) |
| Développement dans V61_EXPERIMENTAL | tout le nouveau code dans `V61_EXPERIMENTAL/{modules,tests,TRACES_CORRECTIONS_M03V61,tests_m03v61_banc}` |
| Tests et traces par correction | 26 tests, traces JSON par correction (`TRACES_CORRECTIONS_M03V61/correction_{A,B,C,D}.json`) |
| Interruptions, restaurations, incohérences testées | SIGKILL à 3 phases de la restauration, altérations du journal (troncature/modification/suppression), rewinds, états mixtes — toutes détectées et résolues |
| Aucune réussite déclarée sans preuve reproductible | chaque check affiche ses données brutes ; le rapport ci-dessous les retranscrit |

## A. Provenance des sources — VÉRIFIÉE (8/8 tests)

Mécanisme : table `sources` (id connaissance, id source, emplacement, type, date d'acquisition,
**empreinte SHA-256 du contenu original**, méthode, statut de vérification, historique des
contrôles JSON). `statut_source(id)` réévalue à la demande et retourne un des quatre statuts
exigés ; **la connaissance n'est jamais modifiée par la vérification** (test avant/après) et
reste utilisable (dérivation M06 re-testée avec la source absente).

| Scénario | Statut retourné |
|---|---|
| fichier source présent, empreinte enregistrée à l'acquisition | SOURCE_ACCESSIBLE |
| fichier supprimé | SOURCE_ABSENTE (connaissance conservée=True, dérivation toujours correcte) |
| fichier modifié après acquisition (empreinte ≠) | SOURCE_MODIFIEE |
| source interne non relisable | SOURCE_NON_VERIFIABLE |
| historique des contrôles | 5 contrôles enregistrés séquentiellement (acquisition, accessible, absence, modification, recontrôle) |

## B. Journal indépendant chaîné — VÉRIFIÉ (6/6 tests)

Fichier `journal_independant_<etiquette>.jsonl` append-only + **témoin externe**
(`.temoin` : n° et empreinte de la dernière ligne, écrit à chaque append). Chaque entrée porte
`prev` = empreinte de la ligne précédente (chaîne). Survit à tout ce qui détruisait le journal
SQL V60.

| Scénario | Résultat |
|---|---|
| chaîne valide après écritures (≥8 entrées) | vérifiée ligne par ligne |
| SIGKILL d'un écrivain sans fermeture | journal intact, chaîne valide, événements conservés |
| restauration physique de la db (rewind) | le journal N'EST PAS ramené en arrière (entrées postérieures conservées) |
| troncature de la dernière ligne | DÉTECTÉE (témoin : longueur/empreinte divergentes) |
| modification d'une ligne médiane | DÉTECTÉE (CHAINE_BROKEN) |
| suppression d'une ligne médiane | DÉTECTÉE (SEQUENCE_BROKEN) |

Limite déclarée honnête : une réécriture COMPLÈTE et cohérente du journal ET de son témoin par
un attaquant déterminé ne peut être détectée que par les copies du témoin embarquées dans les
sauvegardes V61 (chaque `sauvegarder_v61` copie journal + témoin) — le mécanisme ne prétend pas
à plus sans ancrage externe de confiance.

## C. Identifiants de reprise — VÉRIFIÉS (6/6 tests)

| Exigence de la mission | Preuve testée |
|---|---|
| nouvel identifiant | `F3@R1` ≠ `F3` (compteur de reprises par origine) |
| référence à l'identifiant d'origine | `proprietes.reprise_de = "F3"` + `reprise_date` + `reprise_session` + `motif_perte` |
| distinction acquisition/reprise | dates d'acquisition distinctes (reprise horodatée) ; événement REPRISE au journal |
| pas de doublon de contenu | reprise refusée (`DoublonContenuExistant`) si le contenu d'origine existe encore ; après perte réelle (rewind), la reprise crée une seule ligne |
| ne pas effacer l'événement de perte | `PERTE_CONSTATEE` consigné au journal indépendant (append-only) avant la REPRISE |

## D. Restauration transactionnelle — VÉRIFIÉE (6/6 tests)

`sauvegarder_v61` : régénère export+manifeste AVANT copie (sauvegarde générationnellement
cohérente par construction) + copie manifeste, journal et témoin.
`restaurer_transaction` : (1) prérequis de complétude ; (2) **cohérence générationnelle du
dossier vérifiée avant toute modification** (db↔manifeste↔export, recette canonique exacte de
V60 répliquée) ; (3) copie en STAGING vérifiée SHA-256 ; (4) **bascule atomique** `os.replace` ;
(5) **régénération contrôlée du manifeste** après restauration ; (6) journalisation
RESTAURATION_TRANSACTION avec intégrité avant/après.

| Scénario d'interruption (SIGKILL, enfant réel) | État observé | Résolution |
|---|---|---|
| P0 : avant toute copie staging | contenu canonique inchangé, intégrité ok, aucun staging | rien à faire (aucune modification) |
| P1 : après staging db, avant bascule | originaux intacts (D4 toujours présent), staging détecté | `detecter_staging` + nettoyage → intégrité ok |
| P2 : après bascule db, avant régénération du manifeste | **divergence réelle** (D4 perdu par rewind, état mixte) **DÉTECTÉE** par `verifier_integrite` | `reprise_apres_interruption` : manifeste régénéré de façon contrôlée → intégrité ok, journal ok |

Note technique enregistrée : les octets du fichier db peuvent changer lors d'une simple
ouverture (lignes de journal SQL légitimes) ; les tests comparent donc le **contenu canonique**
(connaissances+historique+contradictions+métadonnées), pas les octets bruts.

## Verdicts et suite

| Correction | Verdict |
|---|---|
| A. Provenance des sources | **VÉRIFIÉE** |
| B. Journal indépendant | **VÉRIFIÉ** |
| C. Identifiants de reprise | **VÉRIFIÉS** |
| D. Restauration cohérente | **VÉRIFIÉE** |

**Décision de poursuite demandée** : conformément à la décision de conception
(« après validation des corrections A–D : démarrer l'étape C »), l'Étape C
(SCHEMA_DONNEES_SEMANTIQUES_V61.json + validateur à règles sur 7 dimensions d'exactitude) est
prête à démarrer sur GO. La priorité déclarée reste inchangée :
LIRE → COMPRENDRE LE SENS → COMPRENDRE LE CONTEXTE → RAISONNER → SÉLECTIONNER → COMPOSER →
VÉRIFIER — sans invention, sans réduction de la mission à de la reconnaissance lexicale.
