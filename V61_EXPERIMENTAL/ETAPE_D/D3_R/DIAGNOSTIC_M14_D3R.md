# RAPPORT DE DIAGNOSTIC M14 — CONSTRUCTEUR SÉMANTIQUE (D3-R)

**Portée** : audit technique de `modules/mec_m14_semantique_v61.py` (gelé `e6b2c0c0…`, 39/39 tests) à partir des traces D3 et du code. M13 reste gelé ; les erreurs HÉRITÉES de M13 sont détaillées dans `DIAGNOSTIC_M13_D3R.md` ; ce rapport traite ce que M14 fait (ou ne fait pas) des données reçues.

## 1. Résultats D3 rappelés

101/101 valide structure · 0 invention réelle · 20/101 global strict · événements 25/71 stricts + 29 radicaux + 17 absents · abstentions honnêtes 25 (jamais créditées) · M11 baseline : 8/101.

## 2. Consommation des lemmes M13 (cause dominante)

- `_reparer_lemme` (l. 718) : table `RADICAUX_IRREGULIERS` (**96 entrées**, calée sur le vocabulaire des bancs de développement D0/D2 + quelques verbes de D3) → si le lemme finit par er/ir/re : conservé → si « r » final sans « er » : `radical[:-1]+"er"` (règle futur 1er groupe) → sinon conservé tel quel.
- Conséquences observées : `repar` → **`repaer`** (le r final est strippé puis « er » ajouté) ; `prépar` → **`prépaer`** ; les radicaux purs (`examin`, `coup`, `grinc`, `sonn`, `termin`, `rat`, `adm`, `aid`, `lou`) sont **émis tels quels** comme `verbe` — la REP contient un verbe qui n'existe pas, sans marqueur « lemme probable/incertain ».
- La table manuelle est par construction **un ajustement au vocabulaire déjà vu** : c'est l'opposé d'une méthode générale (cf. `ETUDE_LEMMATISATION_D3R.md`).

## 3. Gardes anti-fantômes : insuffisantes (politique « nominal d'abord » absente)

Événements fantômes construits depuis des NON-verbes (M13 les avait proposés comme formes verbales ambiguës) :

| Forme | Nature réelle | Cas | Garde M14 qui aurait dû bloquer |
|---|---|---|---|
| `pu` | conjonction « puis » | EVL-007, 062 | liste de connecteurs de coordination dans la garde de cluster |
| `ecol` | nom « école » (Adj+Nom) | EVL-012 | `_nominal_m14` ne traverse pas déterminant+adjectif+nom |
| `entrer` | préposition « entre » | EVL-128 | `PREPOSITIONS_INCISE` non consultée dans la garde de cluster |
| `po`, `saint-lou` | noms propres | EVL-128 | garde de majuscule / liste noms propres |
| `cher` | adjectif verbalisé (attribut de coûter) | EVL-121 | `ADJECTIFS_M14` incomplet |
| `desormer`, `maternell` | adverbe/adjectif dégradés en radicaux | EVL-127, 119 | liste adverbes temporels + garde nominal |
| `être` multiples | copule sans attribut trouvé | EVL-030, 102, 128 | suppression des copules orphelines sans attribut/lieu |

