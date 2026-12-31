# PLAN ARCHITECTURE V61 (ÉTAPE B — à valider avant toute intégration)

**Statut** : proposition de conception. Aucune ligne de code d'intégration écrite.
La construction ne démarrera qu'après vérification de la cohérence de ce plan.

---

## 1. Principe directeur

La priorité absolue de V61 est la chaîne **LIRE → COMPRENDRE LE SENS → COMPRENDRE LE CONTEXTE →
RAISONNER → SÉLECTIONNER → COMPOSER → VÉRIFIER**. Le cœur symbolique V60 (mémoire, concepts,
chaînage, révision, transfert, garde) est conservé **inchangé** et démontré comme fiable
(RAPPORT_AUDIT_V60.md §5) ; V61 ajoute les niveaux manquants autour de lui, sans suppression ni
remplacement non démontré.

## 2. Architecture cible — 8 niveaux → modules concrets

| Niveau | Module V61 (nouveau, `BASE_V61/modules/mec_*_v61.py`) | Rôle précis | Appui V60 |
|---|---|---|---|
| N1 perception linguistique | **M13_perception** | tokenisation ; segmentation phrases ; lexiques de temps (passé/présent/futur, « avait/il y a »), de négation (ne…pas, ne…jamais, ne…rien, aucun, sans, il est faux que, n'est-il pas vrai que), de quantité (trois, plusieurs, chaque, tous, aucun…), de condition/cause/conséquence (si, parce que, donc, quand, après que), d'interrogation (combien de, qui, que, où, quand, pourquoi, vrai ou faux, est-ce que) ; structures SVO + passif + dislocations (« Il vit où, cet animal ? ») ; détection des fautes et formes inhabituelles (signale, n'interprète pas par force) | lexique V60 de M11 repris comme point de départ (M11 non modifié) |
| N2 compréhension sémantique | **M14_semantique** | construction de la REP_SEMANTIQUE (schéma §4) : entités, événements (verbe, temps, polarité, portée de négation), participants (rôles agent/bénéficiaire/patient/lieu/temps), propriétés, quantités (valeur, unité, portée), relations, conditions, comparaisons, références non résolues, incertitudes, **couverture token→élément** (aucun mot ignoré sans trace) ; ancrage des entités vers M02 | `canon`/`creer_connaissance` M00 |
| N3 contexte | **M15_contexte** | état de dialogue : pile des phrases, registre d'entités introduites (avec leur salience), résolution des pronoms et déterminants définis (il/elle/ils, lui/leur, en/y, son/sa/ses, le/la, celui-ci…) par liste de candidats + contraintes (nombre, genre, catégorie, rôle sémantique plausible) ; classement explicite : **connue / déduite / hypothèse / inconnue / contradiction / ambiguïté** ; jamais de résolution sans candidat justifié (demande de précision) | M03 pour connaissances mémorisées |
| N4 mémoire cognitive | **M03v61** (héritage) + registre de travail | mémoire persistante (acquis V60 conservés) ; **mémoire de travail** de session (phrases courantes, REP résolues, faits de travail) ; provenance enrichie + statuts de source ; journal indépendant chaîné ; ids de reprise ; restauration transactionnelle (corrections A–D, démontrées par l'audit étape 9) | M03 v60 (héritage `MemoirePersistanteV61(MemoirePersistante)`) |
| N5 raisonnement | **M06 + M08 réutilisés tels quels** | déduction (chaînage), contradictions (OPPOSITION/VALEURS_OPPOSEES), quantitatif dose_vs_seuil, arithmétique d'événements (transferts de possession : add/remove — extension quantitative MINIMALE dans M06v61 par héritage, pour possession/compte : « donner/avoir/rester », tracée comme nouvelle famille quantitative) | M06, M08 (code source identique importé de BASE_V60) |
| N6 composition | **M16_composition** | identification de la demande réelle (type de question + objet) ; sélection des informations (REP + résultats M06 + contexte) ; **plan de réponse** par actes (constater, calculer, expliquer, comparer, résumer, demander une précision, refuser par manque de preuve) ; génération de phrases **composées** à partir de fragments sémantiques (moule grammatical + valeurs typées — pas de phrases préenregistrées : les valeurs et leurs accords sont produits) ; justification sur demande | traces M13–M15, sorties M06 |
| N7 vérification | **M17_verificateur** | avant réponse : correspondance question↔réponse ; cohérence sémantique et contextuelle ; **recalcul indépendant des calculs** ; validité des déductions (chaîne de preuves re-parcourue) ; provenance de chaque valeur (REP ou résultat M06 ou connaissance — sinon invention → blocage) ; absence de contradiction ; complétude (éléments nécessaires tous présents) ; verdict VÉRIFIÉ/REFUSÉ + problèmes | M08, garde |
| N8 apprentissage & évolution | **M05/M07/M08 réutilisés + M20_bilan** | acquisition/consolidation inchangées ; bilan de progrès : métriques d'apprentissage réelles par cycle (jamais la volumétrie) ; aucun apprentissage ne détruit des connaissances validées (garde M03v61) | M05, M07, M08 |
| mécanisme neuronal | **M18_neurone** | MLP numpy 2.3.5 : entrées = vecteurs de traits (lexicaux : n-grammes de caractères hachés, temps/négation/quantificateur/interrogatif détectés ; syntaxiques : positions rôles ; sémantiques : catégorie d'entités) ; 2 couches cachées ; **rétropropagation réelle** ; tâches : (a) scorer les interprétations candidates de M13/M15 (coréférence : candidat×pronom), (b) classer le type de demande → acte de composition ; entraînement/validation/test/aveugles séparés ; sauvegarde/restauration des poids ; **ne décide JAMAIS de vérité : ne propose que des scores**, le symbolique tranche et M17 vérifie | — |

**Orchestrateur** : **M19_pipeline** (unique M19 — le bilan de progrès devient **M20_bilan**, numéro vérifié libre, pour éviter toute collision) — chaîne complète phrase(s)→réponse, produit la
**trace obligatoire** (PARTIE 13) : entrée, analyse linguistique, REP sémantique, résolution de
contexte, références identifiées, connaissances récupérées, informations retenues,
raisonnements, hypothèses, incertitudes, sélection, réponse composée, vérification.

## 3. Réutilisables / à étendre / à créer (sans doublon, sans remplacement non démontré)

**Réutilisés tels quels** (importés de BASE_V60, provenance tracée dans chaque en-tête) :
M00 noyau (creer_connaissance, canon, sha256…), M01 acquisition, M02 concepts, M04
structuration, M05 modélisation, M06 raisonnement, M07 apprentissage, M08 révision, M09
consolidation, M10 transfert, M12-a garde (un nouveau module `garde_v61` avec
RACINE=V61_EXPERIMENTAL protégera les écritures — M12-a restera pour les vérifications du
patrimoine), M12-b auditeur. **M11 reste intact** : il sert de référence comparée
(PARTIE 7, comparaison A vs D/F) et de repli (si M13/M14/M15 s'abstiennent).

**Étendus par héritage** (justification démontrée = audit étape 9, cf. RAPPORT_AUDIT_V60.md §4) :
- `MemoirePersistanteV61(MemoirePersistante)` : corrections A (provenance + statuts de source +
  empreinte source), B (journal indépendant chaîné append-only), C (ids de reprise `@R<n>` avec
  référence à l'origine), D (restauration transactionnelle + cohérence générationnelle +
  régénération contrôlée du manifeste).
- `MoteurRaisonnementV61(MoteurRaisonnement)` : une seule addition démontrée par la mission
  (PARTIE 9/10) : famille quantitative « possession/compte » (donner/avoir/rester →
  `possede(X, objet, n)`, événement transfert, calcul reste = n0 − n1) — même discipline que
  dose_vs_seuil (pas de calcul sans valeurs prouvées).

**Créés** : M13, M14, M15, M16, M17, M18, M19_pipeline, M20_bilan, garde_v61, protocoles d'évaluation, corpus.
**Aucun doublon** : M13/M14/M15 ne dupliquent pas M11 (M11 conservé pour comparaison et repli) ;
numéros M13–M19 vérifiés libres (grep sur tout le code V60) ; toutes les interfaces réutilisées
vérifiées présentes dans le code réel (`deduire_cible`, `chainer`, `ajouter`, `chercher`,
`verifier_integrite`, `sauvegarder`, `restaurer_sauvegarde`, `comprendre`, `repondre`,
`creer_connaissance`, `canon`).

## 4. Contrat central : REP_SEMANTIQUE (pré-validation Étape C)

Structure (SCHEMA_DONNEES_SEMANTIQUES_V61.json à produire en Étape C, structure ci-dessous) :

```
REP_SEMANTIQUE {
  metadonnees: {phrase, horodatage, phase, couverture: [{token, element, role}]},
  entites: [{ref: "E1", nom, type: personne|objet|animal|lieu|…,categorie_m02,
             quantite_associee, mentions:[{token, forme}] }],
  evenements: [{ref: "EV1", verbe, temps, polarite, portee_negation,
                participants: [{role: agent|beneficiaire|patient|…, ref_entite}],
                quantites:[{grandeur, valeur, unite, portee}], lieu, temps}],
  relations: [{sujet_ref, predicat, objet_ref|valeur, negatif, conditions[]}],
  conditions: [{type: si|apres|parce_que|quand, evenement_ref, consequence}],
  comparaisons: [{a, b, type: plus_que|egal|moins_que}],
  interrogations: [{type: combien_de|qui|que|ou|quand|pourquoi|vrai_faux|definition,
                    cible, portee}],
  references: [{token_pronom, candidats:[ref], resolu: ref|null, methode}],
  incertitudes: [{element, cause}],
  statut_global: interprete|partiel|ambigu|incompris
}
```

Contrats d'API (signatures) :
- `M13.analyser(texte, etat_dialogue) → {phrases[], tokens[], structures[]}`
- `M14.construire(analyse, etat_dialogue) → REP_SEMANTIQUE`
- `M15.resoudre(rep, etat_dialogue) → (rep_resolue, changements[], demandes_precision[])`
- `Transducteur.rep_vers_travail(rep_resolue, mp_travail) → faits_travail` — écrit dans la
  mémoire de travail avec préfixe `TW-`, statut `TRAVAIL` ; **jamais** fusionnés à la mémoire
  officielle sans passage M08 (aucune promotion automatique).
- `M06v61.deduire_cible(...)` (héritée, inchangée) + `compte_possession(...)`
- `M16.composer(question, rep_resolue, resultats, contexte) → ReponseComposee`
  (`{texte, acte, elements_utilises[], calculs[], justification|None}`)
- `M17.verifier(question, reponse, rep_resolue, resultats, mp_travail) →
  {verdict: VERIFIE|REFUSE, problemes[], recalculs[]}`
- `M03v61.*` : mêmes signatures que M03 + `enregistrer_source(...)`, `statut_source(id)`,
  `journal_independant.ajouter(evenement,...)`, `restaurer_transaction(dossier)`.
- `M18_neurone.{construire_entrées, entrainer(dataset, split), predire_scores,
  sauvegarder_poids, restaurer_poids, metriques()}`.

## 5. Risques techniques (honnêtes) et parades

| Risque | Réalité | Parade mesurée |
|---|---|---|
| N1/N2 lexicaux répéteront l'échec LNG V60 hors lexique | réel, assumé | M18 apprend des traits n-grammes sur corpus d'entraînement ; mesure séparée « dans/hors lexique d'entraînement » ; abstention explicite ; aucun patron caché en compréhension |
| Coréférence incomplète sans modèle profond | réel | schémas pronoms les plus fréquents + contraintes ; sinon candidats ambigus → demande de précision ; jamais de devinette |
| Composition libre qui invente | réel | M17 bloque toute valeur sans provenance ; refus motivé |
| Réseau qui « décide » | interdit par la mission | M18 sort des SCORES uniquement ; décision symbolique tracée ; vérification M17 |
| Reproductibilité du neuronal | numpy flottant | graine fixée, poids initiaux journalisés, métriques avant/après enregistrées, restauration de poids vérifiable |
| Volume (600 cas + épreuves + 6 configurations + 9 ablations) | lourd | étapes C–I avec critères et décisions de poursuite ; rien de dissimulé si une réduction est nécessaire |
| Fusion accidentelle travail/officiel | risque réel | mémoire de travail séparée (`mp_travail`, préfixe TW-) + promotion uniquement via M08 avec traçabilité |

## 6. Protocole expérimental et critères d'acceptation (Étapes C–I)

| Étape | Contenu | Critère d'acceptation | Décision de poursuite |
|---|---|---|---|
| **C** | SCHEMA_DONNEES_SEMANTIQUES_V61.json + VALIDATEUR À RÈGLES (critères renforcés — décision de conception du 2026-12-29) | la couverture token→élément ne SUFFIT pas : le validateur vérifie l'EXACTITUDE par dimension contre des annotations de référence sur un banc dédié : (1) rôles sémantiques (agent/bénéficiaire/patient/lieu), (2) événements (verbe/temps/polarité), (3) négations (polarité + PORTÉE), (4) quantités (valeur/unité/grandeur), (5) références/coréférences (résolution cohérente), (6) temporalités (ordre avant/après/simultané), (7) relations (sujet/prédicat/objet) ; métrique séparée par dimension, échec = divergence annotée ; aucune entité fantôme ; GO/NO-GO par dimension | GO/NO-GO |
| **D** | M13+M14+M15 + banc de développement (100 cas nouveaux, séparés de l'évaluation) | coréférence résolue mesurée sur le banc dev avec taux publiés + demande de précision sur ambigus ; aucune fabrication | GO/NO-GO |
| **E** | M16+M17 + épreuve centrale « lampes » : ≥30 variantes inédites (noms, quantités, formulations, structures) | traces complètes PARTIE 13 pour chaque cas ; réponse composée non présente mot pour mot dans les données ; **rejet des réponses plausibles mais injustifiées** (pièges PARTIE 10 : inversion de rôles, négation ignorée, personne confondue, événement oublié) | GO/NO-GO |
| **F** | M18 : entraînement réel (preuve : empreintes poids avant≠après, pertes journalisées), splits stricts (train/val/test/aveugle), métriques avant/après | delta test > 0 mesuré et reproductible (graine fixée) ; aucun accès aux aveugles avant le run final | GO/NO-GO |
| **G** | intégration hybride + 6 configurations A–F (PARTIE 7) sur le MÊME banc | contribution de chaque composante mesurée ; capacités disparues identifiées par ablation ; aucune conclusion « utile parce qu'existant » | GO/NO-GO |
| **H** | 600 cas (6×100 : reformulations / négations / coréférences / phrases longues / conditions-causes / ambiguïtés-fautes) + épreuves complémentaires (dialogues, récits, math en français, définitions, explications, comparaisons, résumés, multi-connaissances) + 12 métriques séparées (PARTIE 11, dénominateurs exacts, réponse vide jamais acceptée) + 9 ablations (PARTIE 12) + adversariales (contradictions, sources disparues, corruptions, reprises) | résultats ventilés publiés ; comparateurs audités (2ᵉ implémentation indépendante des comparateurs LNG) ; aucune fusion en un score global | GO/NO-GO |
| **I** | RAPPORT_FINAL_V61.md + EMPREINTES_SHA256_V61.txt + 13 livrables PARTIE 14 | verdicts exclusifs, limites déclarées, aucune revendication non démontrée (PARTIE 16) | FIN |

**Garde-fous transverses** : V24–V60 intouchables (garde_v61 bloque toute écriture hors
V61_EXPERIMENTAL) ; BASE_V60 en lecture seule ; aveugles scellés avant révélation ; traces
PARTIE 13 obligatoires pour chaque réponse d'évaluation ; ne jamais déclarer « comprend comme un
humain » ni « intelligence générale ».

## 7. Cohérence vérifiée (pré-requis de la « DÉCISION ATTENDUE »)

- Numéros M13–M20 : libres (grep sur BASE_V60 — aucune occurrence ; M19 = pipeline seul, M20 = bilan de progrès, décision de conception du 2026-12-29).
- Interfaces réutilisées : présentes verbatim dans le code réel (liste §3 vérifiée par grep).
- 4 corrections PARTIE 4 : chacune liée à une démonstration d'audit existante (étape 9).
- Aucun remplacement de module : M11 et M03/M06 v60 restent utilisables et importables tels
  quels ; les extensions sont des héritages distincts dans V61.
- Chaîne complète couverte : chaque niveau 1–8 a un module responsable et un consommateur ;
  la trace PARTIE 13 est produite par M19 en un seul passage tracé.
