# AUDIT DU BANC D3 ET REGISTRE DES ANOMALIES DE CONSTRUCTION ET DE MESURE (GO D3-R §5)

**Règle absolue respectée** : aucun attendu historique n'est modifié. Ce document constate ; les corrections éventuelles de CONVENTION se feront côté moteur, en règles déclarées, lors d'une campagne autorisée.

## 1. Rappel de la structure du banc

`BANC_EVALUATION_FIGE.json` v1.0.1 (FIGÉ, empreinte vérifiée en D3) : 130 cas ; `classification` : 127 unique / 3 ambigue ; `relecture` : 71 true / 59 null ; `difficulte` : 71 difficile / 59 normale ; item mono : {id, dimension, phrase, structures, attendu, justification, relecture?, difficulte, classification} ; item multi (EVL-084→098) : {texte, multi_phrases, pronoms, …, phrase=null}.

## 2. Les 13 cas multi-énoncés NON déclarés

Contiennent physiquement 2 énoncés (segmentation M13 et lecture directe) sans tag multi-phrase :

| Cas | Contenu | Conséquence |
|---|---|---|
| EVL-072→080 (9) | « GN. Pronom + verbe » (coréférence inter-phrases de fait) | coréférence = M15/D4, non évaluable en mono |
| EVL-082 | « …des fleurs… Elles ont plu à celle-ci. » | idem |
| EVL-083 | « Le maçon a terminé le mur. Y a-t-il des fissures ? » (piège y existentiel) | idem |
| EVL-123 | « Mamadou possede troi calculete. Il en prete une a son neveu. » (fautes d'orthographe) | idem |
| EVL-126 | « Ibrahima possède un cheval. Ibrahima n'a pas de cheval. » (piège contradiction) | idem |

Le GO D3 annonçait « 15 cas multi-phrases » ; le banc en déclare 16 (15 tag `coreference_inter_phrases` + EVL-105 tag `deux_phrases`) et en contient physiquement 29 (16 + 13 non déclarés). **Les 3 cas classification=ambigue (EVL-074/075/096) sont tous multi-énoncés** → dénominateur « ambiguïtés conservées » = 0 en D3. Registre : AN-01, AN-02, AN-03.

## 3. Les 16 cas explicitement réservés à D4

EVL-084→098 (15, tag `coreference_inter_phrases`, format item différent : texte/multi_phrases/pronoms) + EVL-105 (« Il pleuvait fort. Les rues étaient mouillées », tag `deux_phrases`). Exclusion cohérente du périmètre mono. Registre : AN-04 (format d'item hétérogène : `phrase=null`, champ `texte` — toute future exécution doit lire `texte` pour ces items ; documenté en D3).

## 4. Les ambiguïtés non évaluables en D3

EVL-074 (« Saliou parle à son oncle. Il lui demande… » — ambigu true attendu sur il/lui), EVL-075 (elle ambigu), EVL-096. Toutes multi-énoncées → l'attente « ambiguïté conservée » est mesurable SEULEMENT via les drapeaux mono (agent_inconnu_non_invente, inconnu_non_invente) : 12 cas applicables en D3, 8 remplis. Registre : AN-05 (les attendus d'ambiguïté `ambigu:true` portent uniquement des références — aucune ambiguïté de TEMPS ni de rôle dans le banc mono).

## 5. Les dénominateurs 14/56 et 25/71

- **56** = nombre de cas retenus (101) dont l'attendu contient une clé `evenements` ; **71** = nombre total d'événements attendus sur ces 56 cas (moyenne 1,27).
- **14/56** = cas dont TOUS les événements attendus sont appariés au lemme strict (M14) ; **25/71** = événements appariés individuellement au lemme strict ; 29 en radical reconnaissable ; 17 absents. Les deux niveaux sont publiés séparément depuis RESULTATS_D3 ; le comparateur D3-R doit conserver cette double lecture (strict / radical) et ajouter le niveau CASE (tous les événements + participants).
- Registre : AN-06 (le niveau événement est le seul comparable inter-moteurs ; les niveaux cas dépendent de la conjonction des dimensions) ; AN-07 (certains attendus exigent le lemme EXACT sans conventions écrites pour les lemmes composés — ex. `etre_au_courant` EVL-031 — source de divergence non négociable constatée).

## 6. Conventions d'attendus divergentes (constatées, non modifiées)

| # | Convention banc | Convention M14 déclarée (journal) | Cas |
|---|---|---|---|
| CV-01 | QI type `oui_non`, element `fait` | `vrai_faux`, `confirmation_ou_infirmation` (R-D-55) | EVL-129 |
| CV-02 | QI `quel` element `distance` | `quel` element `identite` | EVL-128 |
| CV-03 | grandeur kilogrammes = `poids` | `autre` (R-D-49) | EVL-040/053 |
| CV-04 | rôle quantité `distribuee` | `statique` | EVL-042 |
| CV-05 | état des subordonnées futures = `eventuel` | `futur` (C1) | EVL-058/069/109 |
| CV-06 | lemme composé `etre_au_courant` | pas de lemme composé | EVL-031 |
| CV-07 | comparaison multiplicatrice dimension `gains` | dimension = adjectif (convention C) | EVL-114 |

Chaque divergence doit être arbitrée en campagne autorisée : modifier la RÈGLE côté moteur (avec re-tests) — jamais l'attendu. La liste d'arbitrage est dans `PLAN_CORRECTION_D3R.md` (P4) et les critères GO/NO-GO en tiennent compte (mesures « à conventions neutres » vs « à conventions arbitrées »).

## 7. Méthodes du comparateur (auto-audit)

- **Correspondance par NOM** (jamais par E1/E2) : robuste au renumérotage ; limite : deux entités de même nom dans une phrase (EVL-120 « récolte » vs « récolte de l'an dernier ») rendent la correspondance imprécise ; mesuré manuellement.
- **Événements** : lemme strict + temps/état/polarité + participants (par nom, null attendu respecté) ; correspondance SANS crédit du radical (le radical est compté à part). Limite : un événement faux partageant le préfixe 4 du bon verbe serait compté « brut » — risque faible (aucun cas trouvé en revue D3).
- **Inventions** : détection par contenu (entités/événements/quantités/propriétés absents de l'attendu ET sans ancrage textuel via vocabulaire M13 de la phrase + repli accents + radical-préfixe) ; chaque drapeau restant tranché à la main avec justification écrite (3 drapeaux M14 levés, 5 inventions M11 confirmées). Limite : l'ancrage textuel tolère un CONTENU faux mais textuellement présent (ex. agent=Soudain) — c'est une erreur de rôle, pas une invention ; la séparation est conforme à la grille du GO (inventions ≠ erreurs de rôles).
- **Abstentions** : jamais créditées sur sens déterminé (25 comptées non conformes) ; la grille ne distinguait PAS abstention totale (REP vide) vs abstention partielle (partie construite, partie inconnue) — registre AN-08 : en D3, toutes les abstentions étaient partielles (aucune REP vide) ; le protocole D3-R publiera la distinction.
- **Ordre** : mesuré sur l'ordre de la liste d'événements de la REP — dépend de l'ordre de construction M14, pas de l'ordre textuel réel ; registre AN-09 (à corriger côté comparateur D3-R : ordre déduit du texte ou index de tokens).

## 8. REGISTRE DES ANOMALIES (définitif, conservé)

| ID | Type | Description | Impact mesure | Action proposée |
|---|---|---|---|---|
| AN-01 | construction | 13 cas multi-énoncés non déclarés (072-080, 082, 083, 123, 126) | cas exclus de facto en mono ; pièges (y, contradiction, fautes) inévalués en D3 | exclure en D4 aussi si coréférence inter-phrases ; sinon re-classer lors d'une révision autorisée du banc |
| AN-02 | construction | GO « 15 multi » vs 16 déclarés vs 29 physiques | périmètre imprécis | registre fait foi ; le prochain GO citera ce registre |
| AN-03 | construction | 3 cas ambigues tous multi-énoncés | dénominateur ambiguïtés=0 en mono | ajouter des cas ambigus MONO dans le nouveau banc de validation |
| AN-04 | construction | format d'item hétérogène (phrase/texte) | lecture conditionnelle nécessaire | documenter dans le protocole D4 |
| AN-05 | construction | ambiguïtés attendues limitées aux références | dimension ambiguïté pauvre | B-VAL inclura ambiguïtés temps/rôle |
| AN-06 | mesure | dénominateurs cas vs événements | deux niveaux publiés | conserver les deux niveaux + niveau case |
| AN-07 | mesure | lemmes composés attendus sans convention écrite | EVL-031 non négociable | arbitrage de convention en campagne |
| AN-08 | mesure | abstention totale vs partielle non distinguées | grille D3 binaire | distinction publiée en D3-R |
| AN-09 | mesure | ordre mesuré sur l'ordre de construction REP | ordre partiellement artefact | comparateur D3-R : ordre textuel |
| AN-10 | mesure | correspondance par NOM imprécise sur homonymes | EVL-120 | revue manuelle (faite) |
| AN-11 | construction | relecture=true sur 71 cas sans correction consignée | traçabilité du banc | demander l'historique des relectures lors de la révision du banc |
| AN-12 | mesure | banc D3 devenu non-aveugle après lecture des attendus | plus utilisable comme mesure de progression | usage limité à la régression (protocole §6) |

## 9. Statut du banc historique

Conservé tel quel (aucune modification). Usages autorisés à l'avenir : régression de fin de campagne (sorties comparées aux traces D3 scellées — améliorations mesurées par diff, jamais itératives) ; documentation des conventions. Usages interdits : développement/itération (non-aveugle), adaptation de tables au vocabulaire du banc, tout ajout d'attendu.
