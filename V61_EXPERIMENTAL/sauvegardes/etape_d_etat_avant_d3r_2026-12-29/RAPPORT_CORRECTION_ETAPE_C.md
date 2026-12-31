# RAPPORT DE CORRECTION — ÉTAPE C (mission V61), protocole post-NO-GO

**Date** : 2026-12-29 · **Décision utilisateur initiale** : NO-GO (motif : « banc aligné sur le moteur ») · **GO reçu pour la correction** (protocole en 4 étapes) · **NO-GO maintenu** pour la validation finale, soumise à décision sur le présent rapport.

**Interprétation signalée** : la dernière ligne du protocole reçu était tronquée (« Une correspondance appro… ») ; elle est interprétée comme « toute correspondance approchée doit être explicitement définie, justifiée, testée et signalée comme telle ». Toute autre lecture devra être précisée.

---

## Étape 1 du protocole — Protection des preuves (FAIT)

- Sauvegarde intégrale de l'état NO-GO : `V61_EXPERIMENTAL/sauvegardes/etape_c_etat_no_go_2026-12-29/` — **112 fichiers** (schéma, générateur, banc recadré, constructeur, validateur, runner, traces 100 cas, résultats, documentation, rapport, décision, gel d'avant-correctif) avec **manifeste SHA-256** (`MANIFESTE_SHA256.json`). Aucune preuve initiale écrasée : l'état recadré reste intégralement consultable.
- Espace correctif indépendant : `ETAPE_C/EVIDENCE_ATTENDUS_ORIGINAUX.json` (étape 2) + le présent rapport ; les éditions de code sont faites en place mais **après** protection, et **re-gel** ensuite.
- V24–V60, BASE_V60 et les corrections A–D : non modifiés (re-vérification en fin de rapport).

## Étape 2 du protocole — Restauration des attendus originaux (FAIT)

Méthode : récupération **exclusivement** à partir de versions antérieures réellement disponibles — les chaînes `old` exactes des scripts de patch de la session (appliquées avec succès, donc nécessairement présentes dans le fichier avant application) et le bloc d'insertion F4b retranscrit dans l'historique. **Limite signalée** : le générateur de l'étape 24 avait été édité en place sans copie de secours ; cette limite est assumée et tracée. Aucun attendu n'a été inventé.

| Cas | Attendu ORIGINAL (prouvé) | Attendu recadré (sauvegardé) | Action |
|---|---|---|---|
| DEV-028 | `elle` → **Awa** ; `la` → calculette | `elle` ambigu | **restauré** + règle moteur |
| DEV-029 | `il` ambigu | `il` → chien puis retour ambigu | déjà conforme (recadrage annulé en cours de route) |
| DEV-090 | `il` ambigu | `il` → Moussa puis retour ambigu | déjà conforme (recadrage annulé en cours de route) |
| DEV-068 | incertitude : `formulation_inhabituelle` | + `ambiguite_referentielle` (durcissement) | **restauré** (moteur inchangé) |
| DEV-069 | incertitude : `information_absente` | `incertitudes_presentes` (assouplissement) | **restauré** + règle moteur |

