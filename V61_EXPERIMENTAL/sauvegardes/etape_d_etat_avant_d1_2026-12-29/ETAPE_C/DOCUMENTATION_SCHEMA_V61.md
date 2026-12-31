# DOCUMENTATION DU SCHÉMA REP_SEMANTIQUE_V61 — Étape C

**Schéma** : `V61_EXPERIMENTAL/SCHEMA_DONNEES_SEMANTIQUES_V61.json` — version **1.0.0** (versionnée, strict, extensible, documentée).
**Objet** : représentation sémantique d'une phrase française pour l'architecture cognitive hybride MEC-LLM (mission V61). Ce document explique le schéma, ses sections, ses statuts épistémiques, ses règles d'intégrité R1–R13 et les sept dimensions d'exactitude D1–D7.

---

## 1. Principe général

Une phrase est représentée par un objet **REP** (« représentation ») conforme au schéma. Le principe directeur est l'**honnêteté épistémique** :

- ce qui est **dit** par la phrase est marqué `EXPLICITE` ;
- ce qui est **déduit** par une règle déclarée (accord grammatical, continuité thématique, litote) est marqué `DEDUIT` avec la justification ;
- ce qui est **plausible mais non garanti** reste `HYPOTHESE` et n'est jamais promu en connaissance ;
- ce qui est **absent du texte** est `INCONNU` — jamais inventé (R9) ;
- ce qui est **réellement ambigu** est conservé `AMBIGU` avec ses candidats — jamais résolu arbitrairement ;
- ce qui est **contradictoire dans le texte** est marqué `CONTRADICTOIRE`.

**Aucune section n'est jamais vide « par commodité »** : si l'information est déterminée par la phrase, elle doit être représentée (R13) ; une réponse vide n'est jamais acceptée là où l'attendu contient une information déterminée.

## 2. Structure d'une REP (sections A–J)

