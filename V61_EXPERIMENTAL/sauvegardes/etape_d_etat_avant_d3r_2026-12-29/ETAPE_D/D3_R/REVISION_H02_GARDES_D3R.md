# RÉVISION C — H-02 : POLITIQUE NOMINALE PAR ANALYSE CONTEXTUELLE (GO révision §C)

Remplace H-02 (`REGLES_GENERALES_D3R.md`). Correction apportée : la v1 risquait de devenir une liste de mots qui remplace l'analyse grammaticale. La v2 est une **procédure de décision contextuelle à indices hiérarchisés** — les listes fermées ne subsistent QUE pour les classes grammaticales fermées (conjonctions, prépositions, adverbes de phrase), JAMAIS pour arbitrer nom↔verbe.

## 1. Procédure de décision (indices ordonnés)

Évidence cumulée pour chaque forme candidate F, arbitrage nominal (N) vs verbal (V) :

| # | Indice | Lecture N si… | Lecture V si… |
|---|---|---|---|
| 1 | **Déterminant** | det plein immédiatement à gauche (le/la/les/mon/ce/du…) | — |
| 2 | **Structure du GN** | F = tête ou complément d'un GN amorcé par un det (det [adj*] TÊTE [comp*]) | — |
| 3 | **Position syntaxique** | après préposition (à/du/de/en/dans…) ; attribut après être ; complément direct après verbe conjugué | clitique sujet immédiatement à gauche (je/tu/il/elle/on/nous/vous/ils/elles + l'/j'/m'/t'/s'/n') ; après auxiliaire (avoir/être conjugué) ; après connecteur de coordination + clitique |
| 4 | **Accords** | nombre/genre compatible avec le det du GN (les tables pluriel) ; invariable au sens nominal | personne/nombre compatible avec le clitique sujet (3p -ent) |
| 5 | **Morphologie** | suffixes nominaux déclarés (-tion/-ment/-eur/-té/-aire/-oire…) ; candidat verbal ABSENT du lexique | candidat verbal validé par le lexique (confiance table/paradigme) |
| 6 | **Contexte** | ponctuation/segment sans verbe ; interrogation quel+GN | négation noyau adjacent ; interrogation inversion ; contexte auxiliaire |
| 7 | **Interprétations concurrentes** | si les deux lectures restent viables (score ex æquo) → **AMBIGU déclaré** (aucun choix forcé) | idem |

Décision = le premier indice qui tranche avec évidence forte ; les indices ultérieurs servent de confirmation ; équilibre N/V → ambiguïté conservée + alternatives stockées. **Lecture verbale exige au minimum : candidat validé au lexique + indice syntaxique verbal (3, 4 ou 6).** La morphologie seule (indice 5) ne suffit JAMAIS.

## 2. Exemples positifs/négatifs (mots nom ET verbe selon l'emploi)

| Forme | Emploi nominal (→ N, jamais verbe) | Emploi verbal (→ V, jamais nom) | Indice décisif |
|---|---|---|---|
| livre | « Le **livre** est neuf » (det+GN) | « Il **livre** le colis » (clitique il + COD) | 1 vs 3 |
| danse | « La **danse** est belle » | « Elle **danse** » | 1 vs 3 |
| guide | « Le **guide** parle » (sujet nominal) | « Elle **guide** les touristes » | 3 (sujet nominal gauche) vs 3 (clitique) |
| aide | « Il demande de l'**aide** » (préposition de+l') | « Il **aide** son voisin » | 3 |
| compte | « Le **compte** est bon » | « Ils **comptent** les jours » (-ent + clitique) | 1/4 |
| garde | « La **garde** commence » | « Il **garde** les clés » | 1 vs 3 |
| place | « Sa **place** est prise » | « Il **place** la bague » | 1 vs 3 |
| tour | « Le **tour** du propriétaire » | « Elle **tourne** » (tourne≠tour : morphologie distingue) | — |
| couvre | « La **couvre**-lit » (composé rare) | « Il **couvre** le toit » (table irréguliers) | 2 vs table |
| repère | « Le **repère** est posé » | « Elle **repère** la faille » | 1 vs 3 |
| chants | « Les **chants** sont vieux » (-ants nom pl) | « Ils **chantent** » (-ent + clitique) | 4 (les+pl vs ils+-ent) |
| tabler/table | « La **table** est mise » (candidat tabler validé MAIS det + GN) | « Ils **tablent** sur la victoire » (clitique + formes fléchies) | 1 → N malgré candidat verbal (articulation §3 de la révision lemmatisation) |
| peuple/peupler | « Le **peuple** décide » | « Ces villes **peuplent** la plaine » | 1 vs 3/4 |
| vis | « Les **vis** sont rouillées » | « Je **vis** ici » / PP « j'ai **vis**? » (pp viser) | 1 vs 3 ; candidats multiples → ambiguïté si hors contexte |
| nourrissons | « Les **nourrissons** dorment » (det) | « Nous **nourrissons** l'espoir » (clitique nous) | 1 vs 3 |

## 3. Ce qui reste une liste fermée (classes grammaticales fermées — PAS de l'arbitrage nom/verbe)

- Conjonctions/connecteurs : puis, car, donc, mais, et, ou, ni, puisqu'…
- Prépositions déclarées (dont entre, avec la garde contextuelle : clitique sujet adjacent → lecture verbale possible).
- Adverbes de phrase : Soudain, désormais, enfin, bientôt, longtemps, soudainement, voici, voilà…
Ces listes interdisent la lecture VERBALE (jamais l'inverse) ; elles n'ont aucun pouvoir de forcer une lecture nominale d'une forme verbalisée par clitique sujet (« puis » dans « Puis-je… » → interrogation, garde spécifique).

## 4. Cas de doute résiduel (déclarés)
- Phrases averbales (« Quelle chance ! ») : F après det → nominal ✓.
- Ellipse de clitique (« Fatou chante et danse ») : F coordonné après verbe conjugué → V par indice 6/3 (coordination d'événements) — règle déclarée, jamais par liste.
- GN à tête déverbale (« le chant des oiseaux ») : det → N ; le complément du nom ne re-verbale jamais la tête.
- Équilibre total (« Le livre » isolé, sans contexte) : ambiguïté conservée (alternatives [livre-N, livrer-V]) — abstention, jamais choix par défaut.