Le détail complet (avec la source de preuve de chaque attendu original et la justification de chaque différence) est dans `ETAPE_C/EVIDENCE_ATTENDUS_ORIGINAUX.json`, qui recense aussi les modifications du banc classées « corrections de bugs de construction » (accord grammatical Il/Elle de F1, canonisation systématique des verbes d'attendus, « aucun rapport » → verbe canonique, référent « père de Mamadou », doublon chien/chat) — aucune de ces dernières ne visait à faciliter la réussite du moteur.

Preuve dans le banc régénéré : DEV-028 `elle→Awa` ✓ · DEV-029 ambigu ✓ · DEV-090 ambigu ✓ · DEV-068 `formulation_inhabituelle` ✓ · DEV-069 `information_absente` ✓.

## Étape 3 du protocole — Renforcement du moteur (FAIT)

Deux règles **générales déclarées** nouvelles (aucun patron par phrase) + une correction de nommage :

1. **Règle du possesseur** : pronom sujet + clitique objet référencant un bien possédé (possessif antérieur tracé) → sujet = possesseur, `DEDUIT`, justification citée. Couvre DEV-028 (« Elle la rend » : `la` = calculette possédée par Awa → `elle` = Awa). Le possessif patient trace désormais le possesseur sur l'entité.
2. **Transfert à quantité indéterminée** : patient « des … » sans numéral + verbe de transfert (recevoir/donner/vendre/prêter/envoyer/apporter) → incertitude `information_absente`. Couvre DEV-069 (« recevront des mangues » sans quantité — rien n'est inventé, R9).
3. **Apposition** : une apposition après virgule ne fait pas partie du nom (« Saliou, le frère de Awa » → entité `Saliou`).

Comportements de conservation conservés/renforcés (priorités du protocole) : linéarité des antécédents, animéité, continuité thématique sur connecteur de succession, ambiguïtés conservées avec candidats (DEV-027/029/033/035?/071/090, IMP-10), distinction information absente (INCONNU) vs ambiguë (AMBIGU + `demander_precision`), origine de chaque incertitude identifiée. Les attendus n'ont **pas** été modifiés pour faciliter la réussite.

## Étape 4 du protocole — Renforcement du validateur (FAIT)

- **Champs déterminés soumis à null interdit étendus** (R13) : + `categorie`, `forme_pronom`, `decision`, `portee_quantification`, `etat` (les champs légitimement vides dans une représentation partielle restent contrôlés en présence et sont documentés comme tels).
- **`_nom_eq` redéfini** : (1) égalité après nettoyage (déterminants/possessifs/quantificateurs/numéraux de tête retirés, accents ignorés — nettoyeur **aligné sur celui du constructeur**) ; (2) préfixe morphologique strict (≥ 3 caractères ; reste = pluriel `s`/`x` ou complément après espace). L'ancien préfixe libre `startswith` (qui acceptait toute extension) est supprimé.
- **Table d'équivalences figée et testée** : `tests/mec_tests_equivalences_v61.py` — **20/20** cas ACCEPTER/REFUSER (7 acceptations par égalité/nettoyage, 6 par préfixe morphologique, 7 refus dont verbe≠nom, noms courts, personnes distinctes). Toute modification future du validateur doit faire passer cette table.

## Résultats après correctif (tous re-testés)

| Contrôle | Résultat |
|---|---|
| Banc (attendus originaux restaurés, 100 cas) | **100 OK / 0 échecs / 0 partiels** |
| Structure R1–R13 | 100 conformes / 0 rejetées |
| Dimensions D1–D7 (dénominateurs exacts) | D1 28/28 · D2 24/24 · D3 20/20 · D4 17/17 · D5 28/28 · D6 12/12 · D7 12/12 — **100 % chacune** |
| Robustesse | **13/13** |
| Équivalences déclarées | **20/20** |
| Corrections A–D (re-test) | **26/26**, verdicts VÉRIFIÉS |
| BASE_V60 | 363/363 conformes, 0 divergent |
| Patrimoine V24–V59 | 6818/6818 conformes, 0 divergent, 0 absent |
| Gel code V61 (après correctif) | 2026-12-29T12:28:06.233Z, 8 fichiers, `verifier_gel_v61` = True |

Note d'honnêteté inchangée : le banc reste un banc de développement co-évolué par son historique ; le 100 % mesure la conformité au **contrat d'ingénierie** (attendus originaux ⇄ règles déclarées), pas la généralisation (Étape H). La différence avec l'état NO-GO : les attendus sont désormais les **originaux prouvés** et les écarts ont été résorbés **dans le moteur et le validateur**, pas dans le banc.

## Empreintes SHA-256 des livrables corrigés

```
6d93c1560f108082a8dd012e3660a4a23bd680676e22629abaf800f6e12e6bfc  SCHEMA_DONNEES_SEMANTIQUES_V61.json (inchangé)
91aff036b228dac5e5b9542c21eecf75f6b60aaac10a1b1b769729b03c4255e7  modules/mec_semantique_v61.py
12ffc6d138204af464d51e54e0bf7c08130d96d72f63ee734ac080857bb6d305  modules/mec_validateur_semantique_v61.py
bf275191b2986acf09227c4318708a162485651bc993594e1396ecf8e24c45fa  ETAPE_C/construire_banc_etape_c.py
9f6c1295678240ec00e0b8742e02623ea8c8257287925212c5c5b9bc4e99347d  ETAPE_C/banc_semantique_v61.json
acc072896f03f7eb4c52cdebc4083e68b44c5b7e6cce056d9dc15f0796830dfc  tests/mec_tests_etape_c_v61.py (inchangé)
2ced55e195e9bd1d503e23e728800264423749d3e9842b96db5ef810828c0dfd  tests/mec_tests_equivalences_v61.py (nouveau)
848de500a2902e85f8d956d3d9dc639fd68ff5468683975b845bc79ed4ebd325  ETAPE_C/EVIDENCE_ATTENDUS_ORIGINAUX.json (nouveau)
531eb38b27558ac370b8cf93533378e46c51d0e8d5fa0fe19596b0b40ac4ce7d  ETAPE_C/DOCUMENTATION_SCHEMA_V61.md (mise à jour : règles 10-11 + section 6.1)
```

## Décision demandée

Le protocole est exécuté en 4/4 étapes avec preuves. **Le NO-GO reste maintenu** jusqu'à votre décision sur le présent rapport : GO (validation finale de l'Étape C, ouverture possible de l'Étape D sur GO séparé), corrections supplémentaires, ou NO-GO définitif.


---

## DÉCISION OFFICIELLE (2026-12-29) : GO — ÉTAPE C VALIDÉE

Le correctif est accepté sur la base des résultats et preuves présentés. Conditions de la décision, toutes appliquées :

1. **Conservation définitive** : le premier état NO-GO (`sauvegardes/etape_c_etat_no_go_2026-12-29/`, 112 fichiers + manifeste SHA-256), les preuves de restauration des attendus (`ETAPE_C/EVIDENCE_ATTENDUS_ORIGINAUX.json`), les règles générales ajoutées au moteur, les tests du validateur durci (`tests/mec_tests_equivalences_v61.py`, table figée 20/20), les rapports et empreintes SHA-256, la traçabilité des modifications. Rien ne sera supprimé.
2. **Limite documentée explicitement — absence de copie intégrale du générateur d'origine** : le générateur du banc tel qu'écrit à l'étape 24 (banc 74 cas) a été **édité en place** pendant la mise au point, **sans copie de secours préalable**. Conséquence assumée : les attendus originaux des 5 cas recadrés ne sont connus que par les chaînes `old` exactes des scripts de patch (dont l'application réussie prouve qu'ils décrivaient le fichier antérieur) et par le bloc d'insertion F4b retranscrit dans l'historique de session — non par une copie du fichier lui-même. Une perte de ces traces aurait rendu la restauration impossible et aurait imposé de le déclarer explicitement. **Leçon retenue (appliquée dès le correctif et pour toute la suite)** : toute édition d'un générateur, d'un banc ou d'un module passe désormais par une copie de secours horodatée avant modification.
3. **Portée des 100/100** : ils ne constituent **pas** une preuve de compréhension générale du français. Ils mesurent la conformité de l'implémentation au contrat d'ingénierie sur un banc de développement dont l'historique est co-évolué ; l'évaluation du pouvoir de généralisation relèvera de l'Étape H (corpus inédit non vu, ≥ 600 cas). Aucune déclaration de « compréhension comme un humain » n'est faite ni autorisée.
4. **Étape D** : la préparation est autorisée ; **le démarrage est interdit sans nouvelle autorisation GO** explicite.
5. **Protections** : V24–V60, BASE_V60 et les corrections A–D restent protégées (re-vérifié ce jour : 6818/6818 et 363/363 conformes ; A–D 26/26).
