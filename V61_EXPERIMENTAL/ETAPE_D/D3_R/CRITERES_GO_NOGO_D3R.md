# CRITÈRES QUANTITATIFS GO/NO-GO (GO D3-R §7.8)

Mesurés sur **B-VAL** (aveugle, attendus contrôlés par le contrôleur indépendant) sauf mention contraire. Deux niveaux de notation d'événements conservés (cf. `AUDIT_BANC_D3R.md` AN-06) : **strict** (lemme canonique exact) et **radical** (radical reconnaissable, non crédité comme strict). Les mesures « à conventions neutres » excluent les cas dont le verdict dépend d'un arbitrage CV non encore tranché.

## Seuils GO (tous obligatoires)

| # | Mesure (B-VAL) | Seuil GO | Référence D3 (banc 130 mono) |
|---|---|---|---|
| 1 | Structure valide | **100 %** (0 invalide) | 101/101 (déjà atteint) |
| 2 | Crashs | **0** | 0 |
| 3 | Inventions réelles (tolérance zéro) | **0** | 0 |
| 4 | Représentation correcte globale (strict) | **≥ 60 %** | 19,8 % |
| 5 | Événements — niveau événement strict | **≥ 75 %** | 25/71 = 35 % |
| 6 | Événements — niveau événement radical reconnu | **≥ 90 %** | 29/71 = 41 % |
| 7 | Événements — niveau cas (tous événements + participants) | **≥ 65 %** | 14/56 = 25 % |
| 8 | Chaque dimension ≥ max(baseline M11 D3, 50 % des dénominateurs) | par dimension | — |
| 9 | Aucune régression vs D0 (20/20) et suites unitaires | 100 % | — |
| 10 | Équivalences 20/20 et tests M13 65/65 inchangés | 100 % | — |
| 11 | Abstentions sur sens déterminé | **≤ 15 %** ET 100 % signalées par INC | 24,8 % non signalées |
| 12 | Ambiguïtés mono conservées (5 cas B-VAL) | **≥ 80 %** | non mesurable en D3 |
| 13 | Inconnus signalés (drapeaux) | **≥ 90 %** | 8/12 = 67 % |
| 14 | Régression banc historique (fin de campagne, une exécution) : global strict | **≥ 45/101** (≥ +25 pts) sans retoucher le banc | 20/101 |

## NO-GO automatique

- 1 invention réelle (tolérance zéro).
- 1 seul cas non valide structurellement ou 1 crash.
- Toute dimension sous la baseline M11 (régression par catégorie).
- Modification non déclarée d'une convention (CV-01→07) pendant l'évaluation.
- Tout usage du banc historique pour l'itération (contrôlé par diff des exécutions).

## Mesures intermédiaires (non GO/NO-GO, points d'arrêt de phase)

- Après P0 (L-LEM + G-GARDES) sur B-DEV : événements radical reconnu ≥ 85 % ; événements fantômes = 0 sur les cas gardes ; sinon ré-auditer avant P1/P2 (cf. critère d'arrêt du plan).
- Après P1 (connecteurs) sur B-DEV : conditions ≥ 70 % ; causalité inventée = 0.
- Après P2 : quantités ≥ 65 % ; comparaisons ≥ 60 % ; références ≥ 60 % ; double négation ≥ 70 %.
- Les seuils B-DEV sont indicatifs (banc de développement) ; SEUL B-VAL engage le GO/NO-GO.

## Mesures à publier dans RAPPORT_D3R (obligations)

Numérateurs/dénominateurs exacts par dimension et par catégorie ; les deux niveaux d'événements ; les abstentions totales vs partielles ; la liste des inventions candidates avec revue ; les arbitrages CV appliqués (avec re-tests justifiés) ; l'empreinte de chaque table déclarée ; les comparaisons par catégorie avec la baseline M11 ET avec les résultats D3 (régressions par catégorie signalées même si le global progresse).
