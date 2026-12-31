# RAPPORT DE DIAGNOSTIC M13 — PERCEPTION LINGUISTIQUE (D3-R)

**Portée** : audit technique de `modules/mec_m13_perception_v61.py` (GELÉ, sha `085ba302…`, 65/65 tests) à partir des traces D3 (`TRACES_D3_M14_SORTIES.json`, `RESULTATS_D3.json`) et de la lecture du code. Aucune modification.

## 1. Architecture constatée

M13 = tokeniseur → analyseur morphologique (`analyser_forme_verbale`) → catégoriseur → résolution d'ambiguïtés 2e passe → négations/interrogations/structures. Sorties = statuts « probable ». Les tables : `IRREGULIERS_PRESENT` 63, `IRREGULIERS_PP` 31, `ETRE_FORMES` 23, `AVOIR_FORMES` 17, `ELISIONS` 9.

## 2. Lemmatisation (cause racine n°1 — 43 non-conformités D3)

### 2.1 Algorithme réel (lignes 210–306)

1. Tables d'irréguliers (présent/PP) → lemme exact si la forme y est.
2. Formes en `-er`/`-ir` (len≥4) → infinitif = forme elle-même.
3. Branche accentuée (‑ées/‑és/‑ée/‑é) : `lemme = _lemme_par_suffixe(brut_sans_suffixe + "e", "e")` — **double passe défaillante** : le second appel reçoit le suffixe `"e"` et retombe sur `return radical`, si bien que la règle « é → er » déclarée dans `_lemme_par_suffixe` **n'est jamais atteinte** par ce chemin. Résultat : `coupée → coup`, `examiné → examin`, `baissé → baiss`, `terminés → termin` (radical pur, sans inflexion).
4. Règles ASCII normalisées : futur → radical+`r` (correct pour l'infinitif) ; **imparfait (aient/ais/ait/ions/iez) → radical+« er »** avec commentaire « convention 1er groupe (déclarée, limitée) » → `finissait → finisser` (attendu finir), `attendaient → attender` (attendu attendre) ; présent/participes is/it/us/ut/e… → **radical pur** (`examine → exam`, `construit → constru`, `partis → part`, `prenons → pren`, `habite → habit`).

### 2.2 Inventaire des 29 événements « en forme brute » (D3)

| Classe morphologique | Exemples observés (forme → lemme M13) | Attendu |
|---|---|---|
| présent -e/-ent/-ons | examine→examin, grince→grinc, souffle→souffl, reculent→recul, passent→pass, construisent→construis, prenons→pren, augmente→augment, habite→habit | examiner, grincer, souffler, reculer, passer, construire, prendre, augmenter, habiter |
| participe -é/-ée/-és/-ées | examiné→examin, acheté→achet, arraché→arrach, coupée→**coup**, baissé→baiss, sonné→sonn, terminés→termin, frappé→frapp, partis→part, construit→constru | examiner, acheter, arracher, couper, baisser, sonner, terminer, frapper, partir, construire |
| imparfait → « +er » naïf | attendaient→**attender**, finissait→**finisser** | attendre, finir |
| hors table sans lemme | vendu, s'est arrêté, s'inquiète, raté, admis, louée, aidé, éteint, présentent | vendre, s'arrêter, s'inquiéter, rater, admettre, louer, aider, éteindre, présenter |

Aucun statut « lemme incertain » n'est émis : M13 renvoie toujours un lemme définitif (le radical), ce que M14 ne peut pas distinguer d'un lemme validé.

### 2.3 Chiffres D3 associés

- 71 événements attendus → 25 appariés au lemme strict, **29 en radical reconnaissable, 17 réellement absents**.
- Les 17 absents incluent les radicaux « +er » corrompus par M14 (`repar→repaer`, `prépar→prépaer`), les PP hors table (`raté→rat`, `admis→adm`, `aidé→aid`, `louée→lou`, `demandé→?` → `simpl`), les infinitifs non reconnus (`partir` dans « Avant de partir »), et des erreurs d'analyse (EVL-062 : `pu` évince `rangea`/`quitta`).

## 3. Tokenisation et catégorisation (causes racines n°3, n°4, n°5)

### 3.1 Tokenizer (lignes 185–218)

- Regex `[A-Za-zÀ-ÿ0-9'’\-]+` : **« œ » (U+0153) est hors de la classe** → `sœurs` → tokens `s` + `urs` (EVL-031 : entités fantômes « s »/« urs »).
- Les mots composés à trait d'union restent entiers : `Saint-Louis` → une forme → suffixe `is` → radical `saint-lou` (EVL-128).
- Élisions correctes (9 entrées) ; l'inversion `fera-t-il` est traitée.

### 3.2 Catégoriseur (lignes 320–385)

- **Aucune catégorie « nom propre »** (pas de garde de majuscule) : toute majuscule passe dans l'analyse morphologique. `Pout` → suffixe `ut` → participe_passe radical `po` (EVL-128 : événement fantôme) ; `Soudain` → `nom_adjectif_probable` (aucune catégorie adverbe) → M14 en fait un agent (EVL-061).
- **Tout mot terminé par « -e » devient `forme_verbale_ambigue`** (règle suffixe « e », marquée ambiguë) : `école`, `table`, `robe`… La 2e passe (`_resoudre_ambigue`) tranche au contexte ; en D3 elle laisse passer `école` comme verbe → événement « ecol » (EVL-012) et `maternelle` → `maternell` (EVL-119).
- **Homographe `entre`** : règle déclarée `homographe_preposition_verbale` (ligne 357) → forme verbale `entrer` ambiguë ; M14 l'a verbalisée dans « la distance **entre** Pout et Saint-Louis » (EVL-128) — le côté M13 est défendable (ambiguïté conservée), le côté M14 non (garde absente).
- **`puis` absent de `CONJ_COORD`** → passe dans l'analyse morphologique (suffixe `is`) → forme verbale ambiguë → événement fantôme « pu » (EVL-007, EVL-062).
- Négations : prime sur la lecture morphologique (bonne conception) ; porteur peut être null (impératifs) — contourné côté M14 en D2.

## 4. Limites déjà documentées en D1 (rappel, toujours actives)

`RAPPORT_ERREURS_LIMITES_M13_D1.md` : « sera » = present_ou_imparfait (futur réel) ; « avaient » temps_probable=**present** (bug) ; « fini »/« fondations » reclassés nom/adjectif ; noms en -er résolus infinitif ; « argent »/« travail » classés verbes ; porteur_probable null sur impératifs ; « en » pronom ou préposition selon contexte. Ces limites expliquent des écarts D3 additionnels (EVL-063/071 : passives au futur non construites côté M14 ; EVL-036 « Il n'y a plus de lait » : « avoir » fantôme).

## 5. Ce que M13 fait bien (à conserver)

Structure de sortie stable et documentée ; ambiguïtés MARQUÉES (`ambigu: true` + méthode) plutôt que cachées ; négations avant morphologie ; élisions et inversion ; double passe de résolution ; jamais de crash sur le banc D3 (101/101 segments complets). Le concept de `methode` (table_irreguliers, suffixe_…) est exactement le socle dont a besoin une lemmatisation à confiance graduée.

## 6. Options de correction (aucune exécutée — décision requise)

- **Option A (recommandée)** : ne PAS modifier M13 gelé ; implémenter la couche de lemmatisation générale **dans M14** (ou un module auxiliaire M13b appelé par M14), en consommant {forme, temps_probable, ambigu} de M13 et en produisant {lemme_probable, methode, confiance} selon l'étude `ETUDE_LEMMATISATION_D3R.md`. Avantage : M13, ses tests 65/65 et son gel restent intacts ; inconvénient : M13 continue d'émettre des radicaux que M14 doit ré-interpréter.
- **Option B** : révision autorisée de M13 (lemmatisateur remplacé par le même moteur, ré-gel + re-tests 65/65 ajustés). Plus propre à terme, mais rompt trois gels et coûte plus cher en re-validation.
- **Option C** : les deux (A maintenant, B en révision planifiée).
