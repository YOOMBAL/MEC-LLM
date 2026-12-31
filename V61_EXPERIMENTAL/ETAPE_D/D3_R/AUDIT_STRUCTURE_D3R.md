# AUDIT DES ERREURS DE STRUCTURE — ATTRIBUTION M13 / M14 (GO D3-R §4)

Méthode : pour chaque type structurel, identifier où l'information se perd (production M13 vs interprétation M14), avec preuve de trace. « M13 » = information absente ou dégradée en sortie M13 ; « M14 » = information disponible en sortie M13 mais mal interprétée.

## 1. Inversions sujet-verbe

- **Cas** : EVL-061 « Soudain surgit une tempête » (REP : agent=Soudain, patient=tempête ; attendu agent=tempête). D3 n'en contient qu'un (exclu : EVL-026 inversion interrogative, 082/083 exclus).
- **Attribution** : **M14** (M13 segmente correctement ; `surgir` reconnu ; le sujet post-verbal existe en tokens). M14 recherche le sujet uniquement à gauche du verbe et prend le premier token capitalisé.
- **Correctif général** : règle déclarée d'inversion « verbe non pronominal en tête de segment sans sujet pronominal ni GN sujet à gauche → premier GN à droite = sujet, agent=GN » ; distinguer adverbe initial (Soudain, voici) : liste fermée d'adverbes de phrase déclarés (Soudain, soudain, voici, voilà, ainsi…) jamais participants.

## 2. Dislocations à gauche et à droite

- **Cas gauche** : EVL-081 « La porte du bureau, elle grince… » (elle→bureau au lieu de porte) ; EVL-018 « Le bébé, il pleure » (réussi). **Cas droite** : EVL-037 « …elle l'a louée » (la→REF absente ; il→AMBIGU).
- **Attribution** : **M14** (M13 signale la dislocation gauche ; M14 sélectionne le candidat par proximité — le complément du nom `bureau` est plus proche que la tête `porte`).
- **Correctif général** : candidat de dislocation = TÊTE du GN disloqué (parseur GN minimal : déterminant [adjectifs] TÊTE [complément]) ; à droite : le pronom objet reprend le GN antérieur le plus récent de même nombre/genre ; `il` coordinatif après virgule+sujet identique → sujet du premier membre.

## 3. Coordinations

