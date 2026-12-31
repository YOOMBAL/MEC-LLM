# RAPPORT ERREURS / LIMITES / CAS NON PRIS EN CHARGE — M13_perception (D1)

**Date** : 2026-12-29 · **Module** : `modules/mec_m13_perception_v61.py` · **Étape** : D1 (autorisation exclusive D1 — ni D2, ni D3, ni D4, ni D5).

**Réserves permanentes (rappelées dans chaque rapport)** :
- Résultats **rapportés par Arena AI, non reproduits indépendamment par l'utilisateur**.
- **Absence de relecture humaine indépendante du banc** — jamais masquée par les scores internes.
- Le banc d'évaluation figé (130) n'a **ni été consulté ni exécuté** pendant D1 ; seuls le banc de développement (20 phrases), la suite de tests M13 (65 tests) et des phrases hors bancs ont servi.
- **65/65 ≠ preuve de compréhension générale du français** : M13 identifie et structure, il ne comprend pas.

---

## 1. Erreurs découvertes puis corrigées pendant D1 (toutes documentées, aucune rétroactive)

Chaque erreur a été découverte par un test puis corrigée par une **règle déclarée** (journal R-D-x). Aucun attendu de banc n'a été modifié.

| # | Erreur observée | Cause racine | Règle corrective |
|---|---|---|---|
| 1 | « né » classé négation ; « ne » résolu participe de naître | Collision de normalisation d'accents : norm(« né ») = « ne » dans les tables PP et NEG_NOYAU | R-D-11 (négation sur forme brute, prioritaire sur tables) |
| 2 | « à » (préposition) classé verbe avoir | norm(« à ») = « a » → table avoir ; pareil dans la détection d'auxiliaire | R-D-12 |
| 3 | « bébé », « idée », « café » (noms en é/ée) résolus participes → faux passifs | Suffixes accentués évalués en direct sur la forme brute sans ambiguïté | R-D-8 (suffixes accentués AMBIGUS + résolution) |
| 4 | « La robe est rouge » → faux passif | Auxiliaire → participe appliqué à un adjectif attribut | R-D-15 (liste ouverte d'adjectifs non participaux, limite documentée) |
| 5 | « Il allume la lampe, ouvre le dossier et commence sa lettre » : « commence » et « lettre » mal résolus | Scan de sujet traversant un verbe fini ; règle de série verbale inatteignable (return None prématuré) | R-D-17, R-D-22 |
| 6 | « Est-ce que tu viens ? » → inversion + subordination fantômes, « est » compté comme prédicat | Le marqueur « est-ce que » non exclus des règles S2/S10 et des verbes conjugués | R-D-25 |
| 7 | « Quand partirons-nous ? » sans inversion détectée | Aucun chemin pronominale dans la détection d'inversion ; « -t- » classé nom | R-D-2, R-D-4, R-D-28 |
| 8 | « qu'il » non découpé (subordination perdue) | Apostrophe recherchée seulement aux rangs 0–1 (qu' a son apostrophe au rang 2) | R-D-3 |
| 9 | « Il dit qu'il viendra » sans subordonnée | Conséquence du non-découpage de qu' | R-D-3, R-D-32 |
| 10 | « Ni le bruit ni la lumière ne le réveillent » → faux multi-événements (« bruit », « lumière », « ne » verbes fantômes) | Suffixe -it direct ; -e/-it ambigus non résolus ; « ne » atteint par une table | R-D-9, R-D-10, R-D-11 |
| 11 | « Il donne le livre à Marie » : « Marie » verbe fantôme, multi-participants perdu | norm(« à ») = « a » ne matchait pas PREPOSITIONS (accentuée) dans les boucles de résolution et la détection « à/au/aux » | R-D-12, R-D-34 |
| 12 | « Il entre. Elle sort. » sans structure globale multi | « entre » classé préposition (jamais verbe) | R-D-13 (homographe ambigu) |
| 13 | « Quand il descend » type : « descend » jamais verbe | Terminaisons -end/-ends absentes des règles de suffixes | R-D-6 (règles -end/-ends ajoutées) |
| 14 | « Il est têtu, mon frère. » sans dislocation incise tonique | La règle existante ne couvrait que la reprise tonique en tête ; la ponctuation finale masquait la fin | R-D-29 (extension droite déclarée) |
| 15 | Lemme « mangeront » → « mange » | Lemmatisation futur sans reconstruction de l'infinitif | R-D-7 (futur → radical + r) |
| 16 | Ponctuation sans catégorie « probable » (incohérence de statut) | Clé « categorie » seule pour la ponctuation | R-D-14 (statut uniforme) |
| 17 | (pré-D1, conservé pour mémoire) chemins du manifeste banc relatifs à ETAPE_D/ ; témoins dans sauvegardes/ | Conventions de chemins | documenté en D0 |