| Section | Contenu | Identifiants |
|---|---|---|
| `metadonnees` | identifiant REP, version du schéma, `phrase_originale`, `reprise_textuelle` (R6 : identique à la source), langue, module producteur, `corrections` orthographiques tracées, notes | — |
| `entites` | personnes, animaux, objets, substances, lieux : nom, catégorie, propriétés, genre, nombre, `certitude` | `E<n>` |
| `evenements` | actions/états : `verbe` (forme canonique), `temps`, `etat` (terminé / en_cours / futur / eventuel / hypothetique), `polarite` (affirmée/niée) + `portee_negation`, rôles `agent` / `patient` / `destinataire` / `lieu`, `ordre_chronologique`, `quantites_refs`, `impersonnel`, statut | `EV<n>` |
| `relations` | possession (sujet–predicat–objet, `negatif`), appartenance, localisation, causalité, conséquence, dépendance, opposition | `R<n>` |
| `conditions` | `type` : condition / cause / conséquence ; `antecedent`, `consequence`, `modalite`, `portee`, `causalite_explicite` (R12 : exige un connecteur textuel) | `C<n>` |
| `quantites` | `grandeur`, `valeur`, `unite` (R4), `operateur` (egal / au_moins / au_plus…), `entite_ref`, `portee_quantification` (exacte / universelle / partielle / negative_universelle / exceptionnelle), `role` (initiale / transferee / statique / exceptionnelle), `permis_negatif` (R3) | `Q<n>` |
| `interrogations` | type (combien_de, vrai_faux, quel, qui, que, ou, quand, pourquoi, comment), élément recherché, entité/événement concerné, contraintes de réponse | `QI<n>` |
| `references` | résolution des pronoms/possessifs : `expression`, candidats, critères, `referent_retenu`, `justification`, `ambigu` | `REF<n>` |
| `comparaisons` | `a`, `b` (identifiants d'entités), `operateur` (plus_que / moins_que / egal_a), `dimension` | `CMP<n>` |
| `incertitudes` | `element`, `origine` (ambiguite_referentielle, information_absente, double_negation, formulation_inhabituelle, faute_orthographe, contradiction…), `hypotheses_possibles`, `decision` (repondre_partiellement / demander_precision…), statut | `INC<n>` |
| `statut_global` | `interprete` / `partiel` / `ambigu` / `incompris` / `contradictoire` — cohérent avec le contenu (R8) | — |

## 3. Statuts épistémiques

`EXPLICITE` (dit par le texte) · `DEDUIT` (règle déclarée appliquée, justification citée) · `HYPOTHESE` (jamais promue — R10) · `INCONNU` (absent du texte — R9) · `AMBIGU` (candidats conservés, jamais de résolution arbitraire) · `CONTRADICTOIRE` (le texte se contredit).

## 4. Règles d'intégrité R1–R13 (validées par `mec_validateur_semantique_v61.py`)

- **R1** — toute référence d'identifiant pointe vers un élément EXISTANT (aucune entité fantôme).
- **R2** — identifiants uniques au sein de chaque section.
- **R3** — quantité négative interdite sauf `permis_negatif=true` explicite.
- **R4** — `unite` obligatoire dès que `grandeur != nombre` et valeur numérique.
- **R5** — polarité niée ⇒ `portee_negation` non vide.
- **R6** — `reprise_textuelle` IDENTIQUE à `phrase_originale` (aucune modification silencieuse de la source ; les normalisations vont dans `corrections`).
- **R7** — tout élément porte un statut valide.
- **R8** — `statut_global` cohérent avec le contenu (contradiction marquée ⇒ `contradictoire`).
- **R9** — aucune information absente remplacée par une invention ; représentation partielle légitime ACCEPTÉE.
- **R10** — aucune HYPOTHÈSE promue en connaissance.
- **R11** — toute double négation résolue porte statut `DEDUIT` et cite la règle (jamais `EXPLICITE`).
- **R12** — causalité explicite ⇒ connecteur causal présent dans le texte source (vérification textuelle) ; une simple succession n'est jamais transformée en causalité.
- **R13** — null interdit là où l'information est déterminée ; une réponse vide n'est jamais acceptée là où l'attendu contient une information déterminée.

Le validateur refuse **12 structures invalides** avec un diagnostic précis (code + chemin JSON + message) : JSON malformé, champ obligatoire absent, identifiant dupliqué, type incorrect, référence fantôme, quantité négative, unité manquante, événement sans verbe, contradiction interne non marquée, statut incohérent, référence circulaire — et accepte la représentation partielle légitime (test n°12).

## 5. Les sept dimensions d'exactitude D1–D7

- **D1 — fidélité des rôles** : agent, patient, destinataire corrects pour chaque événement.
- **D2 — négation et portée** : polarité correcte, portée de négation, doubles négations résolues avec statut `DEDUIT`.
- **D3 — quantités et unités** : valeurs, unités, quantificateurs et entités quantifiées **exacts** (la bonne entité, pas une autre).
- **D4 — temps et chronologie** : temps grammaticaux distincts, ordre chronologique correct, terminé/éventuel séparés.
- **D5 — références et coréférence** : pronoms reliés aux bons référents ou ambiguïté **CONSERVÉE** (pas de résolution arbitraire).
- **D6 — conditions, causes, conséquences** : conditions représentées ; causalité seulement si explicitée textuellement ; succession non transformée abusivement en causalité.
- **D7 — comparaisons, contexte, ambiguïtés** : comparaisons fidèles, contexte pris en compte, absences laissées INCONNUES, ambiguïtés conservées.

Le comparateur (`comparer_dimension`) évalue chaque dimension **séparément** : un score global élevé ne masque jamais une défaillance dimensionnelle (une dimension en échec reste déclarée en échec).

## 6. Conventions du constructeur de référence (`mec_semantique_v61.py`)

Ce module **n'est ni M13 ni M14** : c'est le constructeur de RÉFÉRENCE de l'Étape C, qui applique des règles générales **déclarées** (aucun patron par phrase, aucune recherche de phrase similaire, aucune réponse préenregistrée) :

1. **Verbe** : un verbe par segment ; le candidat le plus **long** avec frontières de mots est retenu ; une forme directement précédée d'un déterminant est un emploi **nominal** (exclue si un autre candidat verbal existe) ; sauf si le déterminant est précédé d'un pronom sujet (lecture clitic : « elle **les** vend »).
2. **Linéarité de la coréférence** : un pronom sujet est résolu parmi les entités **antérieures au segment** ; animéité (personne/animal) prioritaire ; connecteur de succession (« puis », « ensuite ») ⇒ continuité thématique du sujet (DEDUIT) ; plusieurs animés compatibles sans connecteur ⇒ **ambiguïté conservée**.
3. **Possessifs** : en français ils s'accordent avec l'objet possédé ; le possesseur est le sujet du segment.
4. **Doubles négations** : litote (« pas faux », « pas impossible », « n'est-il pas vrai ? ») ⇒ enchaîné AFFIRMÉ, statut `DEDUIT` ; « il n'est pas vrai que » déclaratif ⇒ négation logique (XOR).
5. **Causalité** : uniquement si connecteur textuel (« parce que », « à cause de », « grâce à »…) ; « puis/ensuite » = succession, jamais causalité.
6. **Quantités** : possession ⇒ quantité `initiale` ; partitif « en … N » ⇒ quantité `transferee` ; complément d'objet quantifié ⇒ `statique` ; « tous … sauf N » ⇒ quantificateur universel + exception.
7. **Corrections orthographiques** : toute correction est tracée dans `metadonnees.corrections` + une incertitude `faute_orthographe` ; la source reste intacte (R6).
8. **Complétives** : « qu'il / que + pronom » après un verbe de parole ⇒ segment séparé ; un pronom sujet dans une complétive dont la matrice a un sujet non résolu hérite de l'ambiguïté (conservée).
9. **« Dépasser »** : comparaison implicite déclarée (a > b), statut `DEDUIT`.
10. **Règle du possesseur** (ajoutée au correctif post-NO-GO) : un pronom sujet dont la phrase contient un clitique objet référencant un bien possédé (possessif antérieur tracé, ex. « sa calculette » possédée par Awa) est résolu vers le possesseur — le sujet agit sur le bien du possesseur — statut `DEDUIT`, justification citée.
11. **Transfert à quantité indéterminée** (ajouté au correctif post-NO-GO) : un transfert dont le patient est un indéfini pluriel « des … » sans numéral, avec un verbe de transfert (recevoir, donner, vendre, prêter, envoyer, apporter), déclare une incertitude d'origine `information_absente` (quantité non spécifiée — rien n'est inventé, R9).

### 6.1 Équivalences du validateur (déclarées, documentées, testées)

La correspondance de noms `_nom_eq` est définie explicitement : (1) égalité après nettoyage (déterminants, possessifs, quantificateurs et numéraux de tête retirés ; accents ignorés — aligné sur le nettoyage du constructeur) ; (2) préfixe morphologique : le nom le plus court (≥ 3 caractères) est préfixe de l'autre et le reste est un pluriel (`s`/`x`) ou un complément introduit par un espace (« père » ~ « père de Mamadou »). Toute autre différence est une divergence. Cette table d'équivalences est **figée par une suite de tests** (`tests/mec_tests_equivalences_v61.py`, 20 cas ACCEPTER/REFUSER) que toute modification future du validateur doit faire passer. Les champs porteurs d'une information déterminée (`verbe`, `temps`, `polarite`, `categorie`, `forme_pronom`, `decision`, `portee_quantification`, `etat`, etc.) sont soumis à **null interdit** (R13) ; les champs qui peuvent rester vides dans une représentation partielle légitime (lieu inconnu, conséquence d'une condition ouverte, valeur d'un quantificateur non numérique) sont contrôlés en **présence** et documentés comme tels.

## 7. Compatibilité et place dans la mission

- Le constructeur de référence **ne remplace pas** M13/M14 : il fournit la baseline que l'Étape D (chaîne linguistique) devra égaler ou dépasser, avec le même schéma.
- Compatible avec M19 (pipeline unique) et M20 (bilan) ; sections calibrées pour la chaîne M11→M18 (le réseau neuronal M18 ne décide jamais de vérité : scores uniquement).
- Extensible : ajouter une section = ajouter la spécification + les champs obligatoires + le contrôle validateur ; `evolution` trace les versions.

## 8. Limite déclarée

Ce schéma et son constructeur ne prétendent **pas** « comprendre le français comme un humain ». Ils garantissent : une représentation **structurée, vérifiable, traçable** ; des statuts épistémiques honnêtes ; des règles générales déclarées et testables. Les limites (une seule propriété couleur/qualité par entité, un verbe principal par segment, lexique fini, coréférence par règles déclarées) sont mesurées et documentées dans le rapport d'Étape C ; l'évaluation générale du pouvoir de généralisation aura lieu en **Étape H** sur des phrases non vues.