- **Cas** : EVL-007/062 « puis » → événement fantôme `pu` qui ÉVINCE les deux verbes réels (EVL-062 : REP=['pu'] seulement) ; EVL-037 coordination sans connecteur (« …, elle l'a louée ») ; EVL-108 « donc la pompe s'est arrêtée » (partiellement OK) ; EVL-121 « mais moins que ».
- **Attribution** : **M13** pour « puis » absent de `CONJ_COORD` (la forme passe en morphologie → forme_verbale_ambigue) ; **M14** pour la propagation : le cluster fantôme évince l'analyse du second membre (une fois un verbe « trouvé », la marche s'arrête), et pour la coordination de comparaisons non construite.
- **Correctif général** : côté M14, liste fermée de connecteurs bloquants pour les clusters (puis, puisqu', car, donc, mais, et, ou, ni) ; règle de coordination d'événements : chaque membre coordonné = son propre verbe (ne jamais évincer par un fantôme) ; côté M13 (révision future option B) : ajouter `puis` à CONJ_COORD.

## 4. Noms propres

- **Cas** : EVL-128 `Pout`→`po` (participe !), `Saint-Louis`→`saint-lou`, événements fantômes ; entités absentes ; EVL-127 fragments `s`/`urs` (« sœurs ») ; prénoms ouest-africains corrects quand hors suffixes (Fatou, Awa, Moussa… passent car non suffixés).
- **Attribution** : **M13** (pas de catégorie nom propre ; morphologie appliquée aux majuscules ; tokenizer perd « œ » ; trait d'union conservé → suffixes) ; **M14** (garde de majuscule absente dans les gardes de cluster).
- **Correctif général** : côté M14 : pré-normalisation déclarée du texte (œ→oe) AVANT analyse + règle « token capitalisé interne (non début de phrase) jamais forme verbale » + liste de noms propres de l'énoncé construite avant clustering ; côté M13 en révision future : tokenizer corrégé, catégorie nom_propre_probable.

## 5. Prépositions confondues avec des verbes

- **Cas** : `entre` → M13 règle `homographe_preposition_verbale` → M14 événement `entrer` (EVL-128) ; `à` → M11 (baseline) fabrique « avoir » (4 cas D3) — M14 protégé depuis D2 (règle « à » accentué ≠ a) ; `dès`/`tant`/`grâce` → non verbalisés (OK) mais non exploités comme connecteurs (P5).
- **Attribution** : M13 pour la règle d'homographe (ambiguïté conservée — défendable) ; **M14** pour la verbalisation sans garde contextuelle.
- **Correctif général** : garde M14 : une forme verbale dont la lecture prépositionnelle déclarée existe (`entre`) est exclue du clustering sauf pronom sujet immédiatement à gauche (contexte verbe réel) ; aligner sur le même mécanisme que « en ».

## 6. Adverbes confondus avec participants

- **Cas** : EVL-061 « Soudain » = agent ; EVL-127 `desormer` (désormais) = événement ; EVL-011 « Au marché » OK (lieu) ; EVL-012 « au grand dam de ses critiques » → entité fantôme `dam` (nom non lexicalisé, M14) ; EVL-015 `présent` = événement.
- **Attribution** : **M13** (pas de catégorie adverbe : Soudain→nom_adjectif ; désormais→radical imparfait) ; **M14** (listes ADVERBES temporels/lieu limitées ; entité fantôme depuis complément prépositionnel non lexicalisé).
- **Correctif général** : liste fermée déclarée d'adverbes de phrase (Soudain, désormais, longtemps, soudainement, enfin, bientôt, …) jamais participant/événement ; règle « complément prépositionnel → entité de rôle (lieu/temps/manner) ou incertitude, jamais événement » ; extension ADJECTIFS/ADVERBES par classes fermées déclarées (pas d'ajouts mot-à-mot inspirés du banc).

## 7. Participes et constructions passives

- **Cas réussis** : passives ± agent sur verbes connus (EVL-003/005/009/020 réussis ; 019 sans agent ✓). **Cas en échec** : passives au futur (EVL-063 « sera fermée », EVL-071 « seront terminés ») : M13 classe `sera/seront` present_ou_imparfait → M14 construit « être » sans construire le participe verbal (chaîne cassée par temps inconnu) ; PP hors tables → radicaux (visit, coup, termin…) ; PP nominalisé avec déterminant bien protégé (fondations) mais sous-protégé quand Adjectif+Nom (EVL-012 `la nouvelle école`).
- **Attribution** : **M13** pour sera/seront (ambiguïté temps) et radicaux PP ; **M14** pour la chaîne aux→participe qui exige un temps d'auxiliaire connu (elle devrait fonctionner avec temps inconnu + statut ambigu) et pour le nominal Adjectif+Nom.
- **Correctif général** : chaîne auxiliaire : accepter aux temps inconnu/imparfait-ambigu → construire l'événement du participe avec temps `futur probable` (passive au futur) + statut AMBIGU conservé (conformité à la décision G.4 tout en construisant le verbe) ; `_nominal_m14` traverse Déterminant+Adjectif+Nom.

## 8. Formes verbales ambiguës

- **Cas** : `école`, `maternelle`, `cher`, `présente` (M13 suffixe -e → fv ambiguë ; 2e passe insuffisante) → événements fantômes M14 ; `vendu` sans forme verbale M13 (nom_adjectif) mais M14 le construit après auxiliaire (comportement correct D2) ; `partis` ambigu is→PP/présent.
- **Attribution** : **M13** (l'ambiguïté -e est structurelle ; la 2e passe tranche mal en contexte nominal) ; **M14** (gardes nominales trop faibles, P3).
- **Correctif général** : cf. `ETUDE_LEMMATISATION_D3R.md` §3.5 (politique « nominal d'abord ») + gardes de contexte : déterminant/adjectif avant forme ambiguous ⇒ nominal ; attribut attendu après être ⇒ adjectif ; sinon verbe à confiance paradigme.

## 9. Tableau récapitulatif d'attribution

| Structure | Cas D3 | Attribution principale | Attribution secondaire |
|---|---|---|---|
| Inversions | EVL-061 | M14 | — |
| Dislocation gauche GN complexe | EVL-081 | M14 | — |
| Dislocation droite/objet | EVL-037 | M14 | — |
| Coordinations | EVL-007, 062, 121 | M13 (puis) | M14 (évincement, comparaisons) |
| Noms propres | EVL-128, 127 | M13 (tokenizer + catégoriseur) | M14 (garde majuscule) |
| Préposition↔verbe | EVL-128 (entre), EVL-052-adjacent | M14 | M13 (règle homographe) |
| Adverbes→participants | EVL-061, 127, 012, 015 | M13 | M14 |
| Participes/passives | EVL-063, 071 + 29 radicaux | M13 (morphologie) | M14 (chaîne temps inconnu) |
| Formes ambiguës | EVL-012, 115, 119, 121, 043 | M13 (-e systématique) | M14 (gardes) |

## 10. Synthèse d'attribution (part des causes)

Sur les 81 non-conformités de dimension (hors structure) : ~45 % dérivent de la morphologie M13 (radicaux), ~15 % de la catégorisation/tokenisation M13 (noms propres, œ, -e ambigu, adverbes), ~30 % d'interprétation M14 (rôles, connecteurs, quantités, comparaisons, références), ~10 % de conventions divergentes moteur/attendus. Toute correction doit donc viser DEUX modules mais, sous l'option A (M13 gelé), M14 doit compenser la perception par des règles déclarées — d'où la priorité du lemmatiseur côté M14.