## 2. Limites déclarées de M13 (acceptées en l'état, documentées pour D2+)

1. **Listes ouvertes non exhaustives** : ADJECTIFS_NON_PARTICIPES (R-D-15) et les tables irrégulières (R-D-5) ne couvrent pas tout le lexique. Un adjectif d'état absent de la liste après un auxiliaire peut être lu participe (ex. « La marche est sinueuse » — sinueuse non listée → risque de lecture participe). Conséquence : l'étiquette passive reste « probable » ; M14 devra arbitrer avec les rôles.
2. **Être + participe ≠ discriminé passive/état/passé composé d'intransitif** : « Elle est allée à Paris » peut porter l'étiquette passive probable alors que « aller » est intransitif (pas de voix passive possible). La détection est syntaxique ; l'arbitrage lexical/transitivité relève de D2.
3. **Lemmes du 3e groupe imparfaits** : « viendra » → lemme probable « viendr » (R-D-7, convention déclarée). Le temps reste correct ; le lemme peut être faux.
4. **Homographes restants non traités** : « sort » (nom/verbe) est en table verbe — « un sort » sera lu verbe probable hors contexte clair ; « guide », « presse » etc. passent par l'ambiguïté déclarée (R-D-10) mais des homographes hors des suffixes ambiguës (ex. « car » conjonction/substantif) restent mono-catégorie.
5. **Coréférence et ordre d'antériorité** : non traités en D1 (M15 pour la coréférence ; convention plus-que-parfait = imparfait + terminé + antériorité réservée à M14).
6. **Sémantique absente** : aucune construction de rôles, aucune résolution d'ambiguïté sémantique réelle (les ambiguïtés lexicales réelles sont CONSERVÉES, jamais tranchées par invention) ; information absente = inconnue, jamais inventée.
7. **Ponctuation non standard** : segments séparés par « ; » ou « : » restent dans la même phrase (segmentation sur [.!?…] uniquement).
8. **Nombres et dates** : catégorisés mais non normalisés en valeurs sémantiques (D2).
9. **Apposition/incise heuristiques de fenêtre** : la distinction apposition GN / incise repose sur le mot de tête du segment (déterminant vs préposition) — des cas mixtes (« avec, à contre-cœur, ») peuvent être étiquetés au plus probable.
10. **Vocabulaire propre/noms** : « Marie » est déclassé nom par contexte ; un prénom en position ambiguë sans déterminant ni préposition peut recevoir la lecture sujet_nominal_probable (statut probable assumé).

## 3. Cas non pris en charge (déclarés, non simulés)

- Élision « mots » avec apostrophe interne non élidables (ex. « aujourt'hui » mal orthographié) → éléments_inconnus.
- Interrogations multiples enchâssées (« Il demande qui a fait quoi ») : seule la subordonnée est étiquetée ; l'interrogative indirecte n'est pas un type d'interrogation déclaré en D1.
- Structures exclamatives marquées (« Que c'est beau ! ») : étiquetées subordonnée probable (que + verbe), pas d'étiquette exclamative dédiée.
- Discours direct imbriqué avec guillemets : la ponctuation « » est tokenisée mais ne structure pas d'alternance de voix.
- Sujets collectifs et accords complexes (« la foule sont nombreux ») : accords non vérifiés entre sujets et verbes (hors périmètre D1).

## 4. Preuves

- Suite officielle : `tests/mec_tests_m13_v61.py` → **65/65** (parties 1–5, dont non-régression A–D 26/26 et équivalences 20/20).
- Traces reproductibles : `ETAPE_D/TRACES_M13_D1.json` (banc développement 20 + suite 29 structures, horodatées, SHA-256 du module).
- Baseline de non-régression : `ETAPE_D/BASELINE_M13_BANC_DEV.sha256`.
- Journal des règles : `ETAPE_D/JOURNAL_REGLES_M13M14M15.md` (39 règles R-D-1 à R-D-39).
- Sauvegarde préalable : `sauvegardes/etape_d_etat_avant_d1_2026-12-29/` (548 fichiers + MANIFESTE_AVANT_D1.json).