M14 a une politique implicite « le cluster M13 prime » : toute forme verbale proposée devient un événement sauf garde spécifique. La règle inverse (« un verbe n'existe que si sa lexicalisation est confirmée ou probable avec confiance ») est absente.

## 4. Participants et rôles

- **Inversion sujet-verbe** (EVL-061 « Soudain surgit une tempête ») : l'agent est le premier token (« Soudain »), le patient le GN post-verbal — attendu : agent = tempête. M14 n'a pas de règle d'inversion (le sujet d'un verbe non pronominal est cherché à GAUCHE uniquement).
- **Dislocation à gauche avec GN complexe** (EVL-081 « La porte du bureau, elle grince ») : `elle` résolu vers `bureau` (complément du nom) au lieu de `porte` (tête du GN disloqué) ; l'agent de « grince » suit la même erreur. La sélection de candidat préfère la dernière entité au lieu de la TÊTE.
- **Complément du nom consommé comme patient** (EVL-071 « Les travaux seront terminés avant la saison des pluies » : patient = saison) ; EVL-044 (« en donne quatre à son cousin » : le transfert n'est pas construit).
- **Noms propres non traités** (EVL-128 : Pout/Saint-Louis consommés en événements, absents des entités).

## 5. Négations

- `ne…pas`, `ne…jamais`, `aucun` corrects sur les verbes reconnus ; **hors d'atteinte quand le lemme est brut** (EVL-022 `visit`, 024 `echouer`… : la négation existe mais l'événement attendu n'apparie pas).
- **Double négation / litote non résolue** : `n'est pas impossible que` → polarité niee conservée, attendu affirmée déduite (EVL-025/026/027 famille) — règle déclarée absente (décision d'honnêteté D2 : ne pas déduire sans règle ; il faut maintenant la règle).
- **`ni…ni`** (EVL-033) : polarité non portée par les deux membres coordonnés.

## 6. Quantités

- OK : numéraux + unités déclarées, « chaque/universelle », « aucun/negative_universelle », possession.
- Manques observés (11 `quantite_absente` + 4 `quantite_incomplete`) : opérateurs `moins_de`/`plus_de` (EVL-045/053 : M14 émet `egal`) ; **partitif « en » + transfert** (EVL-044 : Q transférée absente) ; **proportion** « sur dix candidats, sept admis » (EVL-055) ; **fraction** « la moitié des invités » (EVL-043/051) ; **rôle `distribuee`** (EVL-042 : rôle « statique » émis) ; **grandeur `poids`** (M14 émet `autre` pour kilogrammes — divergence de convention avec les attendus) ; quantificateurs « peu » (EVL-048).

## 7. Connecteurs temporels et causaux

- OK : `si` (y compris élidé `S'il`), `quand/lorsque`, `parce que`, `donc` (EVL-099/100/102/104/106/107/108/110/117).
- Manques (5 `connecteur_non_implémente`) : `dès que` (EVL-058), `tant que` (EVL-069), `à moins de` (EVL-109), `grâce à` (EVL-101), `à cause de` (EVL-103) — déclarés au journal (R-D-52/53) mais non implémentés. `avant de + infinitif` (EVL-064) et `à notre arrivée` (EVL-068) non traités.
- État des subordonnées futures : M14 émet `futur` (convention déclarée C1) ; les attendus exigent `eventuel` — divergence de convention à arbitrer (cf. registre).

## 8. Comparaisons

- OK : `plus…que` simple avec dimension-adjectif (EVL-111), `moins que` simple.
- Manques (7) : `le_plus` superlatif (EVL-112/116) ; `egal_a` avec `aussi…que` (EVL-115/119 : M14 construit une comparaison décalée wolof/langue au lieu de Omar/langue) ; comparaison **coordonnée** « mais moins que » (EVL-121) ; **multiplicateur** « deux fois plus » (EVL-114) ; comparaison implicite « Contrairement à » (EVL-120) ; ellipse « qu'à la ville » (EVL-118).

## 9. Références

- OK : possessifs `son/sa/ses/ma/notre` → sujet du segment ; 1re/2e personne jamais déduites (R-D-56) ; ambiguïtés conservées (EVL-007 `il` AMBIGU).
- Manques (7) : dislocation GN complexe (tête vs complément — EVL-081) ; partitif `en` (EVL-044/051) ; `la` objet dans coordination (EVL-037 : REF absente) ; `il` résolu Moussa attendu dans `Awa n'a pas vendu…, elle l'a louée` (EVL-037) ; `que` relatif pronominalisé (EVL-116) ; `il` consécutif (EVL-102) — bloquées en partie par les événements fantômes.

## 10. Incertitudes (honnêteté)

- Déposées : `information_absente` sur agent de passive, `contradiction`, ambiguïtés.
- Manques (4 `incertitude_non_signalée`) : `formulation_inhabituelle` attendue sur phrases à mots inconnus (EVL-122/124) et formulation littéraire (EVL-034) ; `information_absente` sur phrase tronquée (EVL-125). M14 n'a pas de règle « énoncé incomplet/formulation inhabituelle → incertitude déclarée ».

## 11. Conventions divergentes (non adaptées en D3 — décision requise en D3-R)

1. QI : M14 `vrai_faux/confirmation_ou_infirmation` vs attendu `oui_non/fait` (EVL-129) ; `quel/identite` vs `quel/distance` (EVL-128) — R-D-55 a déclaré des étiquettes différentes de celles du banc.
2. Grandeur kilogrammes : `autre` (R-D-49) vs attendu `poids`.
3. Rôle quantité distribuée : `statique` vs `distribuee` (EVL-042).
4. État futur des subordonnées : `futur` vs `eventuel` (EVL-058/069/109).
5. Lemmes composés (`etre_au_courant`, EVL-031) : M14 ne compose pas.

## 12. Ce que M14 fait bien (à conserver)

0 invention sur 101 (tout le contenu est ancré au texte) ; 0 crash ; 101/101 valide ; abstention et ambiguïté conservées honnêtement ; chaîne auxiliaire/passive ± agent correcte sur verbes connus ; conditions `si/quand/parce que/donc` ; possession ; contradictoire ; statut_global priorisé ; double validation.

## 13. Synthèse

M14 est architecturalement sain (conventions, honnêteté, schéma) mais : (1) il consomme les radicaux M13 sans couche morphologique générale, (2) sa politique de garde est « verbe par défaut » au lieu de « nominal d'abord », (3) sa couverture sémantique (connecteurs, quantités, comparaisons, références) est partielle malgré des règles déclarées, (4) cinq conventions divergent des attendus du banc — chacune devra être arbitrée explicitement (règle modifiée côté moteur, jamais côté attendus).
