# PLAN D3 — ÉVALUATION INDÉPENDANTE MONO-PHRASE DE M14 — GRILLE DÉCLARÉE AVANT COMPARAISON

**Date** : 2026-12-29 · **Autorisation** : GO D3 (évaluation exclusive — aucune modification de M11/M12/M13/M14/schéma/attendus/témoins ; M15 interdit) · **Moteur** : M14 gelé e6b2c0c0… · **Banc** : BANC_EVALUATION_FIGE.json v1.0.1 (empreinte vérifiée + témoin v1.0.1 4/4 identique).

## 1. Ordre anti-contamination (exécuté tel quel)

1. Vérification des empreintes du banc et de tous les gels (fait, cf. `EMPREINTES_AVANT_D3.json`).
2. Identification des cas mono-énoncés (règle déclarée dans `CASES_D3_MONO.json` v2) + gel de la liste.
3. Exécution de M13 → M14 sur les 101 cas retenus ; **enregistrement de toutes les sorties brutes** (`TRACES_D3_M14_SORTIES.json`).
4. Calcul des empreintes des sorties.
5. **Seulement ensuite** : consultation des attendus et comparaison (`RESULTATS_D3.json`).
6. Production des résultats détaillés ; gel des résultats (`GEL_D3.json`).
7. Aucune correction du moteur après consultation (GO §3). Les anomalies sont documentées et conservées ; toute correction future nécessitera une nouvelle autorisation et une nouvelle campagne, sans effacer ces résultats.

Le moteur de comparaison étant écrit avant consultation des attendus détaillés, aucune adaptation de M14 n'est possible de fait (module gelé, jamais édité pendant D3).

## 2. Périmètre gelé

- 101 cas mono-énoncés : D1 20, D2 18, D3 18, D4 15, D5 2 (EVL-081, EVL-127), D6 11, D7 17.
- 16 cas exclus : multi-phrases déclarés par le banc (EVL-084→098, EVL-105) — réservés D4.
- 13 cas exclus : multi-énoncés physiques NON déclarés (EVL-072→080, 082, 083, 123, 126) — anomalie de construction documentée.
- Conséquence déclarée : les 3 cas ambigus (EVL-074/075/096) sont tous multi-énoncés → dénominateur « ambiguïtés conservées » = 0 en D3 ; l'abstention est mesurée via les attendus d'inconnu (agent_inconnu_non_invente, inconnu_non_invente, incertitudes_origine).

## 3. Conventions d'équivalence (déclarées, issues du journal et du constructeur de référence)

- **C1 temps/état** : PC→termine ; passe_simple→termine ; imparfait→en_cours ; PQP→imparfait+termine (convention déclarée) ; futur→futur ; conditionnel→eventuel ; présent→present.
- **C2 « sera »** : temps inconnu + statut ambigu (décision G.4 du journal D2). Si un attendu exige « futur », l'écart est compté NON conforme et documenté — aucune adaptation du moteur.
- **C3 quantificateur sans numéral** : valeur null + operateur au_moins.
- **C4 possession** : role initiale ; possessif → possesseur = sujet du segment (règle du constructeur de référence).
- **C5 portee_negation** = clause.
- **C6 pronoms sans antécédent intra-phrase** → INCONNU ; 1re/2e personne jamais déduites d'un nominal (R-D-56).
- **C7 mots hors lexique** → entité catégorie inconnue (R-D-42) ; lemme = forme brute si radical absent (R-D-68).
- **C8 temps ambigu M13** → conservé ambigu (R-D-59 / G.4).

## 4. Mesures obligatoires (numérateurs/dénominateurs exacts publiés)

Dimensions, dénominateur = cas où la dimension est applicable (défini par les clés de l'attendu, consultées APRÈS le run) :

1. **structure_valide** (den = 101) — ValideurSemantique accepte la REP.
2. **evenements** — événements attendus identifiés (verbe canonique, temps, état, polarité) ; sous-mesures : **participants** (noms attendus présents) et **rôles** (agent/patient/destinataire corrects, correspondance par NOM et non par identifiant).
3. **negations** (incl. double_negations) — polarité et portée.
4. **quantites** — valeur, unité, opérateur, rôle.
5. **conditions** (+ **aucune_causalite** : aucune cause inventée) — type et connecteur.
6. **interrogations** — type, element_recherche, aucune réponse inventée.
7. **references** — référents attendus.
8. **comparaisons** — opérateur, termes, dimension.
9. **inconnus_signalés** — agent_inconnu_non_invente / inconnu_non_invente / incertitudes_origine : champ attendu null effectivement null + incertitude déposée ; jamais rempli par invention.
10. **inventions** (den = 101, tolérance zéro) — toute entité/événement/relation/quantité/propriété présente dans la REP, absente de l'attendu ET dont la forme n'apparaît pas dans le texte source = invention (les déductions attendues par l'attendu ne sont pas des inventions).
11. **abstentions** — statut_global ∈ {partiel, ambigu, incompris} sur un cas dont l'attendu exige une compréhension déterminée → abstention sur sens déterminé, crédit 0 (jamais comptée comme correcte) ; abstention conforme à un attendu d'abstention → abstention_correcte.
12. **representation_correcte_globale** — cas passant toutes ses dimensions applicatives + zéro invention + structure valide.

Correspondance par NOM (pas par E1/E2) ; un événement attendu est couvert si la REP contient un événement de même verbe canonique avec mêmes temps/état/polarité et mêmes participants (par nom, null compris quand attendu null).

## 5. Types d'erreur (revue manuelle documentée de chaque non-conformité)

evenement_manquant · evenement_invente · temps_etat · polarite · role · relation · quantite · condition · question · reference · inconnu_non_signale · invention · structure · abstention · ambigu_mal_traitee. Chaque cas non conforme est cité dans RESULTATS_D3.json avec son type et une note ; exemples les plus significatifs reproduits dans le rapport.

## 6. Comparaison aux références (GO §5)

- **Baseline C (M11)** exécuté sur les MÊMES 101 cas, mêmes attendus, mêmes dimensions → tableau par catégorie + régressions par dimension (M14 < M11 sur une dimension = régression signalée même si le global progresse).
- **M13** : comparaison qualitative (limites de perception D1 documentées vs erreurs de construction M14 observées).
- **D2 (banc dev)** : 20/20 valide, 9 interprete/10 partiel/1 ambigu — comparaison narrative des statuts et des abstentions.

## 7. Artefacts

`ETAPE_D/manifestes/CASES_D3_MONO.json` (gelé) · `ETAPE_D/TRACES_D3_M14_SORTIES.json` · `ETAPE_D/TRACES_D3_M11_SORTIES.json` · `ETAPE_D/RESULTATS_D3.json` · `ETAPE_D/RAPPORT_D3.md` · `ETAPE_D/manifestes/GEL_D3.json` (empreintes avant/après, écrit en dernier).

**Réserve permanente** : résultats rapportés par Arena AI, non reproduits indépendamment ; absence de relecture humaine indépendante.
